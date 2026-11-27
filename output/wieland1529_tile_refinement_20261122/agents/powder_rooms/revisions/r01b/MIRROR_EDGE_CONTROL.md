# Fixed mirror and tile edge — design control for review

**22 November 2026 / r01a / technical coordination draft.** This sheet makes the required geometry explicit. It does not establish the hidden substrate, installed tile thickness, adhesive bed, mirror mounting or field conditions. Technical acceptance remains open until those inputs are verified.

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
| North / A Espresso | ELM Haze collection, 8 mm published thickness | 8 mm | 0 mm | Like nominal thickness reduces one uncertainty; substrate/adhesive and mirror edge still need verification. |
| North / B Carved Burgundy | Haze, 8 mm | 8 mm catalog thickness | 0 mm catalog comparison | Profile maximum, cut section and whether thickness includes all relief are not proven. Do not infer a flush exposed relief edge from nominal thickness alone. |
| South / A Caliza | Exact ELM Vera Forma Earth Lines page, 8.6 mm | 11.5 mm ±5% technical sheet | **+2.9 mm nominal**, excluding adhesive and tolerances | Requires a documented assembly that preserves F; otherwise this candidate does not pass the fixed-mirror condition. |
| South / B Bone Reed | Earth Lines, 8.6 mm | 9 mm catalog actual thickness | +0.4 mm nominal | Smaller nominal change still does not establish fit; verify relief peak/valley and substrate/adhesive. |

These are comparisons with the **scheduled products**, not claims that tile is already installed or that its adhesive bed is known.

Sources: [Haze official collection](https://www.elmsurfaces.com/product-collection/haze), [Earth Lines exact product](https://www.elmsurfaces.com/product/earth-lines-vera-forma), and candidate [P1–P4](SOURCES.md#candidate-products). Product pages and catalogs were checked on 22 November 2026.

## Native measurements already available

- North wall ray at the soap dish: Y = 10.759883881 m; normal points toward negative Y.
- North mirror visible-face bound: Y = 10.759880066 m. The nominal difference is approximately **0.004 mm**, effectively coincident within model precision. This is compelling evidence that the current model represents a flush interface, not a projecting tile layer.
- North shelf rear bound is also Y = 10.759880066 m. Retain that relationship.
- South mirror room-side bound and shelf rear bound are both Y = 18.741830826 m. The room-side wall plane still requires an independent integrator ray/face extraction; shelf/mirror coincidence alone is not proof of that wall face.
- Modeled mirror thickness is approximately 6 mm in both receipt envelopes; actual mirror construction/mounting is unverified.

Evidence: original r01 spatial receipts and [ELEVATION_BASIS.json](ELEVATION_BASIS.json). The North wall-ray values are preserved in [MIRROR_INTERFACE_EVIDENCE.json](MIRROR_INTERFACE_EVIDENCE.json).

## Conditions required to close D1

1. Integrator supplies the actual room-side finish plane, wall limits, mirror bounds and the current material mask. Confirm no adjacent face or retained fixture moves.
2. Project technical reviewer confirms the intended substrate assembly, tile and adhesive thickness/tolerances, mirror mounting, cut edge and compatible flexible-joint product. The available depth must accommodate t + a while keeping F.
3. A sample of the chosen tile and its cut edge meets the actual mirror and stone. There is no visible raw body, unplanned ledge or added frame.
4. Native close-up shows the actual approved interface at matched lighting and source-supported material scale. A clean-looking shader edge alone does not close the assembly check.

**If depth is unavailable:** keep the interface on HOLD and return to the product selection decision. Do not move the mirror/shelf/faucet or enlarge a wall to conceal the conflict. Choosing a verified thinner alternative requires a recorded design revision.

## Relief variants

For Carved and Bone Reed, the finished field plane and the profile's highest points must be identified from a dimensioned source section or sample. Do not extrapolate relief amplitude from catalog overall thickness or a single photograph. Pattern valleys must remain above the grout floor, with measured remaining clearance recorded. The diagrams supplied elsewhere do not establish these quantities.

## Review disposition

Prime workflow audit's mirror build-up concern is addressed with a defined interface and a quantified South-A thickness delta. **The concern is not closed:** substrate/adhesive, compatible joint and actual edge validation remain pending. This is the exact set of inputs the material reviewer and integrator should supply before candidate approval.

