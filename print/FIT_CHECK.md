# Tomo STL assembly fit check (print readiness), 1 Dec 2026

This check runs on the **exported STLs** in `stl/` plus the `stl/reference/` dummies (FS90 servos and horns, Pi/brain
envelope, camera, speaker, amp, mic) in their assembled positions. It is CAD only: nothing has been printed or measured.
It uses three scripts:

- `scripts/assembly_check.py` (new) checks connectivity, all-pairs static interference and seam/pad mating → `results/assembly_check.json`.
- `scripts/sim_v01.py` runs the imposed-motion sweep → `results/summary_sweep.json`, `results/interference_events.csv`.
- `scripts/fit_audit.py` runs 27 per-feature fits → `results/fit_audit.json`.

Folitomo copies of all three are under `results/variants/folitomo/`.

## Defects found and fixed (commit 51b4044)

| Part | Defect in the STL | Fix in `cad/evokin_v01.scad` |
|---|---|---|
| neck_turret | The coupler-slot walls were **2 loose bodies** floating 5.8 mm inside the cone, so pan drive was not tied to the turret | Two 2 mm bars over the blade (z 100–104.5) join the walls to the cone and deck ring. They stay clear of the FPC slot (\|y\| ≤ 1.25) and the wire slots |
| tray | The amp pocket frame was a **loose body**, 0.5 mm off the spine | Frame now spans y 2.5–9.5, fused to the spine |
| torso_front | The front-right collar-screw boss rib ran through the mic slot, which **cut off** its M2.5 pilot end | That rib now runs along +x to the wall |
| torso_front | The Ø8 mic boss floated 8 mm inboard of the wall, leaving **loose islands** and a board in mid-air | A solid block from the curved wall to y −29.2, with the 0.3 mm/side mic recess cut into it; the port is still Ø2.4 |
| mic (MIC_Z) | The breakout top ran **1.35 mm into the yaw collar flange** | z 80 → 78 |
| yaw_retainer_A/B | OD 48 sat **1.65 mm inside the turret skirt wall** (307 mm³ each), so the rings could not be fitted | OD 44.4 slides up into the Ø44.7 skirt bore (0.15 mm radial); the radial M2 threads into the skirt and pins the ring |
| yaw_coupler | The FS90 spline tip stood **2 mm into the coupler disc** (Ø3 centre hole) | Centre hole is now Ø5.5 (FS_SPLINE_D + 0.8, same as tilt_hub) |

## Results after the fixes

| Joint / check | Result | Measured |
|---|---|---|
| Every printable part is 1 solid, watertight and winding-consistent (17 parts) | PASS | All 17 have 1 solid (the coupon also has one designed internal void). The largest part, torso_front at 107.5 × 97.9 × 45.5, fits the 256 bed |
| Static all-pairs interference, assembled pose (printed + dummies, including pairs the sweep treats as "seated") | PASS | No printed↔printed or printed↔dummy overlap deeper than 0.2 mm. tilt_hub↔tilt-servo spline 0.11 mm³ (0.01 mm facet sliver). Only the dummy horn on the dummy servo boss overlaps (dummy↔dummy, horn seated on its spline) |
| Torso seam: lip in groove | PASS | 0.0 mm³ overlap, male lip 1.2 mm, groove clearance 0.25 mm design |
| Torso seam screws (4 × M2.5) | PASS | Coaxial; front clearance Ø2.80, back pilot Ø2.10, bosses in both halves |
| Head seam: lip + 4 × M2.5 | PASS | 0.0 mm³; Ø2.80 / Ø2.10, coaxial |
| Yaw journal in turret skirt | PASS | Journal Ø43.95, skirt Ø44.65, 0.35 mm radial |
| Yaw thrust washer | PASS | Washer 97.4–98.2, head floor 98.6, 0.30 mm axial gap design |
| Yaw retainers under journal lip | PASS | 0.35 mm axial play, Ø2.30 retainer hole, Ø1.70 skirt pilot; no overlap with the skirt any more |
| Coupler blade in turret slot | PASS | Blade 2.00 mm in a 2.70 mm slot, 0.35 mm per side, ≈5° backlash |
| Pan servo seat (collar) | PASS | Pilots Ø1.70 at the official 27.7 span, servo↔collar 0.0 mm³ |
| Tilt servo seat (turret cradle) | PASS | Pilots Ø1.70; servo↔turret, head and camera 0.0 mm³ |
| Tilt hub key in head_back | PASS | Head↔turret 0.6 mm, head↔tilt servo 1.5 mm, head↔collar 5.6–7.0 mm across tilt |
| Shoulder hinge (each arm) | PASS | Ear pilot Ø2.50 (M3 thread-forming), knuckle bore Ø3.40 (0.2 mm radial on M3), knuckle↔ear 0.4 mm axial, spring recess Ø11.0 |
| Arm stops | PASS | First contact −0.5° closing and 60.5° opening (design 0° / 60°) |
| Paw pads on arms | PASS | 0.0 mm³ overlap; 42–43 % of the pad surface within 0.3 mm of the paw (bonded fit) |
| Tray tabs in torso pockets | PASS | 10 × 3 × 10 tab in a 10.6 × 3.6 × 10.6 pocket (0.3 mm per side) |
| Speaker, amp, mic, camera, Pi envelope | PASS | 0.0 mm³ each; mic recess 0.3 mm/side at z 78, port Ø2.4 aligned |
| Motion sweep (537 poses: pan ±50°, tilt ±25°, arms −5…70°, cross grid) | PASS | **0 rigid overlaps inside travel** (pan ±42°, tilt ±10°, arms 0–60°). First contacts: pan ±47° (printed stop), nod down 13.5°, look up −23.5°. STL transforms validated against OpenSCAD posed exports to 0.0008 mm |
| fit_audit (27 interfaces) | PASS | 27 / 27 |

Caveat: the FS90 servo, horn and electronics dummies are envelopes taken from the drawings and assumptions in
`results/fit_audit.json`. Measure the real parts on arrival, and print the coupon first.
