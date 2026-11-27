# Current tile register — 1529 N Wieland

**Interim independent material/schedule QA — 2026-11-22. Design development only.** This is a traceable baseline for review, not an approved substitution, procurement release or final appearance pass. Independent critic, versioned candidate native proof, prime acceptance and external Deep Research disposition remain pending.

## Evidence and limits

- Live [finish schedule](https://app.smartsheet.com/sheets/vH9M9w3G2GPC4m2pmHPprqr8R4235pmqHJWhjJ31): sheet **8569278453206916**, title **FINISH DATABASE - 1527 Wieland**, version **2127**, read 2026-11-22. This task's source index assigns that sheet to the 1529 scope. The exact `09 30 Tile - M` filter returned **42/42 rows, unsampled**. Row numbers below are snapshot positions; row IDs are the stable reference. No schedule edit made.
- Current North/Triplex baseline: [Wieland-North-Bathrooms-r01.blend](../../../wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-North-Bathrooms-r01.blend), SHA256 `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`.
- Current South/Penthouse baseline: [Wieland-South-Bathrooms-r01.blend](../../../wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-South-Bathrooms-r01.blend), SHA256 `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`.
- Native evidence: [North final verification](../../../wieland_bathroom_continuation_20261122/native/checks/North-final-verification-r01.json), [South final verification](../../../wieland_bathroom_continuation_20261122/native/checks/South-final-verification-r01.json), [source audit](../../../wieland_bathroom_continuation_20261122/native/SOURCE_AUDIT.md). These saved/reopened receipts establish **21 North + 17 South tile material records, 61 origins, packed source images** in the identified r01 baselines. This worker read the receipts; it did not open/edit Blender or issue a new native verification.
- Visual evidence: [gallery manifest](../../../wieland_bathroom_continuation_20261122/native/delivery/review/review-manifest.json). Independently inspected the **19 actual room-view images linked below, covering all 11 rooms**; detail-only views do not substitute for room coverage. Render color and apparent gloss are observations, not measured sample color or approved construction finishes.
- Fresh read-only native snapshots: [North summary](../visualization/evidence/r01/North-native-summary.json), [South summary](../visualization/evidence/r01/South-native-summary.json), [surface layers](../visualization/NATIVE_SURFACE_LAYERS.md) and [updated inventory](../visualization/NATIVE_INVENTORY.md). Both units report Blender 5.3.0 build `02f0899d78e3`, zero fixture-matrix residual, matching source hashes, unchanged original/staged bytes, no save and no render. The first summary's `INT16_2D` / `INT32_2D` gap is closed by the later surface supplements: independently counted 5,490 North records (3,187 / 2,303 by INT32_2D / INT16_2D) and 4,822 South (2,918 / 1,904), with both receipts marked `READ_ONLY_SUPPLEMENT_PASS`. This verifies that specific added coverage; candidate appearance remains untested.
- [Packed-source review](../visualization/MAP_SOURCE_REVIEW.md): this worker independently inspected all five actual contact sheets. Twenty unique bitmap entries comprise 18 tile-related entries and two retained wood maps. Carbone's 148×292 and 292×148 images show the same face rotated; other bindings likewise do not establish genuine multi-face sets. The source resolutions, aspect/profile limits and repeat risk are detailed in MATERIAL_CANDIDATE_QA; a packed image count is not a face-variation or visual-quality pass.
- [Powder finish planes](../visualization/POWDER_FINISH_PLANES.md): both main powder wall faces and retained mirrors differ by approximately 0.0038 mm, effectively coplanar at model precision. The native South wall-plane gap is now documented, but actual substrate/adhesive, mirror mounting and cut-edge assemblies remain unverified. Material-slot polygon bounds are not purchase quantities or a site survey.
- Shared floor shaders contain spatially masked tile layers. The fresh evidence now supplies their coordinate bounds and layer priority, summarized below. Material name and an object user alone do **not** establish the exact rendered face coverage. Per-face intersections, room-edge coverage and candidate physical modules still need integrator proof.
- Product facts and current source limits are maintained in [MATERIAL_CANDIDATE_QA.md](MATERIAL_CANDIDATE_QA.md). An Elm collection/series name is not a confirmed factory manufacturer or orderable item code. Existing schedule prices/lead times are historical quote data, not today's availability.

## Room-by-room current record

### N-P — North / Triplex — Primary

**Visible:** Grey veined field and floor, pale secondary shower wall, brown relief flanking the mirror; pale stone counter, oak and dark fittings.

**Native assignment evidence:** Carbone Ash 24×48 main wall, return, pan and bath/WC layers; Capri Oyster 24×48 secondary wall. The fresh native summary reports the separate Clay side-wall and anti-slip-pan materials as **slot-only**, not active face assignments. In the main-wall shader, the newer Carbone mask exactly covers and overrides the older Clay mask. Clay remains in shared-floor logic outside higher-priority selections, and `Cortar Clay on existing relief` remains the vanity-relief assignment.

**Live scheduled scope:** 349 `8102533659164548`: Cortar Clay 24×48 Soft + Clay Ribbed relief; 350 `784184264687492`: Clay 24×48 Soft floor + 12×24 Anti-Slip pan; 351 `3840902644760452`: NO PRIMARY NICHE / NO TILE PRODUCT.

**Discrepancy / review action:** Material-family and primary floor/pan substitutions are explicit model/schedule discrepancies. Unused slots and overridden layers must not be counted as visible Clay; other retained Clay logic is not automatically removed. Clay Ribbed wet use remains unconfirmed; dry vanity relief is a separate application. Large pan tile needs a room-specific cut/slope layout. No added niche procurement scope.

**Images inspected:** [North-Primary-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders-r02/North/North-Primary-shower.jpg); [North-Primary-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Primary-vanity.jpg).

### N-2 — North / Triplex — Bath 2

**Visible:** Glossy terracotta/orange vertical tile around a broad pale horizontal recess; white shower fittings/cabinet zone and tan floor visible by vanity.

**Native assignment evidence:** `Tones Copper` and `Tones Sandstone niche` are assigned to wall 12459747. Cortar Clay is the shared-floor layer selected over the Bath 2 coordinate region in the fresh native map; its saved module is 609.6 × 304.8 mm. Full rendered-face coverage and the actual tile-plus-joint work size are still to be verified.

**Live scheduled scope:** 353 `3035984078372740`: Copper 2×20 Glossy surround; 354 `7539583705743236`: Clay 12×24 Soft floor; 355 `8344502272130948`: Sandstone 2×20 Glossy niche.

**Discrepancy / review action:** Wall identity supported by native textures and schedule; rendered orange is not a calibrated sample. Recess is a major visible band, so any replacement extent must include its back/returns explicitly. Floor family is supported by the fresh coordinate mask and gallery; exact face intersections and physical tile-plus-joint work size remain unverified.

**Images inspected:** [North-Bath-2-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Bath-2-shower.jpg); [North-Bath-2-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders-r02/North/North-Bath-2-vanity.jpg).

### N-3 — North / Triplex — Bath 3

**Visible:** Deep olive-green vertical shower field, light contrasting joints, dark hardware; pale basin and wood cabinet against plain white wall.

**Native assignment evidence:** Three `Tones Emerald on visible shower liner` materials use the Emerald bitmap on shower object ending `2_3`. Cortar Grey is selected in the Bath 3 shared-floor coordinate region, with a saved 609.6 × 304.8 mm module. No room-specific Sandstone niche user is established in the 21-material summary.

**Live scheduled scope:** 357 `6413683798900612`: Emerald 2×20 Glossy surround; 358 `4161883985215364`: Grey 12×24 Soft floor; 359 `1026152877653892`: Sandstone 2×20 Glossy niche.

**Discrepancy / review action:** Emerald name versus olive render needs actual sample/image color review, not relabeling. Scheduled niche finish not proved by these views/native summary. Confirm floor layer bounds and niche slots before declaring a complete scheduled/model match.

**Images inspected:** [North-Bath-3-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Bath-3-shower.jpg); [North-Bath-3-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders-r02/North/North-Bath-3-vanity.jpg).

### N-4 — North / Triplex — Bath 4

**Visible:** Large grey shower panels, white fittings, pale floor and cabinet block. No basin visible; tub/basin decisions remain open.

**Native assignment evidence:** Four `North Bath 4 | Cortar Charcoal wall` variants; dedicated `North Bath 4 | Cortar Bone Soft floor`. Charcoal/Bone source bitmaps are explicit. No Clara Caviar material occurs in the North tile receipt.

**Live scheduled scope:** 361 `502709287976836`: Charcoal 24×48 Soft surround; 362 `5006308915347332`: Bone 12×24 Soft floor; 363 `5529752505024388`: Clara Caviar 2×8 niche.

**Discrepancy / review action:** Main wall/floor families align. Scheduled Caviar niche not verified in native inventory or selected views, and wet-niche suitability is unresolved. Grey image tone alone is not a different SKU. Preserve missing-basin/tub uncertainty; finishes cannot establish those selections.

**Images inspected:** [North-Bath-4-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Bath-4-shower.jpg); [North-Bath-4-overview.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Bath-4-overview.jpg).

### N-PW — North / Triplex — Powder

**Visible:** Orange horizontal strips with repeated pale bands flank the mirror; expressive dark vessel, pale stone shelf and gold faucet.

**Native assignment evidence:** `Camel and Wheat` on wall 15803346 uses separate Haze Camel and Wheat bitmaps.

**Live scheduled scope:** 365 `4966802551603076`: Haze Camel + Wheat 1.6×5 Matte vanity feature wall, stacked mix.

**Discrepancy / review action:** Product family agrees; current render is a strongly banded mix, while schedule leaves ratio/layout to be set. Verify physical format, actual joint spacing and product color before assessing a new blend. The floor is not identified by this powder tile row or selected view.

**Images inspected:** [North-Powder-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Powder-vanity.jpg).

### N-LP — North / Triplex — Lower Powder (Powder 2)

**Visible:** Dark grey square-grid panels flank the mirror; dark veined vessel on pale counter with dark hardware.

**Native assignment evidence:** `Indigo Edge` on wall 18798112 uses VeraForma_Indigo_Edge_BaseColor.png.

**Live scheduled scope:** 367 `7258108729032580`: Vera Forma Indigo Edge 6×6 Glossy Relief feature wall.

**Discrepancy / review action:** Scheduled/native family agrees, but rendered relief and gloss look subdued in this view. Verify real relief, edges and grazing light before claiming source fidelity. Grey appearance is an observation, not a substitute product. Floor identity not established.

**Images inspected:** [North-Powder-2-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/North/North-Powder-2-vanity.jpg).

### S-P — South / Penthouse — Primary

**Visible:** Pale cream/white large shower panels and pale fluted vanity piers with oak and dark metal. A long recessed wall feature is visible in the shower.

**Native assignment evidence:** Capri Oyster 24×48 wall variants and Capri Oyster 24×24 bath/shower/WC floor layer; `Cortar Bone on existing relief` remains on three vanity strips. Shared floor shader also retains Bone, Charcoal and Grey layers.

**Live scheduled scope:** 330 `4302621473570692`: Bone 24×48 Soft + Bone Reed relief; 331 `2715002737917828`: Bone 24×48 Soft floor + 12×24 Anti-Slip pan; 332 `6554421287255940`: NO PRIMARY NICHE / NO TILE PRODUCT.

**Discrepancy / review action:** Capri field/floor differ from schedule; retained relief needs exact Reed/Ribbed identity, not just Bone color. Visible recess versus no-niche procurement note is unresolved retained-model scope; do not create a new niche product/quantity. Large-format pan layout is unverified.

**Images inspected:** [South-Primary-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Primary-shower.jpg); [South-Primary-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Primary-vanity.jpg).

### S-2 — South / Penthouse — Bath 2

**Visible:** Deep navy vertical surround, contrasting pale joints and white fittings; pale vanity with grey-beige floor.

**Native assignment evidence:** Five `Tones Sapphire tub surround` materials on walls/restored party wall. Shared floor has a Cortar Grey layer over the Bath 2 coordinate region, with a saved 609.6 × 304.8 mm module. Sandstone niche material is not listed in South's 17-material receipt.

**Live scheduled scope:** 334 `8806221100941188`: Sapphire 2×20 Glossy surround; 335 `221234311266180`: Grey 12×24 Soft floor; 336 `7218602365288324`: Sandstone 2×20 Glossy niche.

**Discrepancy / review action:** Wall family matches. Floor mask/actual size and scheduled niche assignment still require exact proof. Existing view does not show the niche; absence from view alone does not prove absence from scene.

**Images inspected:** [South-Bath-2-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Bath-2-shower.jpg); [South-Bath-2-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders-r02/South/South-Bath-2-vanity.jpg).

### S-3 — South / Penthouse — Bath 3

**Visible:** Near-white vertical surround and white vanity/fittings; pale floor. Alcove tub remains visible.

**Native assignment evidence:** Three `Tones Opal tub surround` materials. Shared floor selects Cortar Bone over the Bath 3 coordinate region, with a saved 609.6 × 304.8 mm module; Sandstone niche is not established by the South tile inventory.

**Live scheduled scope:** 338 `4724833938636676`: Opal 2×20 Glossy surround; 339 `2473034124951428`: Bone 12×24 Soft floor; 340 `1589102831075204`: Sandstone 2×20 Glossy niche.

**Discrepancy / review action:** Exact Opal wet-wall status remains a source conflict: Tones collection lists wet areas, while the color page/schedule need explicit resolution. Do not silently replace with Sandstone. Alcove tub/drain conflict is frozen. Floor mask and niche need native attribution.

**Images inspected:** [South-Bath-3-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Bath-3-shower.jpg); [South-Bath-3-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders-r02/South/South-Bath-3-vanity.jpg).

### S-4 — South / Penthouse — Bath 4

**Visible:** Pale vertically ribbed shower, darker rectangular floor, wood/pale vanity and retained dark Roccesco hardware.

**Native assignment evidence:** Three `South Bath 4 | Cortar Bone Ribbed wall` materials; shared floor selects Cortar Charcoal over the Bath 4 coordinate region, with a saved 609.6 × 304.8 mm module. Clara Caviar has no explicit material in the South tile receipt.

**Live scheduled scope:** 342 `6976633752321924`: Bone Ribbed 24×48 Relief full shower wall; 343 `1347134218108804`: Charcoal 12×24 Soft floor; 344 `6092702458445700`: Clara Caviar 2×8 niche.

**Discrepancy / review action:** Critical wet-use hold: current Bone Ribbed page lists walls/backsplashes but no wet-area approval. Caviar niche is neither proven modeled nor wet-approved. Schedule also retains an unresolved quote quantity gap. Keep Roccesco and physical mounting unchanged.

**Images inspected:** [South-Bath-4-shower.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Bath-4-shower.jpg); [South-Bath-4-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Bath-4-vanity.jpg).

### S-PW — South / Penthouse — Powder

**Visible:** Taupe/beige horizontal textured strips flank mirror; dark figured vessel, pale stone shelf and gold faucet.

**Native assignment evidence:** `Earth Lines` on wall 12384944 uses VeraForma_Earth_Lines_BaseColor.png.

**Live scheduled scope:** 346 `6851772612214660`: Vera Forma Earth Lines 2×10 Glossy Relief vanity feature wall.

**Discrepancy / review action:** Family agrees; physical relief/gloss requires source and grazing-light verification. Current visible texture is not proof of actual face variation. Floor identity not established by schedule tile row or this view.

**Images inspected:** [South-Powder-vanity.jpg](../../../wieland_bathroom_continuation_20261122/native/delivery/review/renders/South/South-Powder-vanity.jpg).

## Fresh native layer attribution — 2026-11-22

These are saved shader-selection conditions, derived by the integrator and independently read here. Bounds below are rounded to four decimal places in **model metres**; all listed secondary floor masks also require upward normals greater than 0.92. The linked [native surface record](../visualization/NATIVE_SURFACE_LAYERS.md) and [assignment JSON](../visualization/evidence/r01/tile-assignment-register.json) retain full precision, objects and higher-priority exclusions. They are not room takeoffs, surveyed dimensions or blanket proof of every polygon.

| Room / active layer | X interval | Y interval | Z interval | Saved grid module |
| --- | --- | --- | --- | --- |
| North Bath 2 — Cortar Clay | −13.8624 to −12.2935 | 20.1878 to 22.5108 | 5.2712 to 5.2952 | 609.6 × 304.8 mm |
| North Bath 3 — Cortar Grey | −13.7671 to −12.2427 | 22.5548 to 24.7714 | 5.2712 to 5.2952 | 609.6 × 304.8 mm |
| North Bath 4 — Cortar Bone, region 1 | −13.8882 to −11.3473 | 23.4152 to 24.5142 | −1.5360 to −1.5120 | 609.6 × 304.8 mm |
| North Bath 4 — Cortar Bone, region 2 | −12.9035 to −11.3473 | 24.5138 to 24.9396 | −1.5360 to −1.5120 | Same grid |
| South Bath 2 — Cortar Grey | −7.4425 to −5.9340 | 12.2996 to 14.4621 | 8.5224 to 8.5464 | 609.6 × 304.8 mm |
| South Bath 3 — Cortar Bone | −3.3340 to −1.2254 | 16.2016 to 17.7229 | 8.5224 to 8.5464 | 609.6 × 304.8 mm |
| South Bath 4 — Cortar Charcoal | −2.8451 to −1.3207 | 22.6564 to 24.7902 | 8.5224 to 8.5464 | 609.6 × 304.8 mm |

North Primary Carbone floor uses two higher-priority regions; South Primary Capri floor uses three. Their full coordinates and exclusions are in the same native record. North's Clay side-wall/pan slot-only exception and main-wall override are now distinguished in its room entry. Powder floor product identity and unverified niche assignments remain open.

**Scale consequence:** these saved 609.6/304.8 mm values are nominal inch conversions, not verified Cortar work dimensions. The official catalog gives 598 × 298 mm bodies for nominal 12 × 24; at a 2 mm design joint the corresponding pitch is 600 × 300 mm. Likewise, existing 1219.2 × 609.6 mm Cortar wall modules differ from a 1198 × 598 mm body plus 2 mm joints. Candidate mapping must record actual body dimensions, grout width and shader pitch separately. This is a documented source/model module discrepancy; no baseline was changed.

## Technical concerns carried into candidate review

| ID | Concern | Required disposition |
| --- | --- | --- |
| QA-01 | Primary modeled fields/floors differ from live Cortar selections | Explicitly keep, revise or reject in the design matrix; no silent schedule update. Both primaries are benchmarks, not owner-approved. |
| QA-02 | Tones Opal color-specific wet-use evidence conflicts with broader collection tags | Resolve exact color/finish for shower walls using manufacturer confirmation; collection label alone cannot close the recorded hold. |
| QA-03 | Bone Ribbed shower wall; Clay Ribbed/Bone Reed proposed wet features | Exact relief variant wet-wall confirmation or documented replacement. Do not transfer flat-tile approval to relief. Dry vanity uses are distinct. |
| QA-04 | Clara Caviar wet niches and unproven native niche users | Confirm intended room/extent, exact finish and written wet-niche suitability. Do not assume a scheduled niche is modeled. |
| QA-05 | Primary no-niche schedule corrections | Historical niche quantities are not procurement quantities. South's visible recessed feature is a retained-model discrepancy, not authorization to add a tile product. |
| QA-06 | Shared floor layers | Fresh mask bounds and layer sources are now documented above. Verify actual face intersections, room-edge coverage and product work sizes/joints before appearance signoff. Preserve other rooms when changing shared shaders. |
| QA-07 | Variation and relief | Packed bitmap existence is insufficient. Record genuine source-face count, valid direction/variation method, scale and grazing/room/close views; separately report pattern depth, grout depth and clearance for sculpted tiles. |
| QA-08 | Installation information | Record exact grout product/color/width, edge/trim and inside/outside corner treatment, transitions and wet details. No construction or code-compliance conclusion from these renders. |
| QA-09 | Supply | Reconfirm exact code, sample, quantity, lot, lead time and Chicago delivery. Schedule's Sept 3 quote, default-store web stock and generic quick-ship text are not a project stock allocation. |

## Native tile-binding index

Names below are exact receipt material names with the common prefix `Interior finish study | ` omitted. User labels identify actual reported scene users; they are not a new geometric intersection check. All referenced texture nodes were reported packed. A bitmap filename is source lineage, not independent product approval.

| Unit | Material | Layers | Source property | Reported users |
| --- | --- | ---: | --- | --- |
| North | North Bath 4 \| Cortar Charcoal wall.002 | 1 | `Cortar_Charcoal_BaseColor.jpg` | `IFC \| IfcWallStandardCase \| 16072876` |
| North | North primary main shower wall \| Carbone Ash 24 x 48 | 2 | `101129526-horizontal.jpeg` | `IFC \| IfcWallStandardCase \| 18056073` |
| North | North primary shower pan \| Carbone Ash 24 x 48 | 1 | `101129526.jpeg` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_4` |
| North | North primary secondary shower wall \| Capri Oyster 24 x 48 | 1 | `101487718.jpeg` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_4` |
| North | North primary bath and WC \| Carbone Ash 24 x 48.001 | 2 | `101129526.jpeg` | `WI_OakFloor2` |
| North | North primary bath and WC \| Carbone Ash 24 x 48 | 4 | `101129526.jpeg` | `Floors_Floor_Wood_Joist_16__-_Wood_Finish_2` |
| North | North Bath 4 \| Cortar Charcoal wall.001 | 1 | `Cortar_Charcoal_BaseColor.jpg` | `IFC \| IfcWallStandardCase \| 18131310` |
| North | North Bath 4 \| Cortar Bone Soft floor | 1 | `Cortar_Bone_BaseColor.jpg` | `Floors_Floor_Generic_-_10__3` |
| North | Tones Emerald on visible shower liner.002 | 1 | `Tones_Emerald_BaseColor.png` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3` |
| North | Indigo Edge | 1 | `VeraForma_Indigo_Edge_BaseColor.png` | `IFC \| IfcWallStandardCase \| 18798112` |
| North | North Bath 4 \| Cortar Charcoal wall | 1 | `Cortar_Charcoal_BaseColor.jpg` | `IFC \| IfcWall \| 16275500` |
| North | Tones Emerald on visible shower liner.001 | 1 | `Tones_Emerald_BaseColor.png` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3` |
| North | Tones Sandstone niche | 1 | `Tones_Sandstone_BaseColor.png` | `IFC \| IfcWall \| 12459747` |
| North | Tones Emerald on visible shower liner | 1 | `Tones_Emerald_BaseColor.png` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3` |
| North | Camel and Wheat | 1 | `Haze_Camel_BaseColor.png` | `IFC \| IfcWallStandardCase \| 15803346` |
| North | North Bath 4 \| Cortar Charcoal wall.003 | 1 | `Cortar_Charcoal_BaseColor.jpg` | `IFC \| IfcWall \| 10534415`; `IFC \| IfcWallStandardCase \| 15957327`; `IFC \| IfcWallStandardCase \| 16377761`; `IFC \| IfcWallStandardCase \| 16377779` |
| North | North primary \| Cortar Clay shower side wall | 1 | `Cortar_Clay_BaseColor.jpg` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_4` |
| North | Tones Copper | 1 | `Tones_Copper_BaseColor.png` | `IFC \| IfcWall \| 12459747` |
| North | North primary \| Cortar Clay anti-slip pan | 1 | `Cortar_Clay_BaseColor.jpg` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_4` |
| North | Cortar Clay on existing relief | 1 | `Cortar_Clay_BaseColor.jpg` | `North primary \| Vanity tile strip 1`; `North primary \| Vanity tile strip 2`; `North primary \| Vanity tile strip 3` |
| North | North primary shower return \| Carbone Ash 24 x 48 | 1 | `101129526-horizontal.jpeg` | `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_4` |
| South | South primary shower wall \| Capri Oyster 24 x 48 | 1 | `101487718.jpeg` | `IFC \| IfcWallStandardCase \| 16428717` |
| South | Tones Sapphire tub surround.004 | 1 | `Tones_Sapphire_BaseColor.png` | `IFC \| IfcWallStandardCase \| 16428780` |
| South | Cortar Bone on existing relief | 1 | `Cortar_Bone_BaseColor.jpg` | `South primary \| Vanity tile strip 1`; `South primary \| Vanity tile strip 2`; `South primary \| Vanity tile strip 3` |
| South | South Bath 4 \| Cortar Bone Ribbed wall | 1 | `Cortar_Bone_Ribbed_BaseColor.jpg` | `IFC \| IfcWallStandardCase \| 16428805` |
| South | Tones Opal tub surround | 1 | `Tones_Opal_BaseColor.png` | `IFC \| IfcWallStandardCase \| 16428744` |
| South | South primary bath, shower floor and WC \| Capri Oyster 24 x 24 | 5 | `101488070.jpeg` | `Floors_Floor_Generic_-_1_-2_` |
| South | South primary shower wall \| Capri Oyster 24 x 48.002 | 1 | `101487718.jpeg` | `IFC \| IfcWallStandardCase \| 16414456` |
| South | South Bath 4 \| Cortar Bone Ribbed wall.002 | 1 | `Cortar_Bone_Ribbed_BaseColor.jpg` | `IFC \| IfcWallStandardCase \| 16428619` |
| South | Tones Sapphire tub surround.002 | 1 | `Tones_Sapphire_BaseColor.png` | `IFC \| IfcWallStandardCase \| 10937080` |
| South | Tones Sapphire tub surround.003 | 1 | `Tones_Sapphire_BaseColor.png` | `IFC \| IfcWallStandardCase \| 10889683`; `IFC \| IfcWallStandardCase \| 10937080` |
| South | Earth Lines | 1 | `VeraForma_Earth_Lines_BaseColor.png` | `IFC \| IfcWallStandardCase \| 12384944` |
| South | South primary shower wall \| Capri Oyster 24 x 48.001 | 1 | `101487718.jpeg` | `IFC \| IfcWallStandardCase \| 16428738` |
| South | Tones Sapphire tub surround.001 | 1 | `Tones_Sapphire_BaseColor.png` | `IFC \| IfcWallStandardCase \| 16428596` |
| South | South Bath 4 \| Cortar Bone Ribbed wall.001 | 1 | `Cortar_Bone_Ribbed_BaseColor.jpg` | `IFC \| IfcWallStandardCase \| 16428814` |
| South | Tones Opal tub surround.001 | 1 | `Tones_Opal_BaseColor.png` | `IFC \| IfcWall \| 10870528`; `IFC \| IfcWallStandardCase \| 16428745` |
| South | Tones Sapphire tub surround | 1 | `Tones_Sapphire_BaseColor.png` | `South Bedroom 2 Bath \| Restored party wall` |
| South | Tones Opal tub surround.002 | 1 | `Tones_Opal_BaseColor.png` | `IFC \| IfcWall \| 10870528`; `IFC \| IfcWallStandardCase \| 16428739` |

### Explicit shared-floor caution

North's `North primary bath and WC | Carbone Ash 24 x 48` has four tile layers and still binds Cortar Clay, Cortar Grey and Carbone images; its `.001` counterpart also binds wood-floor images. South's `South primary bath, shower floor and WC | Capri Oyster 24 x 24` has five tile layers and binds Cortar Bone, Charcoal, Grey and Capri images. Consequently **Carbone/Capri material names do not mean every North/South secondary floor is Carbone/Capri**. The existing origin arrays are retained in the linked verification JSON, but origin alone is not the full mask extent.

## Scope retained

Original 57 placement adjustments and later powder/stone/mirror/tile work remain baseline evidence and are not reapplied. North Bath 4 basin/tub, South Bath 3 alcove-tub/drain conflict, and primary tub variant choices stay unresolved. North freestanding filler and South Bath 4 Roccesco remain retained. No model, original, Revit, Smartsheet or other producer's file is changed by this register.

## Review status

Room visuals and live schedule baseline: **documented**. Native coordinate masks, layer priority and slot-only exceptions: **documented**; exact face coverage, powder floor identity and niche gaps remain open. All **18 submitted secondary/powder options** now have revision-specific technical dispositions in [MATERIAL_CANDIDATE_QA.md](MATERIAL_CANDIDATE_QA.md), with unresolved identity, wet-use, face and assembly holds. The critic's first-pass review now covers all 18 proposals: 17 REVISE and one rejected composition; no candidate PASS. Native candidate proof and prime acceptance remain pending. External Deep Research is **started / report pending**, per prime's update recorded by the critic. This file is an interim input; no final gate is claimed.

