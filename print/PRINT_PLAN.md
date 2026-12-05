# Tomo (Folitomo skin) print plan: Bambu Lab P1S "megaman" + AMS

Source: `Hewlbern/Tomo` main, STLs from `stl/` after the print-readiness fixes in commit 51b4044 (regenerated with
`scripts/build_stl.sh`). The Folitomo skin changes no printed part, so this plan also prints the orange bear.
The felt leaf templates (`stl/variants/folitomo/`) and `stl/reference/` are **not printed**.

Kit folder: `/workspace/tomo_print_kit/` (zip: `/workspace/tomo_print_kit.zip`; the 3MFs are not in the repo, rebuild them with `print/prepare.py`). Each plate comes as a `.3mf` project (already sliced: G-code, thumbnails and
profiles inside), a `.gcode`, and `_preview.png` / `_top.png` images (support toolpaths drawn in orange). The oriented
STLs are in `src/`, the profiles in `profiles/`, and the per-part orientation and source hashes in `mesh_audit.json`.
To rebuild: `python3 prepare.py` (headless Bambu Studio 02.08.02.61).

## Update 2 Dec 2026: the whole build in Bambu Matte PLA (no PETG HF)

Mike printed P5 (head) and P4 (torso) in Matte PLA and wants the rest in the same PLA. P0–P2 were re-sliced with
`Bambu PLA Matte @BBL P1S 0.4 nozzle`. The structural settings are unchanged, under process
`Tomo mech PLA-Matte 0.20 4w 25gyroid tree35`: 0.20 mm layers, 4 walls, 5 top / 4 bottom, 25 % gyroid, tree(auto)
supports at 35°, 5 mm brim. Cooling is the normal PLA profile (220 °C, 55 °C textured plate, fan 100 %); print
with the door closed. Orientation and placement are the same as the PETG plates.

| # | File (new) | Parts | Time | Filament | Part / support | Status |
|---|---|---|---|---|---|---|
| 0 | `P0_coupon_PLA-Matte.3mf` | coupon | 0 h 52 m | 26.9 g | 26.0 / 0.7 g | to print first |
| 1 | `P1_neck_mech_PLA-Matte.3mf` | yaw_collar, neck_turret, tilt_hub, yaw_coupler, yaw_retainer_A/B, yaw_thrust_washer | 1 h 54 m | 44.6 g | 33.3 / 10.3 g | to print |
| 2 | `P2_tray_arms_PLA-Matte.3mf` | tray, arm_L, arm_R | 1 h 07 m | 29.2 g | 24.8 / 4.2 g | to print |
| 3 | `P3_paw_pads_TPU-ext.3mf` | paw_pad_L/R | 0 h 21 m | 2.1 g | — | still TPU (see below) |
| 4 | `P4_torso_shells_PLA-Matte.3mf` | torso_front/back | — | — | — | **printed** |
| 5 | `P5_head_shells_PLA-Matte.3mf` | head_front/back | — | — | — | **printed** |

Remaining: P0 + P1 + P2 = **3 h 53 m, 100.7 g of Matte PLA**, plus P3 if the pads stay TPU. The `*_PETG-HF.3mf`
files are superseded; they stay in the kit in case PETG is wanted later. Each new plate has `_preview.png` and
`_top.png` next to it.


## Update 5 Dec 2026: P4 torso-seam reprint (do not start the print from this kit)

The printed P4 torso halves do not click together either: same 0.30 mm closed-groove lands, same dropped front rim.
`seam_male_torso` / `seam_fem_torso` now use the head's inner rebate (details: `print/TORSO_SEAM.md`).

| File | Parts | Material (AMS) | Process | Time | Filament | Part / support |
|---|---|---|---|---|---|---|
| `P4_torso_shells_PLA-fix.3mf` | torso_front, torso_back | Bambu PLA Basic, green `#00AE42`, **AMS slot A3** | `Tomo shell PLA-Basic 0.16 4w 25gyroid bp-tree35` (seam-down, see the surface-finish note below) | **6 h 01 m** | **118.6 g** | 82.1 / 35.4 g |

Kit path: `/workspace/tomo_print_kit/P4_torso_shells_PLA-fix.3mf` (plus `.gcode`, `_preview.png`, `_top.png`,
`_seam_old_vs_new.png`, `_seam_toolpaths.png`). Reprint **both** halves: a new front does not take the old 1.2 mm lip.
The original 1-wall / 10 % P4 was 4 h 04 m, 82.0 g.

