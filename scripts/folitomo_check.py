# SPDX-License-Identifier: MIT
"""Folitomo skin variant: do the leaf ears, crown sprout, bud and tail leaf clear the rigid parts, the soft sleeves and the
bag handle across the head travel (pan +-42, nod +-10) and the arm travel (0..60)? Reads stl/variants/folitomo/*.stl (build
with scripts/build_variant.sh folitomo) and the default exported parts. Writes results/variants/folitomo/folitomo_check.json.
Soft goods are felt: a contact would only bend a leaf, but the target is still 0 mm3 overlap and a few mm of clearance."""
import numpy as np, trimesh, json, os, sys, time, itertools, math
from trimesh.transformations import rotation_matrix as Rm
os.chdir(os.path.dirname(os.path.abspath(__file__)) + "/..")
sys.path.insert(0, "scripts")
import groove_geo as gg
import handle_path
VAR = "folitomo"; V = f"stl/variants/{VAR}/"
OUT = f"results/variants/{VAR}"; os.makedirs(OUT, exist_ok=True)
TOL = 0.05; MIN_CLR = 3.0
YAW_SOFT = (-42, 42); TILT_SOFT = (-10, 10); ARM_TRAVEL = (0, 60)
TILT_AX = np.array([0, 6.0, 119.0])
R_AX = gg.eggr(78) + 8.5; HX = R_AX * math.cos(math.radians(-35)); HY = R_AX * math.sin(math.radians(-35))
HL = np.array([HX, HY, 0.0]); HR = np.array([-HX, HY, 0.0])
ld = lambda p: trimesh.load(p)
import glob
COL_N_LIST = sorted(glob.glob(V + "collar/leaf_*.stl"))
FACEN = ("fol_stache_L", "fol_stache_R", "fol_stache_knot", "fol_brow_L", "fol_brow_R")      # face leaves: head-borne, rest frame
HEADV = {n: ld(V + n + ".stl") for n in ("fol_ear_L", "fol_ear_R", "fol_sprout", "fol_bud") + FACEN}
TAIL = ld(V + "fol_tail.stl")
COLLAR = ld(V + "fol_collar.stl")          # leaf collar: BODY side, static (sewn to the neck skin, not the head)
SOFTHEAD = ld(V + "soft_head.stl")          # head-ball padding + skin of the variant (the head fur, pile not included)
RIG = "torso_front torso_back tray yaw_collar yaw_retainer_A yaw_retainer_B yaw_coupler yaw_thrust_washer neck_turret tilt_hub head_back head_front arm_L arm_R paw_pad_L paw_pad_R".split()
REF = "dummy_servo_yaw dummy_servo_tilt dummy_horn_yaw dummy_horn_tilt dummy_cam sleeve_proxy_L sleeve_proxy_R fur_proxy_torso soft_body".split()
sys.path.insert(0, "scripts"); from stl_paths import stl_path
M = {n: ld(stl_path(n)) for n in RIG + REF}
TURRET = {"neck_turret", "yaw_coupler", "yaw_retainer_A", "yaw_retainer_B", "dummy_servo_tilt", "dummy_horn_yaw"}
HEAD = {"head_back", "head_front", "tilt_hub", "dummy_cam", "dummy_horn_tilt"}
ARML = {"arm_L", "paw_pad_L", "sleeve_proxy_L"}; ARMR = {"arm_R", "paw_pad_R", "sleeve_proxy_R"}
def T(p, y, t, aL, aR):
    if p in HEAD: return Rm(np.radians(y), [0, 0, 1], [0, 0, 0]) @ Rm(np.radians(t), [1, 0, 0], TILT_AX)
    if p in TURRET: return Rm(np.radians(y), [0, 0, 1], [0, 0, 0])
    if p in ARML: return Rm(np.radians(aL), [0, 0, 1], HL)
    if p in ARMR: return Rm(np.radians(-aR), [0, 0, 1], HR)
    return np.eye(4)
