# North secondary baths — source and product register

**Revision 03A • retrieved/checked 22 November 2026 • revised design-development evidence**

Read alongside SCHEMES.md. Sources establish the stated facts only. Design interpretations are the author's judgments; unpublished application details, current stock, price and final approval remain open. Photographs are retained here for internal review with source attribution; no publication license is inferred.

## Native and live project evidence

**N1 — Authoritative native r01 evidence.** Source root: /3d-model-workflow/output/wieland_bathroom_continuation_20261122/native/. Read delivery/review/review-manifest.json, delivery/REVIEW_REPORT.md, delivery/verification/North-final-verification-r01.json, delivery/verification/North-final-r01-spatial.json, checks/room-geometry-inputs.json and review_r01/North-review-data.json. The source North saved-file SHA-256 is 76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d. Corrected r01 fixture data takes precedence over earlier viewer XYZ. Exact four inspected view paths and hashes are in NATIVE_BASELINE.md.

**N2 — Live finish schedule, read only.** [FINISH DATABASE — 1527 Wieland](https://app.smartsheet.com/sheets/vH9M9w3G2GPC4m2pmHPprqr8R4235pmqHJWhjJ31), sheet ID 8569278453206916, observed version 2127. The project mapping to 1529 is supplied by the task sources; preserve the actual sheet title. Filter: Unit Type Triplex; Room Type Bath 2 or Bath 3. All 51 matching rows returned, no sampling. Evidence: evidence/live_north_secondary_rows_v2127.json. Version was observed during this read session, not asserted as a before/after transaction lock.

| Existing scope | Row / stable row ID | Current description and exact source URL |
|---|---|---|
| Bath 2 enclosure | 353 / 3035984078372740 | [Tones Copper 2 x 20 Glossy](https://www.elmsurfaces.com/product/copper-tones), stacked |
| Bath 2 floor | 354 / 7539583705743236 | [Cortar Clay 12 x 24 Soft](https://www.elmsurfaces.com/product/cortar-clay) |
| Bath 2 niche | 355 / 8344502272130948 | [Tones Sandstone 2 x 20 Glossy](https://www.elmsurfaces.com/product/sandstone-tones) |
| Bath 3 enclosure | 357 / 6413683798900612 | [Tones Emerald 2 x 20 Glossy](https://www.elmsurfaces.com/product/emerald-tones); description says tub surround, contrary to observed walk-in |
| Bath 3 floor | 358 / 4161883985215364 | [Cortar Grey 12 x 24 Soft](https://www.elmsurfaces.com/product/cortar-grey) |
| Bath 3 niche allowance | 359 / 1026152877653892 | [Tones Sandstone 2 x 20 Glossy](https://www.elmsurfaces.com/product/sandstone-tones); 4.25 SF noted, native recess not verified |

These baseline links document the schedule; no unreviewed current manufacturer suitability is inferred from historical notes. September 3 price/lead-time entries remain historical and are not proposals' current cost data.

Bath 2 tub row 130 / 2332174965211012 lists Duravit 700332000000090, 59 x 29.5 inches. This differs from the native Waterworks-named 60 x 32-inch object. Bath 3 drain row 150 / 8488981737635716 expressly describes a walk-in shower, supporting the native point-drain interpretation. Lighting rows 267 / 1598063830957956 and 269 / 7227563365171076 retain Milan TLG604508 as base procurement fixtures despite historical TBD comments. Better/Best alternatives are not silently selected.

## R03 source and scope changes

Independent critic GATE2_REVIEW_R01.md and material specialist MATERIAL_CANDIDATE_QA.md were read. R03 withdraws Soreno, retains Cortar Clay/Grey room floors, adds Cozy Chalk as N2-A's quiet dry partner and Capri Oyster as N3-B's wall family. Earlier evidence remains preserved; withdrawal is not manufacturer-data reconciliation.

**N3 — Fresh read-only native surface and map audit.** See ../visualization/NATIVE_SURFACE_LAYERS.md and MAP_SOURCE_REVIEW.md. The shared primary-named shader contains actual local Cortar Clay (Bath 2) and Cortar Grey (Bath 3) layers. Masks and saved pitches are recorded in NATIVE_BASELINE.md; these masks are not actual face polygons. The audit finds no complete genuine face set among the currently packed tile bitmaps.

**N4 — Independent baseline material QA.** ../material_qa/MATERIAL_CANDIDATE_QA.md B04/B06 and the official [Cortar catalog](https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d0d31d3c0948dcbe3488bf_Cortar%20Catalog%20%281%29.pdf) distinguish Soft from Anti-Slip. Flat 12 x 24 nominal bodies are 298 x 598 x 9 mm, V2, with a 2 mm catalog joint minimum. Catalog SHA-256 independently reported: 5d4d52be200e5a25355448e7f281c9bf46720e54058b3811e3a802ae4c6b0129. Exact purchase codes, supplied caliber and assembly remain unconfirmed. The 600 x 300 mm body-plus-joint pitch differs from the saved 609.6 x 304.8 mm shader pitch. R03 retains the source assignments; it does not silently repair their module or certify the existing floors.

**N5 — R03A exact source faces.** ../visualization/ROOM_FACE_ROUTING.md and ../visualization/evidence/r01/finish-scope-targets.json identify Bath 2 niche/back/sill/head and actual dry planes. Offline selection from ../visualization/evidence/r01/North-room-face-probe.json establishes the six actual Bath 3 liner polygons. Their source hashes, original vertices and limits are preserved in evidence/R03A_SOURCE_FACES.json; R03A_MEASURED_ADDENDUM.md and CAPRI_SET_OUT_R03A.json record the derivation. No Blender job, source save or new geometry was performed by this worker.

## Candidate material products

### P1 — MSI Cordova Avorio, interior matte 24 x 48

- Exact marketed item **NCORAVO2448-3D**, nominal 24 x 48 matte color-body porcelain: https://www.msisurfaces.com/porcelain-cordova/avorio/
- Collection/joint guidance: https://www.msisurfaces.com/cordova.html — 1/8-inch joints; less than 33% stagger if offset; greater than 95% mortar coverage. The proposed layout is stacked.
- Official commercial board: https://cdn.msisurfaces.com/files/flyers/cordova-commercial-board.pdf. **Actual page 2 inspected:** rectified, 9.5 mm nominal, V3, PEI IV, DCOF <0.42.
- Separate official flyer: https://cdn.msisurfaces.com/files/flyers/cordova-porcelain-flyer.pdf. **Actual page 1 inspected:** rectified/glazed, 3/8-inch nominal, V3/PEI4; tile DCOF <0.39 versus paver >0.60.
- Current product page instead says DCOF >0.42. **Unresolved source/revision conflict; no floor/pan use proposed.** Do not infer a typo or transfer paver/R11 performance. Exact wet-wall and assembly confirmation remains required.
- Actual-size/caliber and measured TileTouch relief are unpublished in the inspected evidence. Standard tile, NCORAVO2448-3DR11 and LPAVNCORAVO2448-3D paver are distinct.
- Detail image: https://cdn.msisurfaces.com/images/porcelainceramic/cordova-avorio-porcelain.jpg
- Perspective image: https://cdn.msisurfaces.com/images/porcelainceramic/iso/cordova-avorio-porcelain-iso.jpg
- Edge image: https://cdn.msisurfaces.com/images/porcelainceramic/edge/cordova-avorio-porcelain-edge.jpg
- Actual detail/perspective review shows strong horizontal mineral figure and tactile fine texture. Both contain multiple tiles/joints; neither is a clean single face or calibrated face library. The downloaded edge asset remains supplementary, not a measured profile.
- Captures, hashes and rendered pages: evidence/r03_capture_receipts.json. Commercial PDF SHA-256 d2963600ca87178a82cf79fa243f9158e6ea9047d5dc667517d8ff20b16380be; flyer 9879f6b705ca91bd8ab3cdb70c27f45c9ddd304936fb120b7c12781a258c9aff.
- The commercial PDF's text extraction also contains reused Soreno material; the **visible Cordova page**, not stray extracted table text, controls the observations above. Its care text calls for regular cleaning/rinsing and no wax/sealer on the tile. Grout/adjacent-material compatibility remains to specify.

### P2 — MSI Soreno Ivory matte — WITHDRAWN FROM R03, retained historical evidence

- Product: https://www.msisurfaces.com/porcelain-soreno/ivory/
- Collection: https://www.msisurfaces.com/soreno.html
- Previously proposed formats/codes: **NSORIVO2424**, nominal 24 x 24 floor; **NSORIVO2448**, nominal 24 x 48 wall.
- Current product webpage reports color-body porcelain; matte; residential floor/wall; PEI 4; DCOF >0.42; low shade variation. These data conflict with the official static flyer below; they are not accepted as controlling exact-lot performance. A limestone appearance does not make it natural limestone.
- NSORIVO2X2 is listed but is **not selected** as a default shower-pan substitute.
- Actual swatch URL: https://cdn.msisurfaces.com/images/porcelainceramic/soreno-ivory-porcelain.jpg
- Visual inspection: warm ivory/cream fine mineral mottling. The source swatch includes a **2 x 2 arrangement of tiles and grout**, so it cannot be used as a single face or a seamless repeating texture.
- Open: actual gauge/work size/face count, current order availability and a product-specific wet barefoot shower-floor approval if used in the Bath 3 pan. Generic floor use and DCOF do not close that hold.
- Joint study: 1/8 inch, tonal ivory. Final grout product/color and assembly remain to be selected.

**P2-HOLD — contradictory official sources, independently located after prime audit.**

| Exact primary source | What it states | Disposition |
|---|---|---|
| https://www.msisurfaces.com/porcelain-soreno/ivory/ and https://www.msisurfaces.com/soreno.html | DCOF >0.42, PEI 4, Low shade variation, with NSORIVO2424/2448 listed | Genuine current website evidence, not permission to ignore the static sheet |
| https://cdn.msisurfaces.com/files/flyers/soreno-porcelain-flyer.pdf, page 2 | Interior porcelain matte DCOF <0.31; paver matte >0.42; PEI III; V4; rectified/glazed; interior formats 3/8 inch. The same table also gives 3/8 inch for pavers, another inconsistency with the separate 2 cm paver page | Critical source/revision/body identification conflict; do not transfer paver numbers to interior tile or release floor use |
| https://cdn.msisurfaces.com/files/fact-sheet/pc/soreno-dcof.pdf | Test 0320317, 06-25-2025; Soreno Collection / Ivory / Porcelain Tile; ANSI A326.3; individual 0.54/0.53/0.54, stated average 0.54 | Encouraging sample evidence, but no precise SKU, finish, gauge, format, lot or equivalence statement. Does not resolve the conflict or approve a shower pan |

**All former Soreno floors remain technically HOLD**, including the room floors outside the shower. R03 withdraws every Soreno surface and its pan concept; this closes its presence in these designs, not the source discrepancy. Wet-floor authorization requires manufacturer confirmation that identifies the supplied NSORIVO2424/2448 finish/revision/lot and supersedes or reconciles the conflicting flyer. The independent critic may review the palette as a concept; initial native wall studies retain the explicitly labeled baseline floor. Wall suitability and source-face variation are separate questions; neither V4 nor Low is silently chosen for rendering.

For MSI cleaning guidance, the official general porcelain installation/care sheet recommends water/soft sponge or a neutral-pH cleaner tested locally: https://cdn.msisurfaces.com/files/flyers/porcelain-installation-guide-porcelain-flyer.pdf. This does not repair the performance conflict or select a grout/sealer system.

### P3 — ELM Cozy Dove Natural Rectified

- Supplier product page: https://www.elmsurfaces.com/product/cozy-dove
- Collection: https://www.elmsurfaces.com/product-collection/cozy
- Current linked catalog: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d4d9f26a25c2ab98adf106_Cozy%20Catalog.pdf
- Catalog PDF page 24, printed pages 44–45: **05218**, Dove Nat/Ret, nominal 60 x 120 cm / 24 x 48, **9.5 mm nominal**. Same page separately identifies 60 x 60, 120 x 120 and 10 x 60 formats.
- Product page lists porcelain plaster appearance, Natural finish, floor/wall and wet-area use. Catalog identifies colored-body digitally decorated porcelain, Natural Rectified, V2; summary PDF page 29 gives R10, class B, DCOF >0.42, pendulum wet/dry >36 and P3.
- Catalog PDF page 31 suggests 2 mm joints for rectified products and matching joint colors. Proposed study uses 3 mm pending calibre/installer confirmation.
- Actual face: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba797d2bd87ed869f36451_05218_COZY_DOVE_NR_60x120.jpg
- Visual inspection: restrained cool grey clouding and a fine plaster-like surface; no ribs. One face image alone cannot demonstrate an entire non-repeating room.
- Open: supplier/factory code revision reconciliation, actual work size/gauge tolerances, stock/price, complete face set, wet-wall assembly and physical warm-floor pairing.

### P4 — ELM Cozy Sage Natural Rectified

- Supplier product page: https://www.elmsurfaces.com/product/cozy-sage
- Collection and current linked catalog: same P3 URLs.
- Catalog PDF page 25, printed pages 46–47: **05222**, Sage Nat/Ret, nominal 60 x 120 cm / 24 x 48, **9.5 mm nominal**.
- Current catalog summary identifies Natural Rectified, V2, R10/B, DCOF >0.42, pendulum wet/dry >36 and P3. Proposed use is wall tile; these tests are not a pan approval.
- Sage-specific older sheet: https://assets-global.website-files.com/6508c8490fee3dfe75080d5e/65ba74cb92ebbc08d1d185e9_ELM%20SPEC%20-%20COZY%20SAGE.pdf
- That sheet lists porcelain, Natural, wet areas/interior/exterior walls and floors; water absorption <=0.1%; DCOF >=0.50 with matte/honed and level-wet-space footnotes. It lists a 48 x 48 format absent from the current Sage catalog matrix. It also contains Iris U.S. boilerplate. Do not assume this establishes manufacturing origin or transfer its data indiscriminately.
- Actual face: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba7457ee7ce56a61bb1a1f_05222_COZY_SAGE_NR_60x120.jpg
- Visual inspection: subdued green-grey, finely clouded, visually matte/Natural. This is materially different from the existing glossy olive narrow-tile image and from the separate Cozy Green Glossy 3D item.
- Open: same code/lot/face-set issues as Dove. Clarify the catalog/spec discrepancy with ELM. Retain the less specific common DCOF >0.42 evidence for design comparison rather than presenting >=0.50 as the controlling current value.

### P5 — Piemme manufacturer cross-reference; equivalence not released

The ELM-hosted Cozy catalog includes Piemme installation and technical text. These independent manufacturer sources corroborate a Homey color/code relationship:

- Official download hub: https://www.ceramiche-piemme.com/download/
- Official older extract: https://www.ceramiche-piemme.com/wp-content/uploads/2023/09/Homey_Piemme_Generale_2023-1.pdf
- Official general catalog: https://www.ceramiche-piemme.com/wp-content/uploads/Piemme_Generale2024.pdf
- Currently linked extract observed in this research: https://www.ceramiche-piemme.com/wp-content/uploads/Homey_Piemme_Generale.pdf

The older manufacturer material lists **Homey Dove 05218**; the linked extract uses **Homey Chalk 05216A / Dove 05218A / Sage 05222A** for 60 x 120. The 60 x 60 Chalk code 05224 matches in the inspected ELM/current Piemme matrices, but that format is not selected in R03. This supports manufacturer-lineage investigation but does not prove today's ELM stock, labels or exact current codes are interchangeable. ELM must confirm what would actually be supplied. Proposals retain the ELM catalog identities and flag that confirmation as a procurement hold.

**Actual body-size limit.** The primary Homey technical sheet gives dimensional tolerances for rectified products and refers nominal formats to the catalog; it does not publish the supplied work size: https://www.ceramiche-piemme.com/wp-content/uploads/2023/09/HOMEY_DATA-SHEET_REV-24-08-2022.pdf. Do not turn nominal 600 x 1200 mm into an asserted tile body. Obtain exact current ELM/Piemme revision, measured lot and installer joints before numeric setout.

### P6 — Rejected or nonselected references

- [Cozy Cotto](https://www.elmsurfaces.com/product/cozy-cotto): actual product face reviewed; its stronger terracotta hue would repeat too much of Bath 2's current orange emphasis. Rejected on design judgment, not a reported product defect.
- [Soreno Taupe](https://www.msisurfaces.com/porcelain-soreno/taupe/): verified alternative family color, not selected; adding it would increase the palette without a clear compositional gain.
- No limestone slab, resin plaster, microcement, fluted wet cladding, R11 paver or 2 x 2 mosaic is silently substituted for the four named proposals.

### P7 — ELM Cozy Chalk Natural Rectified, N2-A continuous controls/vanity wall

- Exact supplier page: https://www.elmsurfaces.com/product/cozy-chalk
- Same official Cozy catalog as P3/P4; nominal 24 x 48 / 60 x 120, **05216**, Natural Rectified, 9.5 mm. Current manufacturer-related 05216A remains a supplied-revision hold.
- Supplier lists wall/wet-area applications; R03A uses Chalk on the complete continuous controls/vanity plane, including the wet controls face. Exact wet-wall assembly remains unconfirmed. Family technical matrix and 2 mm suggested joint are documented under P3; study joint is 3 mm.
- Actual current supplier face: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba762f6e3aff1228086a1b_05216_COZY_CHALK_NR_60x120.jpg
- Image actually inspected: pale cream/chalk, softly mottled plaster appearance without Cordova's directional veins. It is a single color/format reference, not a full manufactured face set or calibrated sample.
- Work size, exact supplied code, genuine faces, physical pairing and finish-plane assembly remain open. No use of the smaller 05224 format as an unstated substitute.

### P8 — Capri Oyster matte, N3-B wall alternative

- Official retailer/marketed-brand page: https://www.flooranddecor.com/porcelain-tile/capri-oyster-matte-porcelain-tile-101487718.html
- **Vetta Elements with NatureMatch / 101487718**; factory identity unconfirmed. Published actual 23.58 x 47.28 inches, 8 mm; matte rectified color-body porcelain, limestone look. Exact supplied caliber still needs verification.
- Page explicitly lists shower walls and floors, bathroom floor, DCOF >=0.42 and absorption <0.5%. R03 selects wall use only; no pan assembly follows from that listing.
- Suggested joints include 1/16, 1/8 and 3/16 inch; study uses 1/8. Tile presealing is not required; grout care is separate.
- Display: https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_display?fmt=auto&qlt=85
- Detail: https://i8.amplience.net/i/flooranddecor/101487718_2?fmt=auto&qlt=85
- Both actual images inspected. Display is a laid arrangement with baked joints; detail is one pale finely mottled face on white. Neither establishes full variation, measurable relief or a licensed seamless atlas.
- Current page used a default non-Chicago market. No price, stock or delivery promise is transferred. Face count/V classification, full care/assembly and current lot remain open.

## Technical application sources

**T1 — Floor suitability is more than one friction number.** American Olean, https://www.americanolean.com/our-mission/industry-standards. Its industry guidance distinguishes generic wet-level floor performance from specific shower floors and identifies size, slope/drainage and expected conditions as part of selection. Use this as a caution about test interpretation, not an approval of MSI or ELM tile. Bath 3's point-drain pan remains held.

**T2 — Exposed edge protection.** Schluter JOLLY, https://www.schluter.com/schluter-us/en_US/Profiles/For-Walls/Edging-%26-Outside-Wall-Corners/Schluter%C2%AE-JOLLY/p/JOLLY. Manufacturer identifies a wall-edge/outside-corner protection profile with multiple finishes and heights. This supports a real buildable edge family. Exact height, metal/finish compatibility, corner components and installation assembly remain to be specified; no generic JOLLY code is claimed as selected.

**T3 — Joint/movement/setting guidance.** P1 collection page and the P3/P4 official PDFs supply the product-specific starting points recorded above. Final mortar, waterproofing and flexible-joint design require their own coordinated assembly. No plan dimension or source photo establishes a constructed water-management system.

## Built photographs used for design reasoning

### B1 — John Pawson, Life House

- Architect: https://www.johnpawson.com/works/life-house/
- Building operator: https://www.living-architecture.co.uk/the-houses/life-house/overview/
- Location: Llanbister, Wales. Architect dates project 2011–2016. Building operator describes three bedrooms with en-suite bath/shower facilities.
- Photo credit: Gilbert McCarragher, per architect source.
- Actual inspected bathroom image: https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_16b.jpg — tub contained by broad pale mineral planes under a large window.
- Actual inspected bathroom image: https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_17.jpg — compact washbasin, wall recess and subdued material relationships.
- Internal review copies: evidence/life_house_16b_review.jpg and evidence/life_house_17_review.jpg.
- Interpretation: unify each small room through controlled contrast and architectural openings. Do not claim photographed surfaces are the specified porcelain products.

### B2 — Norm Architects, Sandbjerg Residence

- Architect: https://normcph.com/project/sandbjerg-residence/
- Location/year: Denmark, 2019. Photographer: Jonas Bjerre-Poulsen, per architect.
- Actual inspected bathroom image: https://normcph.com/wp-content/uploads/2024/02/Sandbjerg_Residence_43_low-1.jpg — broad dark mineral wall/floor planes, visible joints, wood vanity and white tub.
- Companion tub/light image: https://normcph.com/wp-content/uploads/2024/02/Sandbjerg_Residence_53_low-1.jpg
- Internal copies: evidence/sandbjerg_43_review.jpg and evidence/sandbjerg_53_review.jpg.
- Interpretation: a white basin/tub and expressive timber can be enough foreground against a disciplined tile field. Larger suite context; no claim that its plan matches either Wieland room.

### B3 — Floisand Studio, Magnolia

- Architect: https://www.floisandstudio.com/residential/magnolia
- Seattle/Magnolia, built 2026; primary ensuite remodel. Dyna Builders. Photographer: Benjamin Benschneider.
- Actual vanity image: https://images.squarespace-cdn.com/content/v1/634efb809fd81d187fb6e9fa/1790117253203-P323LXFHGCO4HUCIGT8J/b_Magnolia_Bath_2.jpg
- Actual overall/tub image: https://images.squarespace-cdn.com/content/v1/634efb809fd81d187fb6e9fa/1790117169182-MYYAK0P76AF1SMXN05EG/d_Magnolia_Bath_4%25281%2529.jpg
- Internal copies: evidence/magnolia_bath_2_review.jpg and evidence/magnolia_bath_4_review.jpg.
- Source describes walnut, natural stone, vertical mosaic and large porcelain, with deliberate horizontal datum alignment and tub/vanity continuity.
- Interpretation: carry an architectural finish between zones and align joints to real geometry. Do not repeat its vertical mosaic or replace Wieland's retained cabinetry.

### B4 — Nancy Iraggi, Santa Monica Art House guest bath

- Designer: https://www.nkidesign.com/santa-monica-art-house
- Santa Monica, California, 2025; guest-bath remodel. Photographer not identified on the inspected project page; credit the design source rather than inventing a photographer.
- Actual vanity image: https://static.wixstatic.com/media/901240_d49d46008b9a4b17a1ca4bbdd91ecada~mv2.jpg
- Actual shower image: https://static.wixstatic.com/media/901240_f1af0cb59b50483e8e6caae3179d0fe6~mv2.png
- Internal copies: evidence/nki_guest_vanity_review.jpg and evidence/nki_guest_shower_review.jpg.
- Source identifies large blue-veined porcelain, maple and integrated lighting. Images show the material relationship between vanity, shower and a real niche.
- Interpretation: a guest bathroom can have a strong identity through two coordinated materials and continuous planes. Do not import its blue veining, new lighting system or unverified wet-wall wood construction.

## Visual-source exclusions and retrieval record

The initial Archipelago House image numbered 44 proved to be a window-seat detail, not a bathroom, after actual viewing. Images 56/66 were living spaces. They are excluded from the bathroom precedent count despite the misleading working filename archipelago_bath_44. Life House 13/14b/15/18 and Sandbjerg 50 are also not used as bathroom photographs. Preserved downloads are evidence of the research path, not endorsed reference views.

The Studio McW Aperture House page could be read by the web service but direct public HTML retrieval returned HTTP 403. No access control was bypassed and no unseen bathroom photograph was cited.

The web service failed to open the shared Cozy PDF and two Wix transformed image URLs. Ordinary direct retrieval of their publicly listed PDF/original image assets succeeded. This does not imply an authenticated or restricted source was accessed. Receipt paths and byte hashes are in evidence/reference_receipts.json; the Cozy PDFs, extracted text and selected page renders are retained under evidence/.

**Unresolved release evidence:** supplier code equivalence and current lot; full manufacturer face sets; samples/grout pairing; actual gauge/work size; Bath 2 tub/niche/low-wall trim limits; Bath 3 pan and dry-fixture interfaces; finished face boundaries beyond the now-verified shader masks; native candidate appearance; R03 critic/QA; external Deep Research report/disposition; prime signoff. Deep Research is STARTED / PENDING REPORT under the latest prime instruction; earlier unavailable status is historical.
