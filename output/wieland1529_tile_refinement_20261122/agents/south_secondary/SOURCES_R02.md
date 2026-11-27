# South Bath 2 / South Bath 3 — source register

Revision 02 · researched 22 November 2026 · **DESIGN DEVELOPMENT / REVIEW REQUEST, NOT A PURCHASE SPECIFICATION**

This register supports [SCHEMES.md](SCHEMES.md). Source facts, visual observations and proposed design decisions are distinguished below. All public links were accessed on 2026-11-22. Availability, dealer quotations, exact supplied caliber, batch appearance and physical samples remain unconfirmed. The historical vendor shortlist is provisional; no live schedule was changed.

## 1. Project evidence and room identity

The task files `TASK_BRIEF.md`, `SOURCE_INDEX.md`, `REVIEW_GATES.md` and `PRIME_RESEARCH_DIRECTION.md` were read, together with `agents/material_qa/CURRENT_TILE_REGISTER.md`, the existing native review report, South r01 verification and implementation receipts, and the schedule readback.

Baseline delivery root:

`/3d-model-workflow/output/wieland_bathroom_continuation_20261122/native/delivery/`

| Evidence | Actual file inspected | Observation, not product certification |
| --- | --- | --- |
| D1 — Bath 2 wet zone | `review/renders/South/South-Bath-2-shower.jpg` | Navy/slate narrow vertical tile; white rainhead, controls and handshower; white tub/rim visible. |
| D2 — Bath 2 vanity | `review/renders-r02/South/South-Bath-2-vanity.jpg` | Very pale green-white stone/block vanity, white basin and fittings, pale walls, gray-beige floor. No wood vanity is visible. |
| D3 — Bath 3 wet zone | `review/renders/South/South-Bath-3-shower.jpg` | Near-white narrow vertical tile; silver/chrome fittings; modeled alcove tub rim/overflow. |
| D4 — Bath 3 vanity | `review/renders-r02/South/South-Bath-3-vanity.jpg` | Very pale stone/block vanity, white basin, chrome faucet, pale floor, window. No new wood cabinetry is justified by this view. |

All four are 800 × 600 source renders, inspected individually at their native resolution rather than only as contact sheets. Their checksums are:

- D1: `14e7c89db8b1082f76dcf57649c3b214184af61815ae8be5bea64bc71010a6cf`
- D2: `f6662925f9227d9ad1968bd9feb096e9c004f29089772ff67c08ee6140c9d928`
- D3: `983f80cfe7164cafff260ffa98779a6f746487a9031c0a70aa0bec7c8e079908`
- D4: `78aafbe1de02f7d42baf45ef72ee1289bec4a77a22ea3f19a9f872b855f93f67`

The South corrected r01 model receipt records SHA-256 `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`. This worker did not open or modify the model in Blender.

