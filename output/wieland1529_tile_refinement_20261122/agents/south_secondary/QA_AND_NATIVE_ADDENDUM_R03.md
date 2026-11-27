# South secondary r03 — QA, native-interface and house-coordination addendum

22 November 2026 · **SUPPLEMENT TO THE SUBMITTED r03 FILES — NOT AN ACCEPTANCE OR AUTHORING INSTRUCTION**

The four option zone matrices and product assignments in SCHEMES.md r03 are unchanged. This addendum incorporates newly available independent QA and native evidence, and sharpens the conditional house-level recommendation. It supplements the r03 review receipt rather than silently replacing its hashed documents.

## 1. Independent QA actually received

Read the complete [MATERIAL_CANDIDATE_QA.md](../material_qa/MATERIAL_CANDIDATE_QA.md), modified 2026-11-22 23:02:27Z. Its substitution ledger explicitly reviews **South secondary r02**, not r03. Accordingly:

| QA finding | Disposition in this role |
| --- | --- |
| C04 / S2-A: Dust Blue order identity REVISE/HOLD; Sand wall and level-floor study conditional; 1/8-inch rectified basis supported | Retained in r03. The exact Dust Blue crosswalk, supplied sizes/lot, physical grout sample and assembly remain unresolved. |
| C01 / S2-B: Soreno wall-use review distinct from floor conflict; genuine variation and exact wet assembly still required | Soreno is now retired from r03 for design/pattern reasons. That removes the r02 product from our active B; it does not resolve its technical data. The QA row must be renewed for Jasper 1104434. |
| C02 / S3-A: Cordova walls conditional; floor data held; 3/8-in nominal gauge corroborated, actual supplied caliber/relief unknown | Retained. This role has additionally visually inspected the exact flyer's tile/paver code and lower table; that corroborates documentary statements, not an assembly approval. |
| S3-B: Sand use conditional, real setout/interfaces and value contrast required | Sand remains wet/F. The Jasper V addition requires independent r03 disposition; the all-Sand r02 review cannot approve it automatically. |
| C09: 5002 Pewter and 5093 Warm Gray are exact MAPEI names and fit the published joint range | These remain sample choices. Color match, scratch/stain trials and assembly compatibility are not proved. |
| C04 care: manufacturer page discourages acids/abrasives but includes a vinegar example | Do not adopt that conflicting example as whole-room cleaning advice. r03's compatible mild/neutral cleaner, rinse and adjacent-stone-specific care remains the conservative proposed approach, subject to exact product/system guidance. |

