"""Where do supports touch the shell? usage: support_contact.py PLATE.3mf PLATE.gcode OUT_PREFIX "title"
Support toolpath points with model surface within 0.7 mm straight above = contact. Contact on the outer skin
(within 0.5 mm of the part's convex hull) is visible scarring; elsewhere it's interior."""
import sys, re, json, numpy as np, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, '/workspace/deku-print-v330'); import render
p3, pg, out, title = sys.argv[1:5]
parts = render.load_3mf(p3); g = open(pg).read()
# per-object gcode extents (outer wall) to register mesh -> gcode XY
cur = None; feat = None; ow = {}; x = y = z = 0.0
for line in g.splitlines():
    m = re.match(r'; start printing object, unique label id: (\d+)', line)
    if m: cur = m.group(1); continue
    if line.startswith('; stop printing object'): cur = None; continue
    if line.startswith('; FEATURE:'): feat = line[10:].strip(); continue
    if line.startswith('G1'):
        mx = re.search(r' X([-\d.]+)', line); my = re.search(r' Y([-\d.]+)', line)
        nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
        if cur and feat == 'Outer wall' and ' E' in line and (mx or my): ow.setdefault(cur, []).append((nx, ny))
        x, y = nx, ny
gb = sorted([np.array(v) for v in ow.values()], key=lambda a: a[:, 0].mean())
meshes = sorted([(p['name'], trimesh.Trimesh(p['V'], p['F'], process=True)) for p in parts], key=lambda t: t[1].bounds[:, 0].mean())
sup = render.support_points(g, step=1)
res = {}; fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
for k, (name, m) in enumerate(meshes):
    a = gb[k]; off = np.r_[(a.min(0) + a.max(0)) / 2 - (m.bounds[0, :2] + m.bounds[1, :2]) / 2, 0]
    m.apply_translation(off)
    lo, hi = m.bounds
    S = sup[(sup[:, 0] > lo[0] - 3) & (sup[:, 0] < hi[0] + 3) & (sup[:, 1] > lo[1] - 3) & (sup[:, 1] < hi[1] + 3)]
    S = S[::2]
    loc, ri, _ = m.ray.intersects_location(S, np.tile([0, 0, 1.0], (len(S), 1)), multiple_hits=False)
    dz = loc[:, 2] - S[ri, 2]; c = dz < 0.7
    hit = loc[c]
    hull = m.convex_hull
    dh = np.abs(trimesh.proximity.signed_distance(hull, hit)) if len(hit) else np.zeros(0)
    band = hit[(hit[:, 2] < float(__import__('os').environ.get('SEAMBAND', '-1')))] if len(hit) else hit
    keep = hit[:, 2] >= float(__import__('os').environ.get('SEAMBAND', '-1')) if len(hit) else np.zeros(0, bool)
    dh = dh[keep] if len(hit) else dh; hit = hit[keep] if len(hit) else hit
    outer = hit[dh < 0.5]; inner = hit[dh >= 0.5]
    # contact area ~ points * line pitch (support points every ~step mm), report counts and xy hull area of outer contact
    res[name] = dict(support_pts=int(len(S)), contact_pts=int(len(hit)), outer_skin_contact_pts=int(len(outer)), interior_contact_pts=int(len(inner)), seam_band_contact_pts=int(len(band)),
                     outer_pts=np.round(outer,1).tolist(), outer_contact_z_range=[round(float(outer[:, 2].min()), 1), round(float(outer[:, 2].max()), 1)] if len(outer) else None)
    A = axs[k]
    # draw mesh silhouette (top view) lightly
    tri = m.vertices[m.faces][:, :, :2]
    from matplotlib.collections import PolyCollection
    A.add_collection(PolyCollection(tri[::3], facecolors='#00AE42', edgecolors='none', alpha=0.08))
    if len(inner): A.scatter(inner[:, 0], inner[:, 1], s=1.5, c='#f39c12', label=f'support on interior/seam faces ({len(inner)})')
    if len(band): A.scatter(band[:, 0], band[:, 1], s=1.5, c='#1f77b4', label=f'support under seam-face band, z<{__import__("os").environ.get("SEAMBAND")} mm ({len(band)})')
    if len(outer): A.scatter(outer[:, 0], outer[:, 1], s=2.5, c='#d62728', label=f'support on OUTER SKIN ({len(outer)})')
    A.set_xlim(lo[0] - 5, hi[0] + 5); A.set_ylim(lo[1] - 5, hi[1] + 5); A.set_aspect('equal'); A.legend(fontsize=8, loc='upper right')
    A.set_title(f'{name}: support contact (top view)', fontsize=10)
fig.suptitle(title, fontsize=11); fig.tight_layout(); fig.savefig(out + '.png', dpi=110)
json.dump(res, open(out + '.json', 'w'), indent=1); print(json.dumps(res, indent=1))
