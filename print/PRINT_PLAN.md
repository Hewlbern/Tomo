# Tomo (Folitomo skin) print plan: Bambu Lab P1S "megaman" + AMS

Source: `Hewlbern/Tomo` main, STLs from `stl/` after the print-readiness fixes in commit 51b4044 (regenerated with
`scripts/build_stl.sh`). The Folitomo skin changes no printed part, so this plan also prints the orange bear.
The felt leaf templates (`stl/variants/folitomo/`) and `stl/reference/` are **not printed**.

Kit folder: `/workspace/tomo_print_kit/` (zip: `/workspace/tomo_print_kit.zip`; the 3MFs are not in the repo, rebuild them with `print/prepare.py`). Each plate comes as a `.3mf` project (already sliced: G-code, thumbnails and
profiles inside), a `.gcode`, and `_preview.png` / `_top.png` images (support toolpaths drawn in orange). The oriented
STLs are in `src/`, the profiles in `profiles/`, and the per-part orientation and source hashes in `mesh_audit.json`.
To rebuild: `python3 prepare.py` (headless Bambu Studio 02.08.02.61).

## Plates (print in this order)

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