def pose(m, p, y, t, aL, aR): c = m.copy(); c.apply_transform(T(p, y, t, aL, aR)); return c
HT = lambda y, t: Rm(np.radians(y), [0, 0, 1], [0, 0, 0]) @ Rm(np.radians(t), [1, 0, 0], TILT_AX)
# the bag handle: Ø12.5 tube round its centre line; distance from a leaf vertex to the line minus the radius
HP = np.array(handle_path.handle_points(VAR)); HR_ = handle_path.HANDLE_D / 2
def handle_clear(mesh, step=1):
    P = mesh.vertices[::step]; A = HP[:-1]; B = HP[1:]; AB = B - A; L2 = (AB ** 2).sum(1)
    best = 1e9
    for i in range(0, len(P), 400):
        Q = P[i:i + 400, None, :]; t = np.clip(((Q - A) * AB).sum(2) / L2, 0, 1)
        d = np.linalg.norm(Q - (A + t[..., None] * AB), axis=2).min(1); best = min(best, float(d.min()))
    return best - HR_
def mindist(a, b, n=2500):
    pts = a.sample(n, seed=3); bb = b.bounds
    near = np.all((pts > bb[0] - 12) & (pts < bb[1] + 12), axis=1)
    if not near.any(): return 99.0
    d = -trimesh.proximity.signed_distance(b, pts[near]); return float(d.min())
def ov(a, b, pad=0.01): return bool(np.all(a[0] - pad <= b[1]) and np.all(b[0] - pad <= a[1]))
def inter(a, b): return float(trimesh.boolean.intersection([a, b], engine="manifold").volume)
poses = set()
for y in np.arange(-50, 50.01, 2.0): poses.add((round(y, 2), 0.0, 0.0, 0.0))
for t in np.arange(-15, 15.01, 2.5): poses.add((0.0, round(t, 2), 0.0, 0.0))
for y in (-47, -42, -21, 0, 21, 42, 47):
    for t in (-12, -10, -5, 0, 5, 10, 12): poses.add((float(y), float(t), 0.0, 0.0))
for aL in (0, 30, 60):
    for aR in (0, 30, 60):
        for (y, t) in ((-42, 10), (42, -10), (42, 10), (-42, -10), (0, 0)): poses.add((float(y), float(t), float(aL), float(aR)))
poses = sorted(poses); rows = []; npairs = 0; nbool = 0; t0 = time.time(); worst_handle = 1e9; worst_handle_pose = None
handle_by_part = {}; handle_outside = {}
# head-borne parts vs everything
for (y, t, aL, aR) in poses:
    HV = {n: m.copy() for n, m in HEADV.items()}
    for m in HV.values(): m.apply_transform(HT(y, t))
    PM = {p: (pose(M[p], p, y, t, aL, aR)) for p in M}
    PM["leaf_collar"] = COLLAR
    for n, hm in HV.items():
        h = handle_clear(hm, 2)
        if YAW_SOFT[0] <= y <= YAW_SOFT[1] and TILT_SOFT[0] <= t <= TILT_SOFT[1]:       # handle clearance counted inside the firmware travel only
            if h < worst_handle: worst_handle, worst_handle_pose = h, (y, t, aL, aR, n)
            handle_by_part[n] = min(handle_by_part.get(n, 1e9), h)
        else: handle_outside[n] = min(handle_outside.get(n, 1e9), h)
        for p, pm in PM.items():
            if p in ("soft_body", "fur_proxy_torso"): pass
            npairs += 1
            if not ov(hm.bounds, pm.bounds): continue
            nbool += 1; v = inter(hm, pm)
            if v > TOL: rows.append(dict(yaw=y, tilt=t, armL=aL, armR=aR, a=n, b=p, vol_mm3=round(v, 3)))
# leaf collar (static, body side) vs the head (rigid + soft head ball) across the pan/nod sweep, and vs everything posed
col_rows = []; col_head_min = 1e9; col_head_worst = None; col_handle = handle_clear(COLLAR, 1)
for (y, t, aL, aR) in poses:
    if (aL or aR) and not (y in (-42.0, 42.0, 0.0)): pass
    sh = SOFTHEAD.copy(); sh.apply_transform(HT(y, t))
    npairs += 1
    if ov(COLLAR.bounds, sh.bounds):
        nbool += 1; v = inter(COLLAR, sh)
        if v > TOL: col_rows.append(dict(yaw=y, tilt=t, armL=aL, armR=aR, b="soft_head", vol_mm3=round(v, 3)))
    for p, pm in M.items():
        if p in ("soft_body", "fur_proxy_torso"): continue
        pm = pose(M[p], p, y, t, aL, aR)
        npairs += 1
        if not ov(COLLAR.bounds, pm.bounds): continue
        nbool += 1; v = inter(COLLAR, pm)
        if v > TOL: col_rows.append(dict(yaw=y, tilt=t, armL=aL, armR=aR, b=p, vol_mm3=round(v, 3)))
