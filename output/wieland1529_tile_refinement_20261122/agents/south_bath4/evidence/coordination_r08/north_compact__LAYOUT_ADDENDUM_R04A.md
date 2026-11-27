# Native setout supplement to r04
2026-11-22. Source-derived coordination, not a field survey, construction layout or accepted finish extent. SCHEMES.md r04 and its product choices remain unchanged.

## Evidence and method
COMPACT_SETOUT_BASIS.json is produced by derive_compact_setout_basis.py from the integrator's immutable North-room-face-probe.json and finish-scope-targets.json, together with native/checks/North-final-r01.json. Their source model identity is the same r01 SHA256 76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d. The target receipt's probe hash was checked before calculation. No Blender process, model opening/save, fixture movement or schedule edit occurred.

The selected original feature-wall polygons were clipped to the two above-counter study rectangles. Their clipped areas agree with those rectangles within floating-point precision. This checks source polygon coverage; actual upper/bottom finish limits, concealed areas, physical assemblies and field verification remain separate. The stock study deliberately excludes the under-counter/concealed wall. Do not change or extend that area by assumption.

## Lower Powder — actual asymmetry
The existing room-facing side planes are X -8.683730125 m (wall 11221731, normal +X) and X -7.645504475 m (wall 12635534, normal -X). The feature face is Y 21.188171387 m, normal +Y, on wall 18798112. Looking at the feature from inside the room means looking toward -Y; viewer-left is the X-max side.

| Above-counter study control | Native-derived dimension | Qualification |
| --- | ---: | --- |
| Clear span between adjacent wall planes | 1,038.2 mm | Not the 1,165.2 mm shelf envelope or the 1,139.8 mm feature-host envelope. |
| Viewer-left flank, soap-dish side | 352.7 mm | World X -7.998199940 to -7.645504475 m. |
| Retained mirror | 457.2 mm wide | Preserve its actual off-center position. |
| Viewer-right flank | 228.3 mm | World X -8.683730125 to -8.455400467 m. |
| Shelf-top to retained mirror top | 2,286.0 mm | Study height only; mirror top is not independent proof of a ceiling or accepted tile termination. |
| Wall plane versus mirror room-side face | About 0.002 mm | Effectively flush in the native model. This is floating-point agreement, not a usable physical installation allowance. |
| Soap-dish flat mount envelope | About 31 x 32 mm | Original mesh bounding rectangle; not a manufacturer's installation dimension or actual Reed bearing proof. |

The shelf extends beyond the adjacent-wall clear span in its source envelope. That envelope must not be used as wall width or a fabrication template. No counter resize or geometry correction is authorized by this supplement.

### Two-course study and unique source use
Two equal courses separated by an initial 2 mm field joint produce raw panel heights of approximately 1,142 mm. The shared joint center is Z 0.406399995 m. Top/bottom movement allowances must be deducted from the actual height before fabrication; the arithmetic does not set those allowances to zero.

- **Bone Reed A:** each 598 x 1198 mm tile can provisionally contain one 352.7 mm and one 228.3 mm strip, both about 1142 mm tall. Combined raw width is 581.025 mm, leaving 16.975 mm for all blade kerfs and outer trimming, before actual perimeter deductions. Two different authentic stock faces would serve the two courses. Keep reeding vertical; do not rotate a face, mirror a distinctive mark or invent profile pitch.
- **Topo B:** one published 1200 x 1200 mm stock tile can provisionally contain all four raw strips at 1142 mm height: two at 352.7 mm and two at 228.3 mm. Combined raw width is 1162.050 mm, leaving 37.950 mm for all kerfs/outer trimming. Assign unique non-overlapping source regions to each panel. This is a mathematical nesting possibility, not a one-tile order quantity or proof that the current product photograph is a calibrated full face.
- Delivered caliber, usable edges, blade kerf, cutting sequence, breakage/spares, physical samples and the actual tile/mirror/stone interfaces still govern. If the supplied stock/face cannot support the study, revise the stock plan without changing the retained mirror or fixture positions.

The native mirror and the soap-dish mount sit at the existing wall plane. Reed's nominal body is 0.4 mm thicker than the scheduled 8.6 mm Indigo Edge; Topo is nominally 0.1 mm thinner. Neither comparison accounts for mortar, substrate, peak/trough relief, tolerances or mirror recess. The actual interface remains HOLD.

## Bath4 — a centered joint conflicts with retained trim
The existing source planes give an approximately 984.3 mm lower fitting span and 958.8 mm upper span between the existing wet-enclosure mouth and stepped back corner. The back-wall run between the two opposing wet walls is about 1098.6 mm. The actual source step is about 25.4 mm deep at Z 0.101599999 m. These are intersections/relationships of source geometry, not dimensions copied from the old planning room box.

The wall-centered two-column vertical joint would cross the retained head-arm flange, two opposite-wall circular escutcheons and the water-outlet backing envelope. The fixture coordinates must stay fixed. A 598 mm middle tile centered on the retained head-arm axis avoids all four checked tile-contact bounding rectangles:

| Bath4 B setting-out control | Native-derived working result |
| --- | --- |
| Middle tile center X | -13.406000137 m |
| 598 mm middle tile body edges X | -13.705000137 / -13.107000137 m |
| Initial 2 mm joint centers X | -13.706000137 / -13.106000137 m |
| Lower end cuts before perimeter allowances | 180.6 / 201.7 mm |
| Upper end cuts before perimeter allowances | 155.2 / 201.7 mm |
| Checked retained trim envelopes intersected by those joints | 0 of 4 |

This is a conditional grid to test on both opposite wet faces, not a new centerline for any fixture. Contact-envelope checks are conservative bounding tests, not exact manufacturer flange silhouettes or waterproofing details.

### Shared horizontal datum to test
Using the existing step elevation as a coordination datum avoids the small top strip that would result from stacking full tiles upward from the floor:

- A, horizontal 1198 x 598 mm body: joint-center elevations Z -1.0984, -0.4984, +0.1016, +0.7016 m.
- B, vertical 598 x 1198 mm body: joint-center elevations Z -1.0984 and +0.1016 m.
- Relative to the retained native floor and approximate existing shader tile top, raw A course heights are about 424.6 / 598 / 598 / 598 / 242.6 mm; B is about 424.6 / 1198 / 842.6 mm, before perimeter/ledge allowances. Both sequences avoid the four checked retained contact envelopes.

The step datum is not a released ledge detail. The actual current shader branch must be checked on the horizontal ledge/returns; a Charcoal material-slot name does not mean that a +Z face is tiled. No new tiled ledge, niche, waterproof return or movement-joint width is silently introduced. The upper finish stop remains the existing appearance boundary, not a measured physical construction edge.

## Disposition
SETOUT_STUDY_R04A.pdf visualizes the conditional native elevation and stock arithmetic. It strengthens the response to the critic's requests for real asymmetry, joint positions and retained-fixture conflicts. It does not close product-face/profile authenticity, the actual finish extent and assembly, native whole-room comparison, independent technical QA, critic re-review, Deep Research disposition or prime signoff.
