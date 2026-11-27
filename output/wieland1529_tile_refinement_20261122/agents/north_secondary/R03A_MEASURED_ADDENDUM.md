# North secondary — measured face addendum R03A

**22 November 2026 • finite source-measurement and design update • not final approval**

This addendum uses the integrator's newly available read-only polygon probe. It supersedes R03 statements that Bath 2 niche height/depth, the two vanity backing planes and Bath 3 existing liner dimensions were wholly unmeasured. It does not establish field dimensions, approved finish quantities, substrate feasibility or construction readiness. R03 source documents, PDFs, scripts and checks are preserved in revisions/r03/.

## Evidence and method

Read ../visualization/ROOM_FACE_ROUTING.md, ../visualization/evidence/r01/finish-scope-targets.json and ../visualization/evidence/r01/North-room-face-probe.json. The integrator reports unchanged original/staged sources, geometry, UVs, curves, material graphs and object states; no scene save/render. This worker performed only offline JSON selection/calculation in derive_r03a_faces.py and prepare_r03a_revision.py.

Preserved subset: evidence/R03A_SOURCE_FACES.json, SHA-256 f7c124b8d3b9465b90eaece95f0b3ecdb9203c3fd089f222769cebbc10dbd742. Source model remains 76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d. Parent source JSON paths/hashes and exact vertices are retained in that subset. Every parent acceptedFinishExtent remains false.

## One substantive design amendment — N2-A

**Keep Cordova on the back/recess feature and the existing low wet return; use Chalk across the complete continuous controls/vanity plane.**

The actual controls wall and vanity backing are one plane on IFC wall 12459687, X=-12.293704987, normal -X, original polygons 0/1. Splitting Cordova wet tile from Chalk dry tile along that uninterrupted plane would require a new finish line whose architectural justification was not established. The revised A composition therefore moves the color change to the real back-wall/controls-wall corner.

| Existing surface | N2-A R03A proposal | Limit |
|---|---|---|
| Back wall 12459747, Copper front; actual niche back, sill/head and verified end returns | Cordova Avorio NCORAVO2448-3D, horizontal figure | Preserve recess and current topology; finish sections/end overlap unresolved |
| Low wet face 15501471 and its exposed cap | Same Cordova | No wall raising, glass replacement or concealment of the trim-over-cap condition |
| Continuous controls/vanity backing 12459687 | Cozy Chalk 05216 / 05216A Natural Rectified, horizontal; whole actual room-facing plane between legitimate room boundaries | Exact room/ceiling/baseboard/fixture clipping and full assembly remain open; no global host replacement |
| Room floor | Retained Cortar Clay Soft | Baseline module/face-quality limits remain disclosed |

Chalk's exact supplier page lists wet areas as well as walls; the new controls-wall use still requires exact supplied revision and coordinated wet-wall assembly. Cordova and Chalk remain distinct products: nominal 24 x 48 does not guarantee identical actual course pitch. Align the intended niche datums using real body/cut information when supplied; do not fake matching nominal grids.

N2-B remains one Dove field across the same verified wet surfaces and complete backing plane. N3-A Sage and N3-B Capri material choices are unchanged.

## Bath 2 — measurements now established

| Source feature | Measured native geometry | What remains unresolved |
|---|---|---|
| Niche front plane | Y22.421659470 m, normal -Y | Visible ends/overlap with adjoining hosts |
| Niche back | Y22.510559082 m; polygons 33/34; modeled depth 88.899612 mm | Full rear width is not the clear opening: rear extends 50.800324 mm beyond the controls-wall face |
| Sill/head | Z6.502399921 /6.959599972 m; clear source height 457.200051 mm | New finish section, protected edge and water-management detail |
| Sill surface | Original polygons 35–39 all lie in one horizontal Z plane | Source has no modeled sill fall in those queried faces; no wet-sill construction approval inferred |
| Sill above source floor | 1219.200134 mm | Field survey and tub selection still open |
| Low wall | Inside X=-13.716104507; Y21.577108383–22.421659470; topZ6.502399921; face polygons 4/5, cap 10/11 | Ecostat plate extends 74.799538 mm above this actual source cap; backing beyond the host face remains unverified |
| Shared controls/vanity plane | X=-12.293704987; source Y20.067396164–22.450233459; Z5.283199787–8.534399986 | Full polygons extend beyond the planning room/finished ceiling, so these are not accepted finish dimensions |

The complete niche rear span is 1619.250298 mm; the front Copper span is 1568.449974 mm. Neither is issued as a clear opening cut width. Preserve the existing source intersections and resolve the actual end reveals; replacing the Sandstone texture alone would miss the painted sill/head.

The native Waterworks-named 60 x 32-inch tub versus scheduled Duravit 59 x 29.5 remains unresolved. No revision of that geometry is authorized.

## Bath 3 — actual existing tile faces

All three Emerald faces belong to the existing shower host ending 2_3. They have source bottom Z5.335999966 m and top Z8.100599289 m: height 2764.599323 mm. This is the existing tile-face height, not the earlier whole-shower-object height.