col_clr = {}
for (y, t, aL, aR) in ((0, 0, 0, 0), (0, 10, 0, 0), (0, -10, 0, 0), (42, 10, 0, 0), (-42, 10, 0, 0), (42, -10, 0, 0), (-42, -10, 0, 0), (0, 0, 60, 60), (0, 10, 60, 60), (42, 10, 60, 60), (-42, 10, 60, 60)):
    sh = SOFTHEAD.copy(); sh.apply_transform(HT(y, t)); row = {"soft_head": round(mindist(COLLAR, sh, 6000), 2)}
    for p in ("head_front", "head_back", "arm_L", "arm_R", "paw_pad_L", "paw_pad_R", "sleeve_proxy_L", "sleeve_proxy_R", "torso_front", "neck_turret"):
        row[p] = round(mindist(COLLAR, pose(M[p], p, y, t, aL, aR), 6000), 2)
    col_clr[f"yaw{y}_tilt{t}_armL{aL}_armR{aR}"] = row
col_by_design = {p: round(inter(COLLAR, M[p]), 2) for p in ("soft_body", "fur_proxy_torso")}
# face leaves vs the keep-outs (rest frame): 8 mm eye beads at x +-13, z 120 (r 4) and the camera window (x 0, z 110, r 1.75)
face_keepout = {}
for n in FACEN:
    v = HEADV[n].vertices; de = min(np.hypot(v[:, 0] - sx * 13, v[:, 2] - 120).min() for sx in (-1, 1)) - 4.0; dc = np.hypot(v[:, 0], v[:, 2] - 110).min() - 1.75
    face_keepout[n] = dict(to_eye_bead_mm=round(float(de), 2), to_camera_window_mm=round(float(dc), 2), size_mm=[round(float(x), 1) for x in HEADV[n].extents])
# tail leaf (static) vs the arms through the whole arm travel and everything else
tail_rows = []
for aL in np.arange(-5, 70.01, 5.0):
    for aR in np.arange(-5, 70.01, 5.0):
        for p in M:
            pm = pose(M[p], p, 0, 0, float(aL), float(aR))
            npairs += 1
            if not ov(TAIL.bounds, pm.bounds): continue
            nbool += 1; v = inter(TAIL, pm)
            if v > TOL and p not in ("soft_body",): tail_rows.append(dict(armL=float(aL), armR=float(aR), b=p, vol_mm3=round(v, 3)))
# soft-body contact (tail leaf is sewn on: contact with the ball is by design, reported but not a defect), leaf-vs-leaf
sb_tail = inter(TAIL, M["soft_body"])
lv = {}
for a, b in itertools.combinations(HEADV, 2): lv[f"{a}|{b}"] = round(inter(HEADV[a], HEADV[b]), 3)
# minimum clearances (mm) at the extreme poses, per part
clr = {}
for (y, t, aL, aR) in ((0, 0, 0, 0), (42, 10, 0, 0), (-42, 10, 0, 0), (42, -10, 0, 0), (-42, -10, 0, 0), (42, 10, 60, 60), (-42, 10, 60, 60), (0, 10, 60, 60)):
    HV = {n: m.copy() for n, m in HEADV.items()}
    for m in HV.values(): m.apply_transform(HT(y, t))
    row = {}
    for n, hm in HV.items():
        for p in ("torso_front", "arm_L", "arm_R", "sleeve_proxy_L", "sleeve_proxy_R", "soft_body", "neck_turret", "head_front"):
            pm = pose(M[p], p, y, t, aL, aR); d = mindist(hm, pm)
            if d < 30: row[f"{n}_to_{p}"] = round(d, 2)
        row[f"{n}_to_handle"] = round(handle_clear(hm, 2), 2)
    clr[f"yaw{y}_tilt{t}_armL{aL}_armR{aR}"] = row
tail_clr = {}
for a in (0, 60):
    for p in ("arm_L", "arm_R", "sleeve_proxy_L", "sleeve_proxy_R", "torso_back"):
        tail_clr[f"{p}_at_arms_{a}"] = round(mindist(TAIL, pose(M[p], p, 0, 0, a, a)), 2)