**Source identifier correction request:** the QA S3-A row prints `DT0624124`. The preserved live fixture readback and SOURCES.md identify row 72 / `8566765403635588` as **DT062412**, with the exact [Delta product reference](https://www.deltafaucet.com/parts/product/DT062412.html). The extra terminal 4 in the QA ledger is an unresolved transcription discrepancy to reconcile; do not create or substitute another drain. The tub/drain configuration hold is unchanged.

No whole-scheme Gate 3 PASS has been received. The worker's detached status does not erase the completed r02 QA evidence or imply that r03 review has occurred.

## 2. New source-face evidence

Read the integrator's [ROOM_FACE_ROUTING.md](../visualization/ROOM_FACE_ROUTING.md) and extracted only our two target rooms from the existing read-only JSON. [evidence/south-face-subset-r03.json](evidence/south-face-subset-r03.json) records the original input paths/hashes, source model hash, two exact backing targets, ten named static objects and bounded arithmetic. [inspect_south_interfaces.py](inspect_south_interfaces.py) reproduces that extraction without opening Blender.

The source model hash remains the referenced South r01 `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`. Both source target records explicitly have `acceptedFinishExtent: false`.

| Room | Confirmed source plane | Consequence for the design |
| --- | --- | --- |
| South Bath 2 V | IFC IfcWallStandardCase 12590818; X -7.442304611 m, normal +X; slot 0, polygons 4/5; Y 12.299758911–14.461934090 m | This plane aligns with the wet end-wall direction and continues behind the dry fixtures. W-E/V must be coordinated as one actual architectural plane where continuous. A uses Sand on both; B uses Jasper on both, so neither introduces a new color seam there. Do not double-count overlapping W-E/V coverage or replace the entire host without checking the restored party-wall layer. |
| South Bath 3 V | IFC IfcWall 10870528; X -1.225654602 m, normal -X; contributing slots 2/3 and multiple polygons | Original source bounds extend Y 14.490509033–24.771158218 m, over 10 m beyond this room. Whole-host replacement would exceed the proposed bathroom. Exact room-side corner/window/recess stops and conditional shader behavior must be isolated before authoring. |

These are source host polygons and coordinates, not accepted finish quantities, construction survey or a cut elevation. The planning search envelopes must not become the finish boundaries.

### Fixed-object interface flags from the recorded bounds

The extraction computes signed axis-aligned bounding-box distances to each infinite source backing plane. Positive means the bounding box begins on the room side; negative means its envelope crosses the plane. It does **not** perform a mesh collision, contact section, wall-opening subtraction or field measurement.

| Relationship | Derived source value | Required consequence |
| --- | ---: | --- |
| S2 toilet bounding box to V plane | +9.53865 mm | If an 8 mm tile body were added entirely in front of this plane, the arithmetic remainder is only 1.53865 mm before adhesive/tolerance. This is a review flag, not proof of an actual collision. Require evaluated wall/toilet sections and the real substrate/finish detail; do not move the toilet. |
| S2 vanity bounding box to V plane | -15.85579 mm | The envelope crosses the plane; no free build-up clearance is established. Inspect the actual stone-wall junction. Do not reinterpret this number as an approved recess or report an installed clash from a bounding box alone. |
| S3 vanity bounding box to V plane | -26.83258 mm | Same limitation: source-envelope overlap cannot certify an 8 or 9.525 mm tile plus adhesive. Require actual surface and edge sections while retaining the vanity. |

Mirror, faucet, towel-bar and light contact sections are still missing. The finish-face design may require a documented substrate replacement/recess detail; no such construction detail is assumed by the material study. If a viable fixed-geometry assembly cannot be established, return the full V composition for revision. Omitting its thickness or silently reducing it to a backsplash is not a resolution.

### Additional native-versus-schedule tub identity flag

The fresh source names both retained tub objects as Kohler Underscore K-1957 family instances. The Bath 2 source bounding box is approximately **60.09 × 32.01 inches** in plan; its schedule row instead names Duravit 700332000000090 at **59 × 29.5 inches**. A source object name or box is not a verified installed manufacturer/model. Preserve the native study tub, disclose this additional identity/dimension discrepancy and confirm the intended fixture before any construction junction or quantity. Bath 3 remains the original alcove tub with the previously documented scheduled-drain conflict; no pan or tub substitution follows from these findings.

## 3. Coordination with North Bath 2

Read **North secondary SCHEMES.md r03**, modified 23:04:13Z, and inspected its actual baseline wet image `review/renders/North/North-Bath-2-shower.jpg` and revised vanity frame `review/renders-r02/North/North-Bath-2-vanity.jpg` under the preserved native delivery root.

The current North proposal is more specific than “two full travertine envelopes”:

- **N2-A r03:** Cordova on the actual wet/niche faces; quiet Cozy Chalk on the bounded dry plane; existing Cortar Clay floor retained.
- **S3-A r03:** Cordova on wet faces **and** the complete vanity plane; Sand floor proposed.
- **S3-B r03:** Sand wet walls/floor plus Jasper vanity wall, with existing pale stone and chrome retained.

**Design judgment after that comparison:** give N2-A the first house-level Cordova test, because its existing long physical recess provides a strong horizontal organizing element and the r03 Chalk dry plane contains the stone figure to the wet zone. If N2-A survives independent QA and actual-image critique, prefer **S3-B** for the complementary South test: it supplies vanity depth with a quiet mineral field and avoids repeating Cordova in another whole-room palette. If North selects Dove instead, S3-A remains the South travertine alternative. This conditional house recommendation sharpens the earlier South-only A/A first-comparison preference; it does not select or edit North's design.

The risks remain explicit: Cordova bands could compete with North's long recess, Chalk could be too pale behind its vanity, and Jasper could reinforce an unwanted green cast in South's stone. Only unchanged-light full wet/vanity comparisons can resolve those tradeoffs. No house-level PASS or owner selection is claimed.

## 4. Bounded source follow-up

A targeted check of the current factory brochure and exact product pages did not establish an actual supplied work size or a complete downloadable face set for Dust Blue, Sand or Jasper. Published tolerance tables are not actual body dimensions. This is a limitation of the reviewed sources, not proof that the manufacturer has no such assets.

The exact factory pages do establish potential **3 × 12 Matte, 8 mm bullnose** products:

| Source-listed item | Exact source | Status in these schemes |
| --- | --- | --- |
| Jasper 1102707 | https://www.milestonetiles.com/products/urban-living-3x12-matte-porcelain-bullnose-tile-in-jasper | Sourced edge option only; not selected or placed. |
| Sand 1102706 | https://www.milestonetiles.com/products/urban-living-3x12-matte-porcelain-bullnose-tile-in-sand | Sourced edge option only; not selected or placed. |

Their presence does not establish stock, lot color match, edge radius, complete trim system, wall assembly or an acceptable visual termination. A narrow bullnose border could weaken the broad-plane intent; compare it with a genuinely buildable protected miter only after actual exposed edges are established. No new border is added by this source note.

## 5. Status

The r03 schemes, all 16 initial critic responses and first r03 file receipt are complete as review documents. At the addendum's first issue, independent r03 critique had not yet been received. The subsequent review is recorded below. All work in this addendum is read-only analysis plus files in the assigned role folder. No final release or worker finish is authorized.

## 6. Subsequent actual r03 critique received

Read the independent REVISION_REVIEW_R02.md issued 23:15:23Z, which explicitly captures and reviews our r03. S2-A 7.475, S2-B 7.525, S3-A 7.300 and S3-B 7.625 remain REVISE. The critic independently inspected Jasper and the genuine square Sand source image, and confirmed that the B revisions improve their design propositions. The remaining 12 evidence requests and their unclosed status are recorded in [CRITIC_REVISION_DISPOSITION_R03.md](CRITIC_REVISION_DISPOSITION_R03.md). Do not treat this received review as a PASS. Independent r03 Jasper technical QA, measured finish extents/contact sections, authorized native candidates, external Deep Research disposition and prime final signoff remain open.

