# Torso seam fit check (rebate redesign, Dec 2026)

Same root cause as the head: the closed mid-wall groove on `torso_front` (lip inset 0.55, width 1.30, clearance
0.25 in a 2.4 mm wall) left **0.30 mm** outer and inner lands. In the seam-up print orientation every layer in the
groove band had ~**125 mm²** of wall thinner than one 0.42 mm extrusion, and the P4 gcode shows the slicer dropped
the front rim there (only bosses reached the seam). The halves cannot close flush or click together.

## New joint

`seam_male_torso` / `seam_fem_torso` now use the head's inner rebate: 0.85 mm outer land on `torso_front`, rebate
open to the inside, lip on `torso_back` 0.85 × 1.00 mm, 0.35 mm side / 0.40 mm axial clearance, 45° lead-in
chamfers (lip tip and land mouth). Unlike the head, the torso rebate only removes the **wall band**
(0.85 mm … 2.45 mm from the skin), so the M2.5 seam bosses, tray-tab blocks and other internal features on
`torso_front` still reach the seam plane y = 0.

## STL checks (trimesh, after lightening)

| Check | Old | New |
|---|---|---|
| Solids / watertight / winding | 1 / yes / yes each | 1 / yes / yes each |
| Volume front / back | 39.03 / 33.94 cm³ | 39.13 / 33.75 cm³ (21 / 12 windows, unchanged) |
| Boolean overlap front ∩ back | 0.0 mm³ | 0.0 mm³ |
| Lip depth into front | 1.20 mm | 1.00 mm |
| Outer land (60 stations round the whole seam, sides + base) | 0.297–0.302 mm | **0.843–0.856 mm** |
| Side clearance, lip outer face to land | 0.25 mm | **0.347–0.353 mm** |
| Lip inner face to front material (bosses / tab blocks) | 0.25 mm (closed inner land) | 0.396–0.602 mm where present (14 stations), open elsewhere (46) |
| Axial clearance, lip tip to rebate floor | 0.25 mm | **0.400 mm** at all 60 stations |
| Lip vertex to front, min | 0.247 mm | 0.347 mm |
| Front material crossing the lip at y = −0.5 / −1.2 | none | none |
| Front wall thinner than 0.42 mm per print layer (y-sections −1.39 … −0.03) | ~125 mm² every layer | **0** |
| Back: thinner than 0.42 mm | none | only the chamfered lip tip, top 0.05 mm layer (0.31 mm wide) |
| Seam bosses (±24, z 12; ±30, z 79) on the front reach y = 0 | yes | yes (same face area as before) |

Mic pocket (y −50 … −29), speaker frame (back wall), hinge ears (y ≤ −8.8), belly groove (front centre) and the
lightening windows are all well away from the seam band.

## Assembly and motion

`scripts/assembly_check.py`: all printed parts one solid, no new static overlap (only the known
dummy_servo_yaw | dummy_horn_yaw 2.0 mm dummy-on-dummy), torso and head seam screws and lips pass.
`scripts/sim_v01.py`: no rigid overlaps in travel, static_ok true, arm clearances unchanged.
`scripts/fit_audit.py`: 0 fails (seam row updated for the 1.0 mm lip).

Cross-section, old vs new: `print/torso_seam_old_vs_new.png`.

## Salvage of the printed P4 halves

Do not file the back lip hoping the halves will close flush: the missing part is ~1.45 mm of front rim. The back lip
(1.2 mm) can sit in the recessed front wall with ~0.25 mm to spare, so the four M2.5 bosses still meet and screw
together; expect a ~1.45 mm gap at the outer skin all round the side seam. Glue the lip to the recessed face if
wanted and fill or hide the gap under the fur. For a flush joint reprint **both** halves from
`P4_torso_shells_PLA-fix.3mf`: the old 1.2 mm lip (s −1.85 … −0.55 from the skin) would hit the new 0.85 mm land by
0.30 mm, so a new front does not take the old back.

## Surface finish (5 Dec 2026)

P4-fix is now printed seam-down / dome-up with build-plate-only supports, 0.16 mm layers, back seam and a slower outer wall.
The causes and before/after support contact are in `PRINT_PLAN.md` ("Surface finish fix") and
`renders/P4_torso_shells_PLA-fix_support_contact_before_after.png`. Seam-layer toolpaths: `renders/P4_torso_shells_PLA-fix_seam_toolpaths.png`.
