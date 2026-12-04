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
