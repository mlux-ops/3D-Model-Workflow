# Native finish interfaces — r01 read-only findings

2026-11-22 · worker-11 · Preparatory evidence only. No material, geometry, camera or source-file change. No Gate2/Gate3/Deep Research or owner approval is implied.

## Receipt and integrity

Sequential Blender 5.3.0 probes completed in 20.052 seconds (North) and 22.513 seconds (South). They inspected nine non-primary rooms, 39 nearby source-plane candidates, 65 non-primary fixture assemblies and 162 architecture objects. Existing full-model checks still cover all 85 assemblies / 407 fixture objects / 9,217 objects. Every object state and geometry/material fingerprint remained unchanged, and released plus staged source bytes matched their baseline SHA-256. No save, render or new camera occurred.

| Unit | Interface receipt SHA-256 | Bytes |
| --- | --- | ---: |
| North | `7430a8608ebf2d5e27ef420680da2b1e20973363f8cada0095483801802d2304` | 4,620,416 |
| South | `ac1dd8fe54cdf45b8db21462c786129b3793be587fba944307563a992326f3d5` | 4,293,761 |

Receipts: [North](evidence/interfaces_r01/North-interface-probe.json), [South](evidence/interfaces_r01/South-interface-probe.json). The exact executed probe and sequential launcher are in scripts/inspect_finish_interfaces.py and scripts/run_finish_interfaces.py; the receipt stores the probe hash. Offline reduction: scripts/summarize_finish_interfaces.py, scripts/query_interface_evidence.py and scripts/write_interface_findings.py. Do not rerun the launcher against existing output paths; it intentionally refuses overwrites.

## Powder inside corners correct the raw flank inference

The following widths are between real intersecting inside-wall planes and the current mirror edges. They supersede widths measured from the entire source wall polygon. X-min/X-max identify model coordinate sides; screen-left/right depends on the viewing direction. They remain geometric extents, not a cut schedule or an allowance for joints, movement, edge finishing, trim and physical assembly. In the companion JSON, leftFlankMm/rightFlankMm mean X-min/X-max respectively.

| Room | Inside-corner X interval, m | Mirror X interval, m | X-min flank | X-max flank |
| --- | --- | --- | ---: | ---: |
| North Powder Room | -9.956904411 to -8.817079544 | -9.626799583 to -9.169599533 | 330.105 mm / 12.996 in | 352.520 mm / 13.879 in |
| North Powder 2 | -8.683730125 to -7.645504475 | -8.455400467 to -7.998199940 | 228.330 mm / 8.989 in | 352.695 mm / 13.886 in |
| South Powder Room | -7.393092155 to -6.121504784 | -6.984600067 to -6.527400017 | 408.492 mm / 16.082 in | 405.895 mm / 15.980 in |

North main powder: the earlier 17.746-inch left value included the portion behind the left return, IFC15803155. Its actual inside corner is at X -9.956904411 m. Both corrected flanks are narrower than nominal 16-inch Espresso stock; this removes the raw-width objection, but it does not establish the supplied work size, face allocation, joint arrangement or approval. Right return: IFC10534455. North lower powder returns: IFC11221731 / IFC12635534. South powder returns: IFC12613765 / IFC12384940.

The lower-powder mirror top and observed ceiling underside are both Z 1.549399972 m. The feature host extends to Z 2.032000065 m; that extra height must not become visible tile area. North main mirror top is Z 4.851399899 m, coincident with the floor underside above; room-grid ceiling hits range slightly below it. At the 0.1 mm offset section, the GWB intersections shown are outside the actual flank, while the upper floor underside spans the room. South powder's real ceiling section crosses the feature face near Z 14.554 m, far below the raw wall top 14.833600044 m. Tiny modeled ceiling gaps/slopes and the actual exposed edge still need controlled visual review; a whole-wall height is not a visible-height verdict.

Original hidden counter/basin objects appear in the historical static lock register and are explicitly marked ineligible in these receipts. Do not use those hidden shapes as the current expressive shelf/counter. Current assembly objects and the full baseline remain the authority; counter/soap-dish cuts and physical backing details are still open.

## North Bath 2 current Ecostat condition

The current plate is on the low wall IFC15501471 at X -13.716104507 m, not the historical host IFC12459687. Its center's negative-X ray hits low-wall polygon 5. The cap is Z 6.502399921 m; the plate top is Z 6.577199459 m, **74.800 mm above the cap**. The rear-most vertex set reaches **72.719 mm above the cap**. Its minimum signed offset to that wall plane is -0.291 mm. The grip center is above the cap and its negative-X ray reaches the farther external wall IFC10534415. These are confirmed model-interface observations, not evidence of concealed backing or an instruction to move any fixture.

The opening/face coordinates already recorded in ROOM_FACE_ROUTING.md remain valid. Upper plate support, any return/cap finish and the unresolved tub identity require producer/prime decisions. Keep all parts fixed; do not fix this through a new shader, enlarged wall or unapproved fixture relocation. The independent new footprint confirms the author's approximately 74.8 mm concern.