The live-sheet reference, as independently reported by material QA, is version 2127 of sheet 8569278453206916:
[Wieland finish schedule](https://app.smartsheet.com/sheets/vH9M9w3G2GPC4m2pmHPprqr8R4235pmqHJWhjJ31).

| Room | Current scheduled finish rows | Native evidence and restriction |
| --- | --- | --- |
| South Bath 2 | 334 / `8806221100941188`: Tones Sapphire 2 × 20 Glossy. 335 / `221234311266180`: Cortar Grey 12 × 24 Soft. 336 / `7218602365288324`: Tones Sandstone 2 × 20 Glossy niche. | Sapphire wall-material variants are present; the shared floor includes Cortar Grey. Room-specific floor-mask boundaries still need integrator proof. Scheduled niche is not proof of a visible modeled niche. |
| South Bath 3 | 338 / `4724833938636676`: Tones Opal 2 × 20 Glossy. 339 / `2473034124951428`: Cortar Bone 12 × 24 Soft. 340 / `1589102831075204`: Tones Sandstone niche. | Opal wall-material variants are present; shared floor includes Cortar Bone. Opal color-specific wet-use review is held by QA. Room-specific masks still need proof. |
| Bath 2 tub | Fixture row 57 / `4952890189479812`: Duravit Starck built-in acrylic tub, nominal 59 × 29.5 in, white, `700332000000090`. | Schedule dimension identifies a fixture product; it is **not** a measured room dimension or authority to resize the model. |
| Bath 3 conflict | Fixture row 72 / `8566765403635588`: Delta `DT062412`, 4-in square tile-in shower drain, chrome; no matching tub row established. | The exact code/name were rechecked in `root_live_schedule_readback.json`; its product reference is https://www.deltafaucet.com/parts/product/DT062412.html . Native alcove tub remains. No pan design, drain relocation or tub removal is proposed. |

The North/South task names correspond to Triplex/Penthouse in the working mapping; the sheet alone does not prove cardinal orientation. Primary-bath renders are qualified aesthetic references: their current native finishes differ from scheduled Cortar entries. Neither is an owner-approved finish standard.

## 2. Built-project evidence

These are completed architectural/interior projects on the originating designer's website. They inform composition; they do not establish Wieland dimensions, construction details or product approvals.

### P1 — Nancy Iraggi, Santa Monica Art House guest bathroom

- Project: [Santa Monica Art House](https://www.nkidesign.com/santa-monica-art-house), designer Nancy Iraggi / NKI Design; the page identifies the guest-bath project as 2025.
- [Specific photograph inspected](https://static.wixstatic.com/media/901240_d49d46008b9a4b17a1ca4bbdd91ecada~mv2.jpg/v1/fit/w_900%2Ch_1049%2Cq_90%2Cenc_avif%2Cquality_auto/901240_d49d46008b9a4b17a1ca4bbdd91ecada~mv2.jpg).
- Local evidence: `evidence/nki-santa-monica-guest-bath-preview.jpg`. The viewed image shows blue-veined large tile, a pale countertop, mirror and warm metal fittings. The page additionally describes maple and integrated lighting.
- **Bath 2 transfer — design opinion:** controlled blue can belong to a guest bath when adjoining planes and vanity are composed together. Wieland needs less graphic veining and a muted blue; retained white fittings mean the precedent's warm metal cannot be copied. No new maple, mirror or light fixture is proposed.

### P2 — Floisand Studio Architects, Magnolia ensuite

- Project: [Magnolia](https://www.floisandstudio.com/residential/magnolia), Seattle, built 2026; contractor Dyna Builders; photographs Benjamin Benschneider, as credited by the architect.
- [Specific photograph inspected](https://images.squarespace-cdn.com/content/v1/634efb809fd81d187fb6e9fa/1790117253203-P323LXFHGCO4HUCIGT8J/b_Magnolia_Bath_2.jpg).
- Local evidence: `evidence/floisand-magnolia-bath-preview.jpg`. The photo shows walnut cabinetry, a stone counter/tub edge, pale tile and disciplined horizontal relationships to the window and backsplash.
- **Bath 3 transfer — design opinion:** organize tile joints around existing architectural datums and let one material extend between wet and vanity zones. Do not copy cabinetry, black taps, tub size or mirror layout. Existing Wieland geometry governs.

### P3 — Norm Architects, Kolon House / Kolon Loft

- Project: [Kolon House](https://normcph.com/project/kolon-loft/), Gentofte, Denmark. The current page includes photographs with differing publication periods; no single completion year is inferred here.
- [Specific bathroom photograph inspected](https://normcph.com/wp-content/uploads/2025/03/NormArchitects_PrivatHome_Gentofte_PhotoCredit_JonasBjerrePoulsen_Lowres_21.jpg), credit embedded in the designer's asset name: Jonas Bjerre-Poulsen.
- Local evidence: `evidence/norm-kolon-bathroom-preview.jpg`. Walnut, a dark stone counter, pale wall and muted square floor create tonal depth with relatively few materials.
- **Bath 2 and Bath 3 transfer — design opinion:** make the existing pale vanity legible against a warmer or darker whole wall, rather than add another small accent. The wood/stone balance is a compositional lesson; no new wood or replacement stone is authorized.

### P4 — Norm Architects, Kent Avenue Penthouse

- Project: [Kent Avenue Penthouse](https://normcph.com/project/kent-avenue-penthouse/), New York, 2024; photographer Jonas Bjerre-Poulsen credited on the project.
- [Specific bathroom photograph inspected](https://normcph.com/wp-content/uploads/2024/10/Norm-Architects_KENT-AVENUE_JBP_60-1.jpg).
- Local evidence: `evidence/norm-kent-bathroom-preview.jpg`. Broad gray stone planes, restrained joints and silver-toned fittings form a continuous composition.
- **Bath 2 and Bath 3 transfer — design opinion:** use broad, low-contrast fields to give fixtures visual precision. Wieland's secondary rooms do not need the precedent's basin, expensive slab scale or an all-gray palette.

Room precedent sets: **Bath 2: P1, P3, P4. Bath 3: P2, P3, P4.** Each room therefore has three relevant built references. An additional Norm Guest House No. 16 image was downloaded during research, but it depicts a closet/threshold rather than a complete bath; it is excluded from the room evidence.

## 3. Candidate products and evidence limits

All dimensions below are nominal product formats, not measured cut sizes. “Verified” means the cited source states that fact; it does not mean ordered, sampled or approved for every location.

### T1 — muted blue wall candidate

**Elm Metra Dust Blue / manufacturer reference MILEstone Urban Living Dust Blue, MATTE, nominal 24 × 48 in.**

- [Elm exact color page](https://www.elmsurfaces.com/product/metra-dust-blue) lists the format, 8-mm thickness, matte/raw/chiseled choices and wall/floor/wet-area applications. Only the **Matte** choice is proposed.
- [MILEstone current exact product page](https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-dust-blue) identifies `1104437`, 8 mm, porcelain, V2 and wet DCOF ≥0.42.
- [Elm-linked catalog](https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6a3c280dfebd4fdaaffba99b_Metra%20PDF_compressed.pdf) instead prints `1102472` for Dust Blue 24 × 48 Matte (PDF pages 11/28 inspected). **The supplied SKU/alias relationship is unresolved; do not treat the two codes as interchangeable or assert one supersedes the other.**
- [Exact supplier swatch](https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe750833cf_elm-porcelain-tile-urban-living-dust-blue.jpg), 600 × 1200 pixels, supports a desaturated blue-gray fine mineral appearance. It is one face only; face count, calibrated color and non-repeat proof are pending.
- The [current factory brochure linked from that product page](https://www.milestonetiles.com/cdn/shop/files/MILE_stone_Urban_Living_Brochure_WEB.pdf?v=6126296916419429894) also prints Dust Blue `1102472` and labels the floor series rectified on page 28, visually inspected. The code conflict therefore exists within the factory's own sources; its cause is unconfirmed. A **1/8 in design joint** follows the factory's rectified-tile guidance, conditional on the supplied item matching the documented rectified series. Exact purchasing identity remains HOLD.

### T2 — common warm neutral wall and dry-floor candidate

**Elm Metra Sand / manufacturer reference MILEstone Urban Living Sand, MATTE.**

- [Elm Sand color page](https://www.elmsurfaces.com/product/metra-sand) lists wall/floor/wet applications and the proposed formats.
- [24 × 48 in manufacturer page](https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand): `1104433`, 8 mm, V2, wet DCOF ≥0.42.
- [24 × 24 in manufacturer page](https://www.milestonetiles.com/products/urban-living-24x24-matte-porcelain-tile-in-sand): `1104859`, 8 mm, V2, wet DCOF ≥0.42.
- [Exact Sand swatch](https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe750833c6_elm-porcelain-tile-urban-living-sand.jpg) was visually inspected: a warm mineral beige with fine movement. Color against the retained pale green-white vanity needs a physical sample.
- The current factory brochure page 28 visually confirms the same Sand codes under **Rectified—color body**. The proposed joint is **1/8 in**, consistent with the factory FAQ for rectified tile. Exact actual caliber, dealer confirmation, lot and multi-face files remain pending. This is the proposed **level bathroom floor** family; it is not cleared as a shower-pan design.

### T3 — warm taupe stone-look wall alternative

**MSI Soreno Taupe, nominal 24 × 48 in, Matte, `NSORTAU2448`.**

- [Exact MSI color page](https://www.msisurfaces.com/porcelain-soreno/taupe/) lists the code, porcelain/color-body construction, matte finish, low variation, residential wall/floor use, PEI 4 and DCOF >0.42.
- [MSI Soreno commercial board](https://cdn.msisurfaces.com/files/flyers/soreno-commercial-board.pdf) recommends 1/8 in grout and a limited stagger; the design uses straight stack. The published field thickness is approximately 3/8 in / 9.5 mm; exact lot data still require confirmation.
- **Conflict:** the PDF's visible lower table on page 2 states DCOF **<0.42**. This is not just a text-extraction artifact. Other printed table fields also need manufacturer clarification. New floor use is **HOLD**; this proposal uses it only as a wall candidate, with shower-wall application/assembly still for independent QA.
- [Supplier image inspected](https://cdn.msisurfaces.com/images/porcelainceramic/soreno-taupe-porcelain.jpg) depicts multiple tiles/joints, not a single tile face. It supports color and pattern assessment only; do not map this entire image onto one tile.
- Supplemental HTML asset check: the separate [24 × 48 image](https://cdn.msisurfaces.com/images/porcelainceramic/soreno-taupe-porcelain-24x48.jpg) also contains multiple offset tiles and baked joints. Its 805 × 805-pixel original is preserved as `evidence/msi-soreno-taupe-24x48.jpg`; visual inspection does **not** clear it as a full-resolution single face or multi-face library.

### T4 — horizontal travertine-look wall alternative

**MSI Cordova Avorio, nominal 24 × 48 in, Matte/3D, `NCORAVO2448-3D`.**

- [Exact MSI color page](https://www.msisurfaces.com/porcelain-cordova/avorio/) identifies color-body porcelain, V3, PEI 4, DCOF >0.42 and residential wall/floor use. The 3D designation describes tactile alignment with the printed stone character, not permission to invent deep fluting.
- [MSI Cordova commercial board](https://cdn.msisurfaces.com/files/flyers/cordova-commercial-board.pdf) supports the size family and 1/8 in grout guidance. Exact delivered thickness/edge and current technical sheet remain for QA.
- **Conflict:** the visible Cordova-values table on PDF page 2 states DCOF **<0.42**, contrary to the current page. New floor use is **HOLD**. The source also contains reused table content; no explanation from the manufacturer has been obtained.
- [Supplier image inspected](https://cdn.msisurfaces.com/images/porcelainceramic/cordova-avorio-porcelain.jpg) is an installed multi-tile composition with horizontal stone bands. It is not a flat single-face texture. Authentic face files and relief data remain pending.
- Proposed use is wall only, subject to wet-wall confirmation. Do not extend this selection to the unresolved Bath 3 pan.
- Supplemental physical-appearance reference: [official Avorio edge/macro image](https://cdn.msisurfaces.com/images/porcelainceramic/edge/cordova-avorio-porcelain-edge.jpg), saved and inspected as `evidence/msi-cordova-avorio-edge.jpg`, shows a fine mineral surface and a tile-body edge under grazing view. It supports the subtle tactile interpretation; perspective, lighting and absent scale prevent a millimeter relief or thickness measurement. Do not convert this shaded photograph into an invented height map.

### T5 — joint and care references

- [MILEstone FAQ](https://www.milestonetiles.com/pages/faq): explicitly recommends **1/8 in minimum for rectified tile** and **3/16 in for pressed tile**, plus offset limits. The rectified-series brochure supports the revised 1/8-in design; a wider applicable requirement governs. It also distinguishes the tile from the complete shower assembly.
- [MAPEI Ultracolor Plus FA](https://mapeihome.com/flooranddecor/product/ultracolor-plus-fa/): cementitious grout for joints 1/16–3/4 in; candidate colors **5002 Pewter** and **5093 Warm Gray** appear on the official chart. These are starting sample choices, not a claim of exact color match.
- [MAPEI Mapesil T Plus](https://mapeihome.com/flooranddecor/product/mapesil-t-plus/): 100% silicone, suitable for wet/dry changes of plane; corresponding grout colors available. Movement-joint sizing and compatibility require assembly review.
- [MSI porcelain installation/care guide](https://cdn.msisurfaces.com/files/flyers/porcelain-installation-guide-v2.pdf): use compatible neutral cleaner and nonabrasive cleaning; perform a small-area trial. No acid treatment, polishing or sealing regimen is invented for these candidates.
- [American Olean industry standards](https://www.americanolean.com/our-mission/industry-standards), reviewed and summarized by prime in `PRIME_RESEARCH_DIRECTION.md`: a wet DCOF threshold does not independently establish shower-pan suitability. This worker relies on the prime's cited technical review for that distinction.

## 4. Dispositions and procurement holds

| Item | Disposition | Required next evidence |
| --- | --- | --- |
| Metra / Urban Living alias and differing Dust Blue codes | Design candidate; exact order code HOLD | Elm quotation or written factory/dealer crosswalk stating color, finish, size, code and current data. |
| Metra edge and minimum joint | Current factory brochure confirms rectified floor series; FAQ supports 1/8 in. Sand codes match; Dust Blue identity still held. | Supplied item, actual caliber/lot and any stricter installation requirement; larger minimum governs. |
| Soreno / Cordova contradictory DCOF | Excluded from proposed floors; wall status still subject to QA | Written current product-specific data; do not label the PDFs typographical errors without confirmation. |
| Tones Opal existing surround | Current baseline only; QA wet-use HOLD preserved | Color-specific written use evidence if retained. |
| Product face sets | Source swatches only; native visual gate pending | Genuine multiple factory faces, physical size, relief/roughness evidence and installed variation proof. |
| Shelf/niche edge pieces | Not specified from an unseen recess | Confirm modeled recess and compatible available trim; obtain physical edge sample. |
| Tile stock, cost, lead time | PENDING for all options | Written dealer quote by exact SKU/lot; no current-price or availability claim. |
| Owner selection, Deep Research and final acceptance | PENDING | Independent critic/technical findings, actual native renders, external report disposition and prime signoff. |

Rejected or omitted searches: **Elm Cozy Denim** is described as structured 3D, so it was not substituted for a smooth blue matte field. **Metra Cashmere** was not treated as a large-format floor tile when its listed wall formats differed. **Haze Steel Blue** would preserve a narrow-strip reading without enough new technical evidence. Soreno Ivory and other neutral options were researched but are not additional proposed families.

### Exact questions for the procurement/technical reviewer — not sent to suppliers

1. **Dust Blue identity:** Which current order code supplies Urban Living / Metra Dust Blue, 24 × 48 in, Matte, for this project? The current product page states 1104437 while both linked factory and Elm catalogs print 1102472. Provide a written crosswalk or corrected data sheet, actual caliber, thickness and edge; identify whether the products are equivalent or revised. Do not assume supersession from the numbers.
2. **Sand identity and floor use:** Confirm 1104433 (24 × 48 Matte) and 1104859 (24 × 24 Matte) as supplied through the proposed dealer, with current edge, actual dimensions, exact interior level-bathroom floor application and lot. General DCOF evidence does not resolve a future shower-pan assembly.
3. **MSI contradictions and wet walls:** For NSORTAU2448 and NCORAVO2448-3D, identify the controlling current technical sheet and reconcile the visible PDF DCOF <0.42 with product-page >0.42. Confirm the exact matte/3D variants for residential tub/shower walls and any special installation/cleaning limits. Floor use remains excluded from these schemes until reconciled.
4. **Appearance and edges:** Supply multiple genuine faces at adequate resolution, the number of distinct faces, valid direction/rotation rules, actual surface texture/relief information, compatible trim/bullnose/miter options and minimum joints. A marketing-room photo or a V rating alone cannot close the native appearance gate.
5. **Commercial evidence:** After a design direction is selected, obtain a dated quantity/lot quotation, sample availability, lead time and delivery terms for Chicago. No procurement message, sample order or purchase has been sent by this worker.

## 5. Evidence files and reproduction limits

`evidence/download-receipts.json` records source URLs, byte counts and SHA-256 values. Original downloads are preserved; preview JPEGs are resized for inspection only. Product marketing photographs may include light, joints and perspective; these are not calibrated finish maps.

The r02 follow-up is recorded separately in `evidence/milestone-current-receipt.json`: the current manufacturer brochure was downloaded with HTTP 200, 11,578,538 bytes, 31 PDF pages. Crops `milestone-urban-living-current-p28-r0-c0.jpg` and `milestone-urban-living-current-p28-r0-c1.jpg` were visually inspected for rectified-series wording and exact codes. The [MSI TileTouch article, updated 30 April 2026](https://www.msisurfaces.com/blogs/post/2026/04/24/tiletouch-surface-technology-elevating-natural-stone-realism.aspx), additionally discusses shower use for some products; it does not provide an exact Cordova SKU approval and does not close either wall or floor hold.

### Higher-resolution current factory swatches

The exact product-page HTML exposed the following two genuine image URLs. Both downloaded with HTTP 200 and were visually inspected through 800px previews. Full originals are preserved at **2504 × 1252 pixels**, a nominal 2:1 tile-face aspect ratio. `factory-face-url-index.json` preserves page provenance, and `factory-swatch-receipts.json` records each asset hash. These improve source resolution for a labeled layout/color study; they are not a complete factory face set or relief maps.

| Asset | Observed current manufacturer URL | Limit |
| --- | --- | --- |
| `evidence/milestone-dust-blue-face04.jpg` | https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGDUSTBLUE24X4804.jpg | One visible gray-blue mineral face; exact supplied code still held. Do not infer four faces from the filename suffix. |
| `evidence/milestone-sand-face03.jpg` | https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGSAND24X4803.jpg | One visible warm beige mineral face. Do not infer three faces from the filename suffix or assume the 24 × 24 cut is a supplied factory face. |

The supplier's smaller vertical swatches and factory's horizontal images have different presentation and visible tonality. Do not mix them as a validated multi-face set or grade their color digitally to force a match. Confirm the current supplied sample and obtain genuine additional faces before closing the appearance gate.

Key document checksums:

| File | SHA-256 |
| --- | --- |
| `elm-metra-catalog.pdf` | `efc3b0886ccc075a9c4dc018ac67ce1df82ebd9e8441cc79fca6864a6cb49251` |
| `msi-soreno-commercial-board.pdf` | `c14bc2bc3345ff7f79bdc12f778278da86d8aa5014794b091d4adaf5c9cc011d` |
| `msi-cordova-commercial-board.pdf` | `d2963600ca87178a82cf79fa243f9158e6ea9047d5dc667517d8ff20b16380be` |
| `milestone-urban-living-current.pdf` | `81b641721698c1f2e2a8648dfd2d7f2a20586cfcfb85ff62112d7b8dbc9e3dfe` |

Page crops `msi-soreno-commercial-board-p02-r1-c1.jpg` and `msi-cordova-commercial-board-p02-r1-c1.jpg` show the conflicting DCOF entries. Elm catalog crops for pages 11, 28 and 29 preserve SKU and technical-table evidence. Download/inspection scripts and this evidence remain within the role folder. No manufacturer image has been altered to fabricate another product, and no room source or schedule has been edited.

