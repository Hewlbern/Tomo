# Head seam fit check (rebate redesign)

The closed mid-wall groove on `head_front` left **0.30 mm** outer and inner lands
(wall 2.4 mm, lip inset 0.55, width 1.30, clearance 0.25). Both are thinner than
one 0.42 mm extrusion. With `detect_thin_wall` off, the P5 slicer dropped those
lands: the last ~1.45 mm of the front rim was not printed, so the back lip had
no groove to enter and the skins could not close flush.

## New joint (CAD, then `scripts/lighten_shells.py`)

Inner rebate on the front: one solid outer land `H_LAND=0.85` mm, open to the
inside. Lip on the back: width 0.85 mm, height 1.00 mm (45° tip chamfer stays
inside that height). Side clearance 0.35 mm, axial gap 0.40 mm
(`H_REB_D=1.40`). Dome-down / seam-up orientation is unchanged.

## STL checks (trimesh, after lightening)

| Check | Result |
|---|---|
| Solids / watertight | 1 solid each, watertight, consistent winding |
| Volume | front 15.28 cm³ (7 windows), back 16.22 cm³ (10 windows) |
| Boolean overlap front ∩ back | 0.0 mm³ |
| Side clearance (44 clean stations, z 104–146, both sides) | 0.358–0.395 mm (min 0.358, median 0.374) |
| Axial clearance (lip tip to rebate floor) | 0.400 mm at every station |
| Closest lip vertex to front | min 0.349 mm, median 0.50 mm |
| Collision under the lip at y=−1.20 | none |
| Lip vs Ø7 screw bosses (r=3.5 mm) | 0 mm³ overlap |
| Lightening windows | well inboard (typical \|y\|≈26 mm), not in the land |
| General wall (sections away from the seam) | min 1.67 mm (window/feature edges); typical ~2.5–3.1 mm |
| Rebate land width | typical 0.91–0.96 mm; thinnest 0.69 mm at z≈103.9 (neck transition), still >0.42 mm |

At z≈101.9 (neck opening) the front land has not yet started and the back lip
runs near the outer skin for a short stretch — same rim region as the old
design, no collision.

Cross-section (old closed groove vs new rebate): `print/seam_old_vs_new.png`.

## Torso (same closed-groove design; not changed)

`seam_male_torso` / `seam_fem_torso` still use `LIP_IN=0.55`, `LIP_W=1.30`, `SEAM_LIP_CLR=0.25`.
Measured lands on the current torso STLs: outer **0.298–0.301 mm** at 40/40 stations, inner
**0.299–0.301 mm** where the groove is closed (28/30 < 0.42 mm). That is the same CAD risk as the head.

P4 gcode confirms it: in the groove-depth band the front rim toolpaths were dropped (only the bosses
print up to the seam). Mike said the torso printed fine, and it can still be screwed together on the
four bosses with a ~1.45 mm skin gap (the 1.2 mm lip does not bottom; ~0.25 mm spare to the recessed
wall). Fur will hide most of that gap. **Do not reprint P4** unless a flush rim is wanted later; the
same rebate fix would apply.

## Re-slice (not started on the printer)

`/workspace/tomo_print_kit/P5_head_shells_PLA-fix.3mf` — Bambu PLA Basic, official green `#00AE42`,
AMS slot A3, process `Tomo shell PLA-Basic 0.20 4w 25gyroid tree35` (`detect_thin_wall` on, otherwise
the same 4 walls / 25 % gyroid / tree 35 as the P1/P2 PLA plates). Dome-down / seam-up is unchanged.

- Time / filament: **2 h 10 m, 48.8 g** (38.0 g part / 10.6 g support; re-sliced 5 Dec with the boss fix). The original 1-wall / 10 % P5 was 1 h 58 m, 38.5 g.
- Previews: `print/renders/P5_head_shells_PLA-fix_preview.png`, `_top.png`
- Joint-band toolpaths (old bosses-only vs new continuous land): `print/renders/P5_head_shells_PLA-fix_seam_toolpaths.png`
- CAD seam comparison: `print/seam_old_vs_new.png`

## Salvage of the already-printed P5 halves

Do **not** file the back lip hoping the halves will close flush. The missing feature is about **1.45 mm of
front rim**, not an oversize lip. Sanding away the 1.2 mm lip cannot restore the front wall.

The lip can sit in the recessed front wall without hitting the floor (~**0.25 mm** spare). The four M2.5
bosses still meet and will hold the halves; expect a **~1.45 mm gap at the outer skin**. Optional: glue the
lip to that recessed face and fill the skin gap (or hide it under fur). A reprint of at least the front
from `P5_head_shells_PLA-fix.3mf` is needed for a proper flush joint.

## Boss fix (5 Dec 2026): head boss faces meet again

The first head rebate cut (`head_ribbon(H_LAND, 30)`) was 30 mm deep and trimmed the four `head_front` screw
bosses back to y = −1.4 mm, leaving a 1.4 mm gap to the `head_back` boss faces. The cut is now limited to the
wall band (`H_REB_W = 2.4 − 0.85 + 0.05`, i.e. 0.85 … 2.45 mm from the skin), as on the torso.

| Check (58 stations, 56 with lip) | 30 mm cut | wall-band cut |
|---|---|---|
| Front boss faces (±32, z 106; ±27, z 136) | end at y = −1.4 | reach y = 0, meet the back bosses face to face (94–100 % solid ring round the hole on both faces) |
| head_front volume | 15.28 cm³ | 15.59 cm³ (7 windows) |
| Overlap front ∩ back | 0 | 0 |
| Outer land | 0.850–0.960 mm | 0.850–0.960 mm |
| Side clearance | 0.350–0.395 mm | 0.350–0.395 mm |
| Axial clearance | 0.400 mm | 0.400 mm |
| Lip inner face to front material | open | 0.41–1.60 mm at 14 stations (bosses), open elsewhere |
| Front wall < 0.42 mm in any print layer | 0 | 0 (back: only the chamfered lip tip's top 0.05 mm) |

The posed test copies in `check/` were re-exported from this SCAD, so the sweep self-check is back to
0.0009 mm (it flagged 1.15 mm against the old head geometry). assembly_check, sim_v01 (no rigid overlaps,
static_ok) and fit_audit (0 fails) pass.