## South Bath 4 actual fitting planes and drain

| Existing part | Current support-plane evidence | Rear-most modeled offset to current face |
| --- | --- | ---: |
| 7.5-inch valve plate | West wall IFC16428619, X -2.844904661 m, +X normal; center ray hits polygon 30 | -0.488 mm |
| Levoir wall feet 1 and 2 | East/shared wall IFC16428814, X -1.320904613 m, -X normal; center rays hit polygon 1 | -0.296 mm |
| RP71648BNX round flange | Same east/shared wall, polygon 1 | -0.296 mm |
| 6924110-BNX bar feet | Same east/shared wall, polygons 0/1 | +0.303 mm |
| 6947110-BNX bar feet and 6950110-BNX tissue foot | Same east/shared wall | Approximately 0 mm |

The valve, rail and arm legacy labels all cite IFC16428805, but their evaluated geometry shows two opposing side walls. The front wall is Y 22.656608582 m. Proposed joint avoidance and flat support zones must use the current footprints in the receipt, not those labels. Rear-most vertex sets are not mounting-hole dimensions or verified bearing surfaces. Negative fractions of a millimetre are existing model intersections; none provides room for a new 9 mm overlay. The current stone/wood back is X -1.320877075 m, approximately 0.028 mm into the existing face.

The drain center casts down to source floor polygon 212 at Z 8.534399986 m. The modeled frame top is 3.400 mm above that plane and the inner plate top is 4.200 mm above it. Room-grid floor hits range only by about 0.01 mm; the nearby upward source polygons are flat or have normals within roughly 0.000012 of vertical. **No sloped pan, tile cuts/falls, waterproofing or drain-flange assembly is established by this model evidence.** It cannot release either proposed Anti-Slip pan. The parent material's Capri name is a shared shader container; actual room branches are recorded in NATIVE_SURFACE_LAYERS.md and must be evaluated separately.

## Sampled floor and overhead closure

Each room uses 25 XY sample points at the planning grid, with separate up/down architecture-only rays. This table reports hit elevations, not field measurements or approved tile heights. Furniture, freestanding fixtures and mirror visibility are not part of these rays. A corner or edge may differ from the sample grid.

| Room | Overhead Z range, m | Floor/shower-host Z range, m | Hits, overhead/floor |
| --- | --- | --- | ---: |
| North Bath 2 | 8.102600 to 8.102600 | 5.283200 to 5.283200 | 25/25 |
| North Bath 3 | 8.102600 to 8.118475 | 5.283200 to 5.308600 | 25/25 |
| North Bath 4 | 1.616075 to 1.616075 | -1.524000 to -1.524000 | 25/25 |
| North Powder Room | 4.846300 to 4.851400 | 2.032000 to 2.032000 | 25/25 |
| North Powder 2 | 1.549400 to 1.549400 | -1.524000 to -1.524000 | 25/25 |
| South Bath 2 | 11.325224 to 11.325224 | 8.534400 to 8.534405 | 25/25 |
| South Bath 3 | 11.325224 to 11.325224 | 8.534413 to 8.534443 | 25/25 |
| South Bath 4 | 11.325224 to 11.325224 | 8.534400 to 8.534409 | 25/25 |
| South Powder Room | 14.552938 to 14.554173 | 11.785600 to 11.785600 | 25/25 |

North Bath 3 includes ten hits on the modeled shower host at Z 5.3086 m and fifteen on the surrounding floor at 5.2832 m. That 25.4 mm level difference is not proof of an accepted pan product or slope. North Bath 4 sees the floor underside above, not a separately sampled ceiling. South Bath 4's east wall top is below the sampled ceiling; retained infill/upper conditions must be checked in a controlled view instead of extending its whole-host material blindly.

## Limits and next bounded review

Automatically collected source_tile_plane entries are nearby geometry candidates from a search envelope. Some include an adjacent room's shower liner, a window return or a large shared wall. For example, North Bath 2 candidates 8/9 belong to the nearby North Bath 3 shower. Their attached room label records the search context, not an accepted material scope. Never convert this set directly into a material allowlist. Exact intersection points can also extend beyond the envelope because a large polygon intersects it; clip and inspect before treating any segment as a finish limit.

The finite read-only probe is complete. Remaining evidence consists of actual visible finish extents/edge details, current expressive counter and soap-dish bearing, genuine face packs/work sizes, unchanged physical fixture support, and construction information not present in the native model. Further uncontrolled probing cannot supply missing manufacturer or assembly facts. Review current revisions in REVISION_RECONCILIATION_R02.md; original critic totals and material dispositions stay attached to their reviewed revisions.

Appearance remains HELD. A bounded derivative study requires prime's exact scope after critic and material QA disposition and Deep Research handling. Any later candidate must be independently reopened, rechecked against all geometry/fixture/material/packed-resource locks, and rendered with manifest-controlled before/after cameras plus full-room views. No final signoff or release has been requested from the owner.
