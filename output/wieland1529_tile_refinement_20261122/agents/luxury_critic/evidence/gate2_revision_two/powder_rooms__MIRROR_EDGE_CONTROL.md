# Fixed mirror and tile edge — design control for review

**22 November 2026 / r02a / technical coordination draft.** Both native room-side wall planes are now verified and effectively coplanar with the retained mirrors. Hidden substrate, installed tile thickness, adhesive, mirror construction and field conditions remain unverified. Technical acceptance stays open. The leading A interface diagram still shows the geometric control; the baseline gauge conflicts below qualify its published-body comparison.

[D1 interface diagram](MIRROR_EDGE_CONTROL.svg) / [checked preview](MIRROR_EDGE_CONTROL_review.png). The diagram was visually inspected; it communicates the geometric requirement and does not close the assembly hold.

## Retained plane and proposed interface

Call the retained mirror's visible face **F**. The intended detail keeps the adjacent tile's flat land/finished field at F, with a small matched flexible joint at its cut edge. The mirror remains 18 in wide and stays in its native position. No added metal frame is proposed.

**D1 proposed controls:** mirror edge fixed; tile cut set back **3 mm horizontally** from that edge for the study; tile face coplanar with F; tile thickness behind F; selected adhesive and substrate farther behind. The 3 mm soft-joint proposal needs confirmation against the actual mirror, sealant and tile systems. It is separate from the field grout specification.

For a tile thickness **t** and the selected installed adhesive bed **a**, the necessary substrate-face location is **t + a behind F**. For the same retained finish plane, the change from the scheduled assembly is:

**additional recess = (new tile thickness − scheduled tile thickness) + (new adhesive bed − scheduled adhesive bed).**

This is a geometric relationship, not authorization to alter a wall assembly. The existing native wall face is a finish reference; it does not prove what layers lie behind it. A material shader swap by itself cannot validate substrate capacity.

## Evidence and thickness comparison

| Room / option | Scheduled tile reference | Candidate thickness | Nominal tile-only change | Current implication |
| --- | --- | ---: | ---: | --- |
| North / A Espresso | Haze published body 8 mm; conflicting live-schedule field 8.5 mm | 8 mm | 0 mm versus publication; −0.5 mm versus schedule field | Actual baseline gauge, adhesive and mirror assembly remain unverified. |
| North / B Terra Soft Textured | Haze published 8 mm / schedule field 8.5 mm | 9 mm color-body porcelain | **+1 mm** versus publication; **+0.5 mm** versus schedule field | Confirm selected 9 mm porcelain, not separate 6 mm Ductile. Both comparisons exclude adhesive/tolerances. |
| South / A Caliza | Earth Lines published 8.6 mm / conflicting 2 × 10 schedule field 7 mm | 11.5 mm ±5% technical sheet | **+2.9 mm** versus publication; **+4.5 mm** versus schedule field | Critical hold: confirm size-specific baseline gauge and a documented assembly preserving F. |
| South / B Bone Reed | Earth Lines published 8.6 mm / schedule field 7 mm | 9 mm catalog actual thickness | +0.4 mm versus publication; +2 mm versus schedule field | Verify baseline, actual profile/land and substrate/adhesive; a smaller published-body delta does not prove fit. |

These are conditional tile-only comparisons with the **products named in the schedule**, not installed-assembly measurements. The gauge conflicts are independently recorded in [material QA B12/B14](../material_qa/MATERIAL_CANDIDATE_QA.md) and reconciled in the [r02a addendum](NATIVE_EVIDENCE_ADDENDUM_R02A.md). Do not select the favorable number or treat either as installed thickness.

Sources: [Haze official collection](https://www.elmsurfaces.com/product-collection/haze), [Earth Lines exact product](https://www.elmsurfaces.com/product/earth-lines-vera-forma), and current candidates [P1/P3/P4/P5](SOURCES.md#candidate-products). Product pages and catalogs were checked on 22 November 2026. Retired Carved's earlier comparison remains in the r01b archive.

## Native measurements already available

- North wall ray at the soap dish: Y = 10.759883881 m; normal points toward negative Y.
- North mirror visible-face bound: Y = 10.759880066 m. The nominal difference is approximately **0.004 mm**, effectively coincident within model precision. This is compelling evidence that the current model represents a flush interface, not a projecting tile layer.
- North shelf rear bound is also Y = 10.759880066 m. Retain that relationship.
- South mirror room-side bound and shelf rear bound are Y = 18.741830826 m. The integrator independently derives the actual room-side wall at **Y = 18.741834641 m, normal +Y**; the difference is **0.0038 mm**. This closes the earlier missing-wall-plane measurement and confirms native coincidence.
- Modeled mirror thickness is approximately 6 mm in both receipt envelopes; actual mirror construction/mounting is unverified.

Evidence: original r01 spatial receipts, [ELEVATION_BASIS.json](ELEVATION_BASIS.json), and the integrator's [fresh polygon-plane derivation](../visualization/POWDER_FINISH_PLANES.md). Exact local polygon/plane readback is preserved in [POWDER_FACE_EVIDENCE_R02A.json](POWDER_FACE_EVIDENCE_R02A.json); the earlier North wall ray remains in [MIRROR_INTERFACE_EVIDENCE.json](MIRROR_INTERFACE_EVIDENCE.json).

## Conditions required to close D1

1. Both room-side finish planes and source polygon topology are supplied. Integrator still confirms **visible** inside-corner and ceiling/occlusion limits, mirror/attachment context and exact authorized candidate mask without moving retained or adjacent geometry.
2. Project technical reviewer confirms the intended substrate assembly, tile and adhesive thickness/tolerances, mirror mounting, cut edge and compatible flexible-joint product. The available depth must accommodate t + a while keeping F.
3. A sample of the chosen tile and its cut edge meets the actual mirror and stone. There is no visible raw body, unplanned ledge or added frame.
4. Native close-up shows the actual approved interface at matched lighting and source-supported material scale. A clean-looking shader edge alone does not close the assembly check.

**If depth is unavailable:** keep the interface on HOLD and return to the product selection decision. Do not move the mirror/shelf/faucet or enlarge a wall to conceal the conflict. Choosing a verified thinner alternative requires a recorded design revision.

## Relief variants

For reserve Bone Reed, the finished field plane and the profile's highest points must be identified from a dimensioned source section or sample. Do not extrapolate relief amplitude from catalog overall thickness or a single photograph. Pattern valleys must remain above the grout floor, with measured remaining clearance recorded. The coordination elevation intentionally omits invented groove pitch. New North Terra has fine Soft Textured character, not Carved's pronounced raised strips; no former relief is carried into it.

## Review disposition

Prime workflow audit's mirror build-up concern is addressed with a defined interface and a quantified South-A thickness delta. **The concern is not closed:** substrate/adhesive, compatible joint and actual edge validation remain pending. This is the exact set of inputs the material reviewer and integrator should supply before candidate approval.

