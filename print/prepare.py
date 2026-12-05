#!/usr/bin/env python3
"""Tomo (Folitomo skin) print kit for Bambu P1S 'megaman' (0.4 nozzle, textured PEI, AMS).
Orients the printable STLs from /workspace/evokin_repo/stl, places them per plate, slices with headless Bambu Studio
(reuses the /workspace/deku-print-v330 pipeline). Rigid rotations/translations only; no scaling or repair."""
import json, sys, os, hashlib, shutil, math, numpy as np, trimesh
from trimesh.transformations import rotation_matrix as R
sys.path.insert(0, '/workspace/deku-print-v330')
import build_v330 as B
D = '/workspace/tomo_print_kit'; SRC = '/workspace/evokin_repo/stl'
B.D = D; B.PR = D + '/profiles'; B.S = D + '/src'
os.makedirs(B.S, exist_ok=True); os.makedirs(D + '/work', exist_ok=True)
_bs = B.bs
def bs_keep(args, cwd):                       # never let Studio re-orient or z-rotate our parts
    args = list(args)
    if '--allow-rotations' in args: args.remove('--allow-rotations')
    if '--orient' in args: args[args.index('--orient') + 1] = '0'
    return _bs(args, cwd)
B.bs = bs_keep
PETG = B.PR + '/Tomo Bambu PETG HF.json'; PLA = B.PR + '/Tomo Bambu PLA Matte.json'; PLA_BASIC = B.PR + '/Tomo Bambu PLA Basic.json'; TPU = B.PR + '/Tomo Bambu TPU 95A HF (ext spool).json'
P_MECH = 'Tomo mech PETG-HF 0.20 4w 25gyroid tree35'; P_SHELL = 'Tomo shell PLA-Matte 0.20 1w 10gyroid tree35'; P_MECH_PLA = 'Tomo mech PLA-Matte 0.20 4w 25gyroid tree35'; P_SHELL_FIX = 'Tomo shell PLA-Basic 0.20 4w 25gyroid tree35'; P_SHELL_FINISH = 'Tomo shell PLA-Basic 0.16 4w 25gyroid bp-tree35'; P_PAD = 'Tomo pad TPU95A 0.20 3w 100 nosup'

def pad_rot(side):
    """Paw pads are closed-end TPU sleeves: stand the sleeve axis vertical, closed (paw-tip) end on the bed."""
    pad = trimesh.load(f'{SRC}/paw_pad_{side}.stl'); arm = trimesh.load(f'{SRC}/arm_{side}.stl')
    lo, hi = pad.bounds; V = arm.vertices[np.all((V0 := arm.vertices) >= lo - 1, 1) & np.all(V0 <= hi + 1, 1)]
    c = V - V.mean(0); ax = np.linalg.svd(c, full_matrices=False)[2][0]
    # point the axis from the paw tip (closest to the body midline x=0) toward the arm root
    if abs((V.mean(0) + ax * 5)[0]) < abs((V.mean(0) - ax * 5)[0]): ax = -ax
    return trimesh.geometry.align_vectors(ax, [0, 0, 1]), f'sleeve axis {np.round(ax,3).tolist()} -> +Z, closed paw-tip end on the bed'

I = np.eye(4)
ORIENT = {
 'coupon':            (I, 'as exported: flat, journal/skirt axes vertical'),
 'yaw_collar':        (I, 'assembled Z-up: journal Ø44 axis vertical, bearing/thrust faces up or vertical, hangers to the bed; tree support under the flange'),
 'yaw_retainer_A':    (I, 'flat half-ring, ring axis vertical'),
 'yaw_retainer_B':    (I, 'flat half-ring, ring axis vertical'),
 'yaw_coupler':       (I, 'disc on the bed, blade up, horn-screw holes vertical'),
 'yaw_thrust_washer': (I, 'flat on the bed'),
 'neck_turret':       (I, 'skirt-down as designed (30° cone, no support on bearing faces); tree support inside the bore under the coupler-slot bars and cradle'),
 'tilt_hub':          (R(math.pi / 2, [0, 1, 0]), 'horn-side disc face (+X) on the bed, 10×10 key up, screw holes vertical'),
 'tray':              (I, 'upright as assembled: tabs at the bottom, Pi standoff holes horizontal; 5 mm brim'),
 'arm_L':             (I, 'assembled Z-up: band layers run along the band, Ø3.4 pin bore vertical; tree support under the knuckle'),
 'arm_R':             (I, 'assembled Z-up (mirror of L)'),
 'torso_front':       (R(-math.pi / 2, [1, 0, 0]), 'seam face (female groove) down, dome up; hinge-ear pin bores become horizontal; tree support under the inner ears/bosses'),
 'torso_back':        (R(math.pi / 2, [1, 0, 0]), 'seam down: the 1.2 mm male lip sits on the bed, ~0.6 mm/side step to the seam face (no support needed); speaker frame supported'),
 'head_front':        (R(-math.pi / 2, [1, 0, 0]), 'seam face down, face dome up; camera pod supported'),
 'head_back':         (R(math.pi / 2, [1, 0, 0]), 'seam down (male lip on the bed); tilt-hub socket and idler boss supported'),
}
DOME = os.environ.get('SHELL_MODE', 'domedown') == 'domedown'
if DOME:
    ORIENT['torso_front'] = (R(math.pi / 2, [1, 0, 0]), 'dome down, seam face (female groove) up; tree support only under the low outer curve near the bed')
    ORIENT['torso_back'] = (R(-math.pi / 2, [1, 0, 0]), 'dome down, seam face + male lip up; tree support only under the low outer curve')
    ORIENT['head_front'] = (R(math.pi / 2, [1, 0, 0]), 'dome down, seam face up')
    ORIENT['head_back'] = (R(-math.pi / 2, [1, 0, 0]), 'dome down, seam face + lip up')