| Face | Source polygons | Plane and inward normal | Source tile-field span |
|---|---|---|---|
| West / fittings | 404/405 | X=-13.754189491; +X | Y22.555004120–23.405904770; width 850.900650 mm |
| Back | 406/407 | Y22.555004120; +Y | X-13.754189491 to-12.255589485; width 1498.600006 mm |
| East | 708/709 | X=-12.255589485; -X | Same 850.900650 mm side span |

The existing liner bottom is 27.400017 mm above the sampled pan point below the valve. Preserve the separate base/pan and glazing; do not expand new tile onto them to erase that interface. These six source polygons are a much stronger setting-out basis than the 60 x 34-inch overall object box.

## N3-B — conditional Capri layout from those actual fields

Exact product input remains Capri Oyster 101487718, retailer-listed body 598.932 x1200.912 mm, 8 mm. Field joints are 3.175 mm. For this calculation only, all perimeter clearances are also3.175 mm; **that perimeter choice has not been approved as an assembly detail** and must be changed/recomputed if QA requires otherwise.

Choose five horizontal courses: a 420 mm bottom cut, three full short-body courses and a 528.753323 mm top cut. This avoids the former nominal 14/24-inch hypothesis and keeps the retained valve/arm clear of the nearest horizontal field joints at the calculated input values.

| Course, bottom to top | Body height, mm | Body lower edge Z, m | Body upper edge Z, m |
|---|---:|---:|---:|
| 1 | 420.000 | 5.339174966 | 5.759174966 |
| 2 | 598.932 | 5.762349966 | 6.361281966 |
| 3 | 598.932 | 6.364456966 | 6.963388966 |
| 4 | 598.932 | 6.966563966 | 7.565495966 |
| 5 | 528.753 | 7.568670966 | 8.097424289 |

Joint centerlines from the source liner bottom are 424.7625,1026.8695,1628.9765 and2231.0835 mm. Across the back, two 744.537503 mm cuts plus the center joint/perimeter allowances close the 1498.600006 mm source width. Each side takes one 844.550650 mm cut per course inside those provisional perimeter gaps.

The arithmetic closes at floating-point precision; every rectangular body fits the listed stock. This produces 20 field rectangles before holes, edge details, breakage or wastage; **20 is not an order quantity** and does not imply 20 manufacturer faces.

- Valve plate lower envelope clears the nearest lower joint edge by 42.493031 mm.
- Arm assembly upper envelope clears the nearest upper joint edge by 162.495611 mm.
- Back center seam is within 0.110626 mm of the existing drain's X center in the model. The drain is not moved and its pan layout is not solved by that alignment.
- Slidebar/handshower/hose bounding envelopes are shown as context; individual fixing holes and gaskets are still unmeasured. Their whole envelope is not a no-joint rectangle.

Source coordinates, body/joint inputs, all cuts and closure checks are in CAPRI_SET_OUT_R03A.json. The layout is a reviewable conditional design, not a fabrication release or permission to map a candidate.

## Bath 3 — dry plane and fixture clearance

The exact source wall 16437951 plane X=-13.766904831 spans the faucet's Y/Z location, so the earlier plane-continuation assumption is now closed **in the source model**. The backmost faucet box is 13.506889 mm in front of that plane. This still is not operating, installation or field clearance.

The existing wet liner lies 12.715341 mm ahead of the dry wall plane. Simply bringing a new dry finished face out to that liner would leave only 0.791548 mm to the faucet box, before handle sweep/tolerance, while the rail/twin backs already sit at the original dry plane. Do not align those faces by thickening the dry wall or moving fixtures without authorization.

A viable dry finish must have a verified substrate/finish section that preserves the locked fixture positions, or the dry-plane design must return for review. No recess, countertop cut, concealed overlap or zero-thickness construction is assumed. Mirror/casing/baseboard bounds remain to measure.

## Actual diagrams and independent review

MEASURED_LAYOUT_R03A.pdf contains two source-driven diagrams, one per room. Both final page images were actually inspected; exact output hashes and calculation inputs are in measured_layout_receipt_r03a.json. NORTH_BATHS_VISUAL_BRIEF_R03A.pdf separately presents unchanged baseline room views beside actual product references. Neither document is an implemented candidate render.

The newly read ../luxury_critic/REVISION_REVIEW_R03.md reviewed R03, with all four North proposals REVISE. Its current requirements are dispositioned in REVIEW_RESPONSE.md. R03A's measured closures and N2-A extent amendment have no independent score or technical approval yet.

## Remaining finite gate items

Measured source geometry closes the missing-plane, liner-size and niche-height/depth questions. It does not close: Cozy/current supplied codes and actual work sizes; Cordova real faces/profile/wet assembly; complete authentic face sets; exact finish clipping/visible niche ends; physical dry/wet edge/mount sections; Bath 2 tub and low-wall support; Bath 3 pan product/cuts/falls/assembly; actual matched native appearance; external Deep Research disposition; independent R03A critic/QA; prime signoff.

No source model/schedule changed. No independent score or final approval is self-issued.