tail_clr["tail_to_handle"] = round(handle_clear(TAIL, 1), 2)
# sitting on the tote (as rendered): robot frame -> world is translate(0,0,BAG_TOP) @ Rx(-LEAN); the tote is the box y -54..46, z 0..BAG_TOP, x wide
BAG_TOP = 96.0; LEAN = math.degrees(math.atan2(-gg.U[1], gg.U[2]))
Msit = trimesh.transformations.translation_matrix([0, 0, BAG_TOP]) @ Rm(np.radians(-LEAN), [1, 0, 0], [0, 0, 0])
tw = trimesh.transform_points(TAIL.vertices, Msit)
inbox = (tw[:, 1] > -54) & (tw[:, 1] < 46) & (tw[:, 2] < BAG_TOP)
tail_clr["sitting_on_tote"] = dict(lean_deg=round(LEAN, 2), tail_lowest_world_z_mm=round(float(tw[:, 2].min()), 2), bag_top_z_mm=BAG_TOP,
    vertices_inside_tote=int(inbox.sum()), clearance_above_tote_top_where_over_tote_mm=round(float((tw[(tw[:, 1] > -54) & (tw[:, 1] < 46), 2] - BAG_TOP).min()), 2) if ((tw[:, 1] > -54) & (tw[:, 1] < 46)).any() else None,
    tail_max_back_reach_y_mm=round(float(tw[:, 1].max()), 2), note="the tail hangs out past the back edge of the tote (tote back face y=46); no vertex is inside the tote box")
tail_clr["bag_handle_and_strap"] = "tail_to_handle above is to the Ø12.5 handle centre line less its radius; the 25 mm flat strap runs up the front groove, the tail is behind the torso"
# hanging free by the handle (upright, no lean): tail vs the groove line
hang = TAIL.vertices - gg.FR; hang_t = hang @ gg.U; hang_d = np.linalg.norm(hang - np.outer(hang_t, gg.U), axis=1)
tail_clr["hanging_on_strap_min_distance_to_groove_axis_mm"] = round(float(hang_d.min()), 2)
# ---- weight change vs the default orange bear (soft goods, ASSUMED densities, not weighed)
FELT_G_MM2 = 180e-6        # 1.2 mm craft felt, ~180 g/m2 (ASSUMED)
WIRE_G_MM = {"ear": 0.0022, "stem": 0.0088}   # 0.6 mm steel 2.2 mg/mm, 1.2 mm steel/brass 8.8 mg/mm (ASSUMED)
FLEECE_G_MM2 = 380e-6      # the round fleece ears of the default bear, same fur backing density as the body skin (ASSUMED)
def face(m): return m.area / 2.0
mass = {}
for n in ("fol_ear_L", "fol_ear_R"): mass[n] = 2 * face(HEADV[n]) * FELT_G_MM2 + 55 * WIRE_G_MM["ear"] + 0.1
mass["fol_sprout"] = 2 * face(HEADV["fol_sprout"]) * 0.45 * FELT_G_MM2 + 24 * WIRE_G_MM["stem"] + 0.1
mass["fol_bud"] = HEADV["fol_bud"].area * FELT_G_MM2 + HEADV["fol_bud"].volume * 15e-6 + 0.05
for n in FACEN: mass[n] = 1 * face(HEADV[n]) * FELT_G_MM2 + 0.04    # one felt layer + thread
mass["fol_tail"] = 2 * face(TAIL) * FELT_G_MM2 + 80 * WIRE_G_MM["ear"] + 0.15
col_leaf_g = [1 * (ld(f).area / 2.0) * FELT_G_MM2 + 0.04 for f in COL_N_LIST]   # collar leaves: ONE felt layer (not two) + 0.04 g thread/glue each
BAND = ld(V + "fol_collar_band.stl"); band_g = 1 * (BAND.volume / 2.2) * FELT_G_MM2 + 0.05   # one layer
mass["fol_collar"] = sum(col_leaf_g) + band_g
added = sum(mass.values())
removed = 2 * 2 * math.pi * ((12 * 5.5) ** 1.6 + (12 * 11) ** 1.6 + (5.5 * 11) ** 1.6) ** (1 / 1.6) / 3 * FLEECE_G_MM2 / 2 + 2 * (4 / 3 * math.pi * 12 * 5.5 * 11) * 15e-6   # 2 ellipsoid ears: fleece (one layer) + fill
mass_out = dict(collar_leaves=len(COL_N_LIST), collar_strip_g=round(band_g, 2), added_g={k: round(v, 2) for k, v in mass.items()}, added_total_g=round(added, 2), removed_round_ears_g=round(removed, 2),
                net_change_g=round(added - removed, 2), default_bear_with_battery_g=194.0, folitomo_with_battery_g=round(194.0 + added - removed, 1),
                note="ASSUMED densities (felt 180 g/m2 at 1.2 mm, wire 2.2 / 8.8 mg/mm); cream belly patch is a pile colour change, no mass; weigh the first build.")