for s in 'LR':
    if any(a.startswith('P3') for a in sys.argv[1:]) or len([a for a in sys.argv[1:] if not a.startswith('-')]) == 0: ORIENT[f'paw_pad_{s}'] = pad_rot(s)

PLATES = {  # name: (material, process, filament profile, colour, [(part, (x, y) of min corner)])
 'P0_coupon_PETG-HF':      ('Bambu PETG HF', P_MECH, PETG, '#3A3A3A', [('coupon', (75, 90))]),
 'P1_neck_mech_PETG-HF':   ('Bambu PETG HF', P_MECH, PETG, '#3A3A3A', [('yaw_collar', (20, 20)), ('neck_turret', (110, 20)), ('tilt_hub', (190, 20)),
                             ('yaw_coupler', (190, 70)), ('yaw_retainer_A', (20, 110)), ('yaw_retainer_B', (60, 110)), ('yaw_thrust_washer', (110, 110))]),
 'P2_tray_arms_PETG-HF':   ('Bambu PETG HF', P_MECH, PETG, '#3A3A3A', [('tray', (20, 30)), ('arm_L', (110, 30)), ('arm_R', (110, 110))]),
 'P3_paw_pads_TPU-ext':    ('Bambu TPU 95A HF (external spool)', P_PAD, TPU, '#C9B79C', [('paw_pad_L', (100, 110)), ('paw_pad_R', (140, 110))]),
 'P0_coupon_PLA-Matte':    ('Bambu PLA Matte', P_MECH_PLA, PLA, '#6FA84A', [('coupon', (75, 90))]),
 'P1_neck_mech_PLA-Matte': ('Bambu PLA Matte', P_MECH_PLA, PLA, '#6FA84A', [('yaw_collar', (20, 20)), ('neck_turret', (110, 20)), ('tilt_hub', (190, 20)),
                             ('yaw_coupler', (190, 70)), ('yaw_retainer_A', (20, 110)), ('yaw_retainer_B', (60, 110)), ('yaw_thrust_washer', (110, 110))]),
 'P2_tray_arms_PLA-Matte': ('Bambu PLA Matte', P_MECH_PLA, PLA, '#6FA84A', [('tray', (20, 30)), ('arm_L', (110, 30)), ('arm_R', (110, 110))]),
 'P4_torso_shells_PLA-Matte': ('Bambu PLA Matte', P_SHELL, PLA, '#6FA84A', [('torso_front', (15, 70)), ('torso_back', (140, 70))]),
 'P5_head_shells_PLA-Matte':  ('Bambu PLA Matte', P_SHELL, PLA, '#6FA84A', [('head_front', (20, 90)), ('head_back', (140, 90))]),
 'P5_head_shells_PLA-fix':    ('Bambu PLA Basic', P_SHELL_FIX, PLA_BASIC, '#00AE42', [('head_front', (20, 90)), ('head_back', (140, 90))]),
 'P4_torso_shells_PLA-fix':   ('Bambu PLA Basic', P_SHELL_FINISH, PLA_BASIC, '#00AE42', [('torso_front', (15, 70)), ('torso_back', (140, 70))]),
}
# Per-plate orientation overrides (staged as <part>_<tag>.stl so they never clash with the default orientation)
PLATE_ORIENT = {
 'P4_torso_shells_PLA-fix': ('seamdown', {
   'torso_front': (R(-math.pi / 2, [1, 0, 0]), 'seam face (rebate) down, dome up: outer skin self-supporting; build-plate-only tree support inside the cavity'),
   'torso_back':  (R(math.pi / 2, [1, 0, 0]), 'seam face + 1.0 mm lip down, dome up: outer skin self-supporting; build-plate-only tree support inside the cavity; 5 mm brim')}),
}
# Per-object setting overrides {plate: {object-name-substring: {key: value}}}
PLATE_OVER = json.loads(os.environ['PLATE_OVER']) if os.environ.get('PLATE_OVER') else {}
SEL = [a for a in sys.argv[1:] if not a.startswith('-')] or [p for p in PLATES if not p.endswith('PLA-Matte') or p.startswith(('P4', 'P5'))]
audit = json.load(open(D + '/mesh_audit.json')) if os.path.exists(D + '/mesh_audit.json') else {}
for plate, (mat, proc, fil, col, items) in PLATES.items():
    if plate not in SEL: continue
    for part, (x, y) in items:
        f = f'{SRC}/{part}.stl'; m = trimesh.load(f, force='mesh'); v0 = m.volume
        bodies = [b for b in m.split(only_watertight=False) if b.volume > 0.5]
        assert m.is_watertight and m.is_winding_consistent, part
        assert len(bodies) == 1 or part == 'coupon', (part, len(bodies))
        tag, ov = PLATE_ORIENT.get(plate, ('', {}))
        T, why = ov.get(part, ORIENT[part]); m.apply_transform(T); m.apply_translation(-m.bounds[0]); m.apply_translation([x, y, 0])
        assert abs(m.volume - v0) < 0.01 and abs(m.bounds[0, 2]) < 1e-6
        assert m.bounds[1, 0] <= 251 and m.bounds[1, 1] <= 251 and m.bounds[1, 2] <= 250, (part, m.bounds)
        m.export(f'{B.S}/{part}{"_" + tag if part in ov else ""}.stl')
        audit[part] = dict(plate=plate, material=mat, source_sha256=hashlib.sha256(open(f, 'rb').read()).hexdigest(), watertight=True,
                           solids=len(bodies), volume_cm3=round(v0 / 1000, 2), orientation=why, print_extents_mm=np.round(m.extents, 1).tolist(),
                           bed_bounds_mm=np.round(m.bounds, 1).tolist())
    # overlap check of placed parts on the plate (bounding boxes + 8 mm for brim)
    bb = [audit[p]['bed_bounds_mm'] for p, _ in items]
    for i in range(len(bb)):
        for j in range(i + 1, len(bb)):
            a, b = np.array(bb[i]), np.array(bb[j])
            assert not (np.all(a[0, :2] - 8 < b[1, :2]) and np.all(b[0, :2] - 8 < a[1, :2])), (plate, items[i][0], items[j][0])