### Surface finish fix (5 Dec 2026, P4 only)

The printed torso came out rough and jagged on the outside. Causes, from the old P4 3MF/gcode:
1. **Dome-down orientation put the visible outer skin on tree supports.** Support contacts on the outer skin: back 3266,
   front 1132 points (z 0.2 to 35.8 mm), including rings around the lightening windows. The first P4-fix slice was still
   dome-down (back 3213, front 1065), so it would have scarred the same way.
2. Supports were allowed to grow from the model, so they also landed on the curved skin and the lower window edges.
3. The light shell profile made the support-facing skin thin: 1 wall, 2 top / 2 bottom layers, 10 % gyroid.
4. Outer wall at 200 mm/s and 0.20 mm layers on steep curves gave visible stair-stepping. The aligned seam ran down the visible curve.

Changes in the slice (no SCAD change needed):
- **Seam-down / dome-up** for both halves (per-plate override in `prepare.py`): the outer skin is self-supporting.
- `Tomo shell PLA-Basic 0.16 4w 25gyroid bp-tree35`: 0.16 mm layers, supports **from the build plate only**
  (they land on the plate or the hidden inner face), 3 interface layers at 0.2 mm top Z gap, outer wall 120 mm/s with
  overhang slowdown on, seam at the **back** (the hidden edge), 6 top / 5 bottom layers, 4 walls, 25 % gyroid, detect_thin_wall, 5 mm brim.
- Result: outer-skin contacts are down to back 53 and front 54. They sit on the neck-opening rim at the dome top (under the head),
  the shoulder hinge-ear faces (under the arms) and two back side-window roofs. The windows themselves no longer get supports. Image:
  `renders/P4_torso_shells_PLA-fix_support_contact_before_after.png`.
- Trade-off: the back half's 1.0 mm lip is on the bed, so the outer 1.55 mm of its land prints as a short overhang at z 1.0
  (overhang wall, slow, full fan). That face sits inside the joint. A small droop there only lands on the 0.4 mm axial gap. Supports cannot fit under a 0.8 mm gap.
- Time 6 h 01 m vs 4 h 35 m for the dome-down 0.20 mm slice (support 35.4 g, all on the inside).



## Update 4 Dec 2026: P5 head-seam reprint (do not start the print from this kit)

The printed `P5_head_shells_PLA-Matte` halves do not close. The closed mid-wall groove left 0.30 mm lands,
thinner than one 0.42 mm extrusion; with thin-wall detection off, the slicer dropped the front rim in the
groove band (~1.45 mm short). The back lip is present but has no groove to enter. Details and salvage advice
are in `print/HEAD_SEAM.md`.

The CAD is now an inner rebate (0.85 mm outer land, 0.35 mm side / 0.40 mm axial clearance). Re-slice:

| File | Parts | Material (AMS) | Process | Time | Filament | Part / support |
|---|---|---|---|---|---|---|
| `P5_head_shells_PLA-fix.3mf` | head_front, head_back | Bambu PLA Basic, official green `#00AE42`, **AMS slot A3** | `Tomo shell PLA-Basic 0.20 4w 25gyroid tree35` (same 4 walls / 25 % gyroid / tree 35 / 0.15 mm elephant foot as the P1/P2 PLA plates, `detect_thin_wall` on) | **2 h 10 m** | **48.8 g** | 38.0 / 10.6 g |

Kit path: `/workspace/tomo_print_kit/P5_head_shells_PLA-fix.3mf` (plus `.gcode`, `_preview.png`, `_top.png`).
CAD cross-section of the old groove vs the new rebate: `print/seam_old_vs_new.png` and
`P5_head_shells_PLA-fix_seam_old_vs_new.png` next to the 3MF. Front toolpaths in the joint band:
`print/renders/P5_head_shells_PLA-fix_seam_toolpaths.png` (old = bosses only; new = continuous land).
Orientation is unchanged (dome down, seam up). Heavier than the original 1-wall / 10 % P5 (1 h 58 m, 38.5 g)
because this plate uses the structural P1/P2 settings.

The torso used the same closed-groove numbers (0.30 mm lands); it is fixed in the 5 Dec update above.

### PLA cautions for the mechanical parts