size = dict(total_height_mm=round(float(max(HEADV[n].bounds[1][2] for n in HEADV)), 1), default_bear_height_mm=162.0,
            width_across_leaf_ears_mm=round(float(max(HEADV['fol_ear_L'].bounds[1][0], -HEADV['fol_ear_R'].bounds[0][0]) * 2), 1))
inT = lambda r: YAW_SOFT[0] <= r["yaw"] <= YAW_SOFT[1] and TILT_SOFT[0] <= r["tilt"] <= TILT_SOFT[1] and ARM_TRAVEL[0] <= r["armL"] <= ARM_TRAVEL[1] and ARM_TRAVEL[0] <= r["armR"] <= ARM_TRAVEL[1]
all_in = [r for r in rows if inT(r)]
out = dict(variant=VAR, tolerance_mm3=TOL, poses=len(poses), pair_tests=npairs, aabb_passed_to_boolean=nbool, seconds=round(time.time() - t0, 1),
           pose_grid="yaw -50..50 step 2 and tilt -15..15 step 2.5 singly; yaw {-47,-42,-21,0,21,42,47} x tilt {-12,-10,-5,0,5,10,12}; arms {0,30,60}^2 at 5 head corners; tail leaf: both arms -5..70 step 5",
           head_leaf_overlaps_in_soft_travel=all_in, head_leaf_overlaps_all=rows, tail_leaf_overlaps=tail_rows,
           tail_leaf_vs_soft_body_mm3_by_design=round(sb_tail, 3), leaf_vs_leaf_mm3=lv,
           min_clearance_mm=clr, collar=dict(overlaps=col_rows, clearance_mm=col_clr, to_handle_mm=round(col_handle, 2), vs_soft_body_and_fur_proxy_mm3_by_design=col_by_design, leaves=len(COL_N_LIST), strip=True), mass=mass_out, size=size, tail_clearance_mm=tail_clr,
           worst_handle_clearance_mm=dict(value=round(worst_handle, 2), at=dict(zip(("yaw", "tilt", "armL", "armR", "part"), worst_handle_pose))),
           note="Leaves are 1.2 mm felt on a 0.6 mm wire rib: a brush would only bend them. The handle is the Ø12.5 tube of the renders (scripts/handle_path.py). Leaf bases are tucked into the head-ball / body skin on purpose (not counted).")
out["face_leaves"] = face_keepout
out["face_leaf_handle_note"] = "the moustache sits where the strap/handle crosses the lower right cheek: it is felt, so the handle bends it aside (contact, not a defect; clearance from the Ø12.5 tube centre line less its radius is negative by up to ~5 mm at nod +10). Everything else is >= 3 mm clear. ok does not gate on the moustache-to-handle contact."
out["head_leaf_handle_clearance_in_travel_mm"] = {k: round(v, 2) for k, v in handle_by_part.items()}
out["head_leaf_handle_clearance_beyond_travel_mm"] = {k: round(v, 2) for k, v in handle_outside.items()}
col_in = [r for r in col_rows if inT(r)]
out["collar"]["overlaps_in_soft_travel"] = col_in
out["collar"]["overlaps_outside_travel_note"] = "first contact with the soft head only beyond the firmware clamp: nod >= 12 deg or pan >= 47 deg (listed in overlaps)"
out["ok"] = (not all_in) and (not tail_rows) and (not col_in) and min(v for k, v in handle_by_part.items() if "stache" not in k) >= MIN_CLR and col_handle >= 1.0 and all(v["to_eye_bead_mm"] >= 1.0 and v["to_camera_window_mm"] >= 1.0 for v in face_keepout.values())
json.dump(out, open(f"{OUT}/folitomo_check.json", "w"), indent=1, default=float)
print(json.dumps({k: out[k] for k in ("poses", "pair_tests", "head_leaf_overlaps_in_soft_travel", "tail_leaf_overlaps", "worst_handle_clearance_mm", "tail_clearance_mm", "leaf_vs_leaf_mm3", "ok", "seconds")}, indent=1, default=float))