json.dump(audit, open(D + '/mesh_audit.json', 'w'), indent=1)

def set_ams_slot(name, slot):
    """Point the project's single filament at AMS slot N (1=A1 .. 4=A4) in the 3mf and standalone gcode."""
    import zipfile, hashlib, re
    src = f'{D}/{name}.3mf'
    z = zipfile.ZipFile(src)
    files = {i.filename: z.read(i.filename) for i in z.infolist()}
    order = [i.filename for i in z.infolist()]
    ps = files['Metadata/project_settings.config'].decode()
    ps, n = re.subn(r'("filament_map"\s*:\s*\[\s*)"\d+"(\s*\])', rf'\1"{slot}"\2', ps, count=1)
    assert n == 1, n
    files['Metadata/project_settings.config'] = ps.encode()
    si = files['Metadata/slice_info.config'].decode()
    si, n = re.subn(r'(filament_maps" value=")\d+(")', rf'\g<1>{slot}\2', si, count=1)
    assert n == 1, n
    files['Metadata/slice_info.config'] = si.encode()
    gc = files['Metadata/plate_1.gcode'].decode()
    gc, n = re.subn(r'(; filament_map = )\d+', rf'\g<1>{slot}', gc, count=1)
    assert n == 1, n
    files['Metadata/plate_1.gcode'] = gc.encode()
    files['Metadata/plate_1.gcode.md5'] = hashlib.md5(files['Metadata/plate_1.gcode']).hexdigest().upper().encode()
    with zipfile.ZipFile(src, 'w', zipfile.ZIP_DEFLATED) as zo:
        for k in order:
            zo.writestr(k, files[k])
    gp = f'{D}/{name}.gcode'
    if os.path.isfile(gp):
        g = open(gp).read()
        g, n = re.subn(r'(; filament_map = )\d+', rf'\g<1>{slot}', g, count=1)
        assert n == 1, n
        open(gp, 'w').write(g)

AMS_SLOT = {'P5_head_shells_PLA-fix': 3, 'P4_torso_shells_PLA-fix': 3}  # green PLA Basic in AMS A3
if '--orient-only' in sys.argv: sys.exit(0)
B.PLATES = {n: dict(files=[p + ('_' + PLATE_ORIENT[n][0] if p in PLATE_ORIENT.get(n, ('', {}))[1] else '') + '.stl' for p, _ in items], proc=proc, fil=[fil], fid=1, colors={1: col}, over=PLATE_OVER.get(n, {}))
            for n, (mat, proc, fil, col, items) in PLATES.items()}
est = json.load(open(D + '/estimates.json')) if os.path.exists(D + '/estimates.json') else {}
for n in SEL:
    _orig = B.build
    r = B.build(n); p = r['sliced_plates'][0]
    est[n] = dict(seconds=round(p['total_predication']), hours=round(p['total_predication'] / 3600, 2),
                  grams=round(sum(f['total_used_g'] for f in p['filaments']), 1), warnings=p.get('warning_message') or '')
    g = f'{D}/work/{n}/plate_1.gcode'
    if os.path.isfile(g): shutil.copy2(g, f'{D}/{n}.gcode')
    if n in AMS_SLOT: set_ams_slot(n, AMS_SLOT[n])
    print(n, est[n], flush=True); json.dump(est, open(D + '/estimates.json', 'w'), indent=1)