- **Heat (servos):** PLA starts to soften at about 55–60 °C. An FS90 runs warm when it moves and gets hot if it
  stalls, and the pan servo hangs from the yaw_collar hangers while the tilt servo is screwed into the turret
  cradle. At normal duty this is fine. Keep the firmware clamps (pan ±42°, tilt ±10°) so neither servo sits stalled
  on a hard stop, use the INA219/eFuse limp-on-overload, and never leave Tomo in a hot car or in sun on a bag. A
  warped collar or cradle would bind the pan bearing or misalign the tilt axis.
- **Creep at the shoulder hinge:** the torsion spring holds each arm closed on its printed stop lug all the time
  (about 112 N·mm at rest and 303 N·mm, about 45 N on the lug face, at the 60° open stop). PLA creeps under
  constant load, so over weeks the rest angle can drift and the lug can deform, especially when warm. The torso
  ears are already PLA. Watch the closed angle, and if it drifts, reprint the arms (P2 is about 1 h) or switch the
  arms to PETG.
- **Screws into PLA:** the M2.5 horn screws, the M2 retainer screws and the servo self-tappers go into 1.7–2.1 mm
  pilots. PLA is brittle there, so drive the screws snug, not tight, and don't re-tap holes repeatedly. The
  thread-formed M3 shoulder pins go into the PLA torso ears: cut the thread once, then leave them.
- **Small thin parts:** yaw_retainer_A/B (3 mm half-rings with 2.6 mm walls) and the 2 mm coupler blade can snap
  if levered during assembly or in a drop. Print a spare set; they are 0.9 cm³ each.
- **Arms:** the band is 6 × 14 mm. PLA is stiffer but less impact-tough than PETG, so it may crack if the arm is
  forced past the 60° stop or dropped open.
- **Yaw bearing:** PLA on PLA (journal in skirt, washer) runs fine at these speeds but can squeak or wear. A little
  dry PTFE lube helps. PLA shrinks less than PETG, so fits land closer to nominal; the P0 coupon confirms the
  0.35 mm running fit and the 0.3 mm tab/pocket in the actual PLA.
- **Paw pads:** these need TPU (they squash and give the grip friction). A PLA pad would be rigid and slippery, so
  P3 stays TPU on the external spool. If there's no TPU, leave the pads off for now (the rigid arm stays 1.4 mm
  clear of the handle) and add stick-on silicone or felt pads, accepting a weaker grip.

## Original plates (PETG HF plan, 1 Dec)

The times and weights below are the slicer's figures for P1S, 0.4 mm nozzle, textured PEI. The "part" and "support"
columns are split out from the G-code by feature type.

| # | File | Parts | Material (AMS slot) | Supports | Time | Filament | Part / support |
|---|---|---|---|---|---|---|---|
| 0 | `P0_coupon_PETG-HF.3mf` | coupon (journal + skirt, washer, tab/pocket, FS90 seat) | Bambu PETG HF | tree, a little under the skirt lip | 0 h 55 m | 25.3 g | 24.4 / 0.6 g |
| 1 | `P1_neck_mech_PETG-HF.3mf` | yaw_collar, neck_turret, tilt_hub, yaw_coupler, yaw_retainer_A, yaw_retainer_B, yaw_thrust_washer | Bambu PETG HF | tree under the collar flange and inside the turret bore (under the slot bars and cradle) | 1 h 57 m | 41.0 g | 31.3 / 8.8 g |
| 2 | `P2_tray_arms_PETG-HF.3mf` | tray, arm_L, arm_R | Bambu PETG HF | tree under the arm knuckles and tray wrap bar | 1 h 15 m | 26.8 g | 23.3 / 3.4 g |
| 3 | `P3_paw_pads_TPU-ext.3mf` | paw_pad_L, paw_pad_R | Bambu TPU 95A HF on the **external spool** (not the AMS) | none | 0 h 21 m | 2.1 g | 1.9 / 0 g |
| 4 | `P4_torso_shells_PLA-Matte.3mf` | torso_front, torso_back | Bambu PLA Matte (green, any colour works under the fur) | tree under the lower outer curve and the inner ears/bosses | 4 h 04 m | 82.0 g | 51.1 / 30.7 g |
| 5 | `P5_head_shells_PLA-Matte.3mf` | head_front, head_back | Bambu PLA Matte | tree under the lower outer curve and the camera pod / hub socket | 1 h 58 m | 38.5 g | 23.6 / 14.8 g |
| | **Total** | 17 parts | PETG HF 93.1 g, PLA Matte 120.5 g, TPU 2.1 g | | **10 h 29 m** | **215.7 g** | 155.6 / 58.3 g |

