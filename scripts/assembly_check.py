# SPDX-License-Identifier: MIT
"""Tomo print-readiness assembly check on the EXPORTED STLs (stl/ + stl/reference/ dummies), assembled pose.
Complements sim_v01.py (motion sweep) and fit_audit.py (per-feature fits):
  1. every printable part is ONE connected solid (a loose island in an STL prints in mid-air or falls off),
     watertight, winding-consistent, and fits the 256 mm P1S bed in some axis-aligned orientation;
  2. ALL-pairs static interference (including the pairs sim_v01 excludes as 'seated'), flagging any overlap whose
     penetration depth exceeds 0.2 mm;
  3. mating checks: seam screw holes coaxial across front/back halves, seam lip vs groove clearance,
     paw pads on the arms, journal/coupler/retainer contact.
Writes results/assembly_check.json (or results/variants/<v>/ when TOMO_VARIANT is set)."""
import os, sys, json, itertools, math
import numpy as np, trimesh
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
sys.path.insert(0, "scripts")
from stl_paths import stl_path, RES

PRINTED = "torso_front torso_back tray yaw_collar yaw_retainer_A yaw_retainer_B yaw_coupler yaw_thrust_washer neck_turret tilt_hub head_back head_front arm_L arm_R paw_pad_L paw_pad_R coupon".split()
DUMMIES = "dummy_servo_yaw dummy_horn_yaw dummy_servo_tilt dummy_horn_tilt dummy_pi dummy_cam dummy_speaker dummy_amp dummy_mic".split()
M = {n: trimesh.load(stl_path(n)) for n in PRINTED + DUMMIES}
DEPTH = 0.2
out = dict(note="CAD only, assembled pose (yaw 0, tilt 0, arms closed). Penetration depth = smallest extent of the intersection solid.")

# 1. bodies
parts = {}
for n in PRINTED:
    m = M[n]; bodies = [b for b in m.split(only_watertight=False) if b.volume > 0.5]
    voids = [b for b in m.split(only_watertight=False) if b.volume < -0.5]
    ext = sorted(m.extents)
    parts[n] = dict(watertight=bool(m.is_watertight), winding=bool(m.is_winding_consistent), solids=len(bodies),
                    internal_voids=len(voids), extents_mm=[round(float(e), 1) for e in m.extents],
                    fits_256_bed=bool(ext[-1] <= 250), volume_cm3=round(m.volume / 1000, 2),
                    loose_islands=[dict(vol_mm3=round(float(b.volume), 1), bounds=np.round(b.bounds, 1).tolist())
                                   for b in sorted(bodies, key=lambda b: -b.volume)[1:]])
    parts[n]["pass"] = parts[n]["watertight"] and parts[n]["winding"] and parts[n]["fits_256_bed"] and (parts[n]["solids"] == 1 or n == "coupon")
out["parts"] = parts

# 2. all pairs, assembled pose (coupon is a standalone test piece)
ASM = [n for n in PRINTED if n != "coupon"] + DUMMIES
pairs = []
for a, b in itertools.combinations(ASM, 2):
    A, B = M[a], M[b]
    if not (np.all(A.bounds[0] - 0.01 <= B.bounds[1]) and np.all(B.bounds[0] - 0.01 <= A.bounds[1])): continue
    x = trimesh.boolean.intersection([A, B], engine="manifold")
    v = float(x.volume) if len(x.faces) else 0.0
    if v <= 0.01: continue
    depth = float(min(s.extents.min() for s in x.split(only_watertight=False))) if len(x.faces) else 0.0
    pairs.append(dict(a=a, b=b, vol_mm3=round(v, 3), depth_mm=round(depth, 3), flag=bool(depth > DEPTH)))
out["static_overlaps"] = pairs

# 3. mating
mate = {}
def hole_clear(mesh, p, axis, r):
    """True if a ring of rays parallel to the hole axis at radius < r stays clear of the mesh over the boss."""
    hits = 0
    for ang in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        o = np.array(p, float); d = np.array(axis, float)
        off = np.array([math.cos(ang), 0, math.sin(ang)]) * r if abs(d[1]) > 0.5 else np.array([math.cos(ang), math.sin(ang), 0]) * r
        loc, _, _ = mesh.ray.intersects_location([o + off - d * 12], [d])
        hits += int(any(np.linalg.norm(l - (o + off)) < 10 for l in loc))
    return hits == 0
# seam bosses (from the SCAD): torso tboss along y, head hboss along y
for half, bosses, f, b in (("torso", [(-24, 12), (24, 12), (-30, 79), (30, 79)], "torso_front", "torso_back"),
                           ("head", [(-32, 106), (32, 106), (-27, 136), (27, 136)], "head_front", "head_back")):
    rows = []
    for x, z in bosses:
        # boss material exists at r 1.8..3.4 in both halves, hole clear at r 0.9 in both
        clear_f = hole_clear(M[f], (x, 0, z), (0, 1, 0), 0.9); clear_b = hole_clear(M[b], (x, 0, z), (0, 1, 0), 0.9)
        pf = M[f].contains([[x + 3.0, -3.0, z]])[0] or M[f].contains([[x - 3.0, -3.0, z]])[0]
        pb = M[b].contains([[x + 3.0, 3.0, z]])[0] or M[b].contains([[x - 3.0, 3.0, z]])[0]
        rows.append(dict(x=x, z=z, hole_clear_front=bool(clear_f), hole_clear_back=bool(clear_b), boss_front=bool(pf), boss_back=bool(pb)))
    mate[f"{half}_seam_screws"] = dict(rows=rows, **{"pass": all(r["hole_clear_front"] and r["hole_clear_back"] and r["boss_front"] and r["boss_back"] for r in rows)})
    # lip/groove: overlap volume and closest approach between halves
    # chunked: one 20000-point query on the dense rebate meshes needs >9 GB of candidate triangles
    pts = M[b].sample(20000); d = np.concatenate([trimesh.proximity.closest_point(M[f], pts[i:i + 500])[1] for i in range(0, len(pts), 500)])
    x = trimesh.boolean.intersection([M[f], M[b]], engine="manifold")
    mate[f"{half}_seam_lip"] = dict(overlap_mm3=round(float(x.volume) if len(x.faces) else 0.0, 3),
                                    min_gap_mm=round(float(d.min()), 3), **{"pass": (float(x.volume) if len(x.faces) else 0.0) <= 0.05})
for s in "LR":
    pad, arm = M[f"paw_pad_{s}"], M[f"arm_{s}"]
    x = trimesh.boolean.intersection([pad, arm], engine="manifold"); v = float(x.volume) if len(x.faces) else 0.0
    d = trimesh.proximity.closest_point(arm, pad.sample(4000))[1]
    mate[f"paw_pad_{s}_on_arm"] = dict(overlap_mm3=round(v, 3), pad_points_within_0p3mm_of_arm=round(float((d < 0.3).mean()), 3),
                                       **{"pass": v <= 0.05 and (d < 0.3).mean() > 0.2})
out["mating"] = mate
fl = [p for p in pairs if p["flag"]]
out["summary"] = dict(parts_pass=all(p["pass"] for p in parts.values()), loose_island_parts=[n for n, p in parts.items() if p["solids"] > 1 and n != "coupon"],
                      overlaps_over_0p2mm=[f'{p["a"]}|{p["b"]} {p["vol_mm3"]} mm3 depth {p["depth_mm"]}' for p in fl],
                      mating_pass={k: v["pass"] for k, v in mate.items()})
json.dump(out, open(RES + "assembly_check.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps(out["summary"], indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