Without the coupon, the robot's printed parts weigh about **131 g**. The weight budget in `results/metrics_v01.json`
assumes **61.5 g** for the four shells; the sliced shells come to **74.7 g**, about 13 g more, so a Folitomo built to
this profile would weigh about 212 g instead of 198.8 g, over the 200 g ceiling. Ways to bring it down: 0.16 mm layers
with 0 % infill on the shells, or wider lightening windows. Weigh the printed shells before deciding.

## Why this order

1. **P0 coupon first.** Check the journal turns freely in the skirt (0.35 mm radial), the washer is flat, the
   10 mm tab drops into its pocket, and an FS90 sits in the seat with 1.7 mm pilots. If it is tight, change the
   SCAD clearances before printing anything else.
2. **P1 neck mechanism.** This is the most precise plate. Dry-fit collar + washer + turret + retainers + coupler
   on a servo before the shells.
3. **P2 tray + arms.** Check the shoulder pin (M3 in the Ø3.4 knuckle bore) and the spring recess.
4. **P3 TPU pads.** These are quick, but the external spool needs a filament swap, so run them while you are at the printer.
5. **P4 and P5 shells** last, since they are long and purely cosmetic.

## Settings (stored in each 3MF; choose "load project settings" when Studio asks)

- **Printer:** P1S 0.4 mm, textured PEI plate. The start G-code is the real P1S template (the resolver that merges the includes, as used for the ODM TPU soles).
- **PETG HF plates (P0–P2):** `Tomo mech PETG-HF 0.20 4w 25gyroid tree35`: 0.20 mm layers, 4 walls, 5 top / 4 bottom, 25 % gyroid; tree(auto) supports at 35° from build plate and model, 0.2 mm Z gap, 0.4 mm XY gap, 2 interface layers; 5 mm outer brim; 0.15 mm elephant-foot compensation. Filament `Bambu PETG HF @BBL P1S 0.4 nozzle`. **Print with the door ajar or the top glass off.**
- **PLA Matte plates (P4–P5):** `Tomo shell PLA-Matte 0.20 1w 10gyroid tree35`: 1 wall, 2 top / 2 bottom, 10 % gyroid (the light shell profile the weight budget assumes), same tree supports and brim. Filament `Bambu PLA Matte @BBL P1S 0.4 nozzle`. Door closed is fine.
- **TPU plate (P3):** `Tomo pad TPU95A 0.20 3w 100 nosup`: 3 walls, 100 %, no supports, 3 mm brim, 20 mm/s first layer. Filament `Bambu TPU 95A HF @BBL P1S` with max volumetric speed lowered to 6 mm³/s. In the Print dialog **untick "Use AMS"** (or map to Ext). Dry the TPU first if the bag has been open.
- **AMS mapping:** each plate uses one filament (slot 1 in the project). Map it to the AMS slot that holds the right spool in the Send dialog. The colour in the project is nominal.

## Orientation

| Part | Orientation | Why |
|---|---|---|
| coupon | flat as modelled | journal / skirt axes vertical |
| yaw_collar | assembled Z-up, hangers on the bed | Ø44 journal axis vertical; thrust face up (no elephant foot on bearing faces) |
| neck_turret | skirt down, as designed | the 30° cone keeps supports off the bearing faces |
| tilt_hub | horn-side disc face on the bed | flat mating face; screw holes vertical |
| yaw_coupler | disc down, blade up | horn-screw holes vertical |
| retainers, washer | flat | — |
| tray | upright as assembled | tabs vertical; Pi standoff holes horizontal |
| arm_L / arm_R | assembled Z-up | layers run along the band (strength); Ø3.4 pin bore vertical and round |
| paw pads | sleeve axis vertical, closed paw-tip end down | no supports in a 1.5 mm TPU sleeve |
| torso / head halves | dome down, seam face up | ~35 % less support than seam-down (45 g vs 67 g); seam lip and groove print as clean top faces with no elephant foot. Supports sit under the lower outer curve (under the fur) |

## Before assembly

- Remove all support, especially inside the turret bore (the slot walls) and around the shell ears and bosses.
- Check that the small holes are open: Ø1.7 servo pilots, Ø2.1/2.8 M2.5 seam holes, Ø2.4 mic port, Ø2.2 grille.
- The assembly fit check on the STLs is in `print/FIT_CHECK.md` in the repo.

## Status

Nothing has been sent to the printer. Mike starts each job from Bambu Studio on the Mac (see the send-route note in the report).
