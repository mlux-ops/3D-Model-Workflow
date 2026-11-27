# Candidate source-image review — preparatory evidence

2026-11-22 · worker-11 · source capture r01. **All native appearance changes remain held.** This review classifies public source images already inspected; it does not accept a scheme, certify a product application or approve a final material.

Current scope is governed by [REVISION_RECONCILIATION_R02.md](REVISION_RECONCILIATION_R02.md). This capture set preserves earlier submitted-product evidence; Soreno has since been withdrawn from the active revisions. Presence of an asset in this folder is not a current selection or permission to use it.

## Result relevant to integration

All 12 selected official product pages and all 15 selected public images were captured successfully. The original image bytes are preserved in source_candidates/r01/originals; image_capture.json records the exact observed page and image URLs, HTTP result, dimensions, byte count and SHA-256. Each image was visually inspected, including the three images whose first large batch failed by transport. image_metadata_review.json independently reread and matched every captured hash. No map or native appearance was generated.

The useful new evidence is a separate Sand 24x24 square face, format-specific Soreno 24x48 layout graphics, and high-resolution Cozy Sage/Dove rectangular images. None is a verified complete manufacturer face pack. The additional Bone and Espresso photographs do not increase the usable clean-face count. These distinctions must remain explicit in any producer revision or product-QA disposition.

No linked ZIP/SBSAR/BLEND/OBJ/MTL face/material archive was observed in the 12 captured product pages. This limited inspection does not establish that the manufacturer has no other public or request-only assets. Do not count responsive image sizes, other colors, rotations, filename suffixes or installed-room photographs as distinct faces of one supplied SKU.

## Visual disposition

| Capture ID | Source evidence | Integration limit |
| --- | --- | --- |
| milestone_sand_2448_face03 | One clean rectangular product-face image | 2504x1252; no visible border or grout. One observed face, not a face pack; filename 03 does not establish three available faces. |
| milestone_sand_2424_face09 | One clean square product-face image | 1252x1252, separate from the 24x48 URL. This is useful format-specific evidence for the proposed Sand square floor. Filename 09 does not establish nine faces; use, calibre and repeat QA remain open. |
| milestone_dustblue_2448_face04 | One clean rectangular product-face image | 2504x1252. Exact product-page SKU is 1104437; the separately reported 1102472 brochure conflict still needs product QA. One observed face only. |
| msi_soreno_ivory_2448_reference | Installed-layout graphic with grout | 805x805, three staggered rows containing full and partial rectangles. Each full rectangle occupies only roughly 535x267 pixels. It is not a clean single face or a proven set of distinct faces; do not map the entire board onto one 24x48 body. |
| msi_soreno_taupe_2448_reference | Installed-layout graphic with grout | 805x805, same format limitations as Ivory. Provides a format-specific appearance reference, not calibrated albedo, relief or a non-repeating face pack. |
| elm_cortar_clay_square | One square swatch | 1701x1701; observed filename identifies CUIT_CLAY_60X60. Physical coverage and identity need confirmation before a 598x1198 body is represented. Do not stretch square marks into a rectangular tile. |
| elm_cortar_bone_square | One square swatch | 1701x1701; observed filename identifies CUIT_BONE_60X60. Same physical-coverage limit as Clay; source filename P45 is not an available-face count. |
| elm_cortar_bone_additional | Installed slab/edge photograph | 1682x1783. Perspective, surrounding wall, trim and lighting are visible. This is a useful edge/finish reference, not an additional clean tile face. |
| elm_bone_reed_crop | Wide relief fragment | 2560x900, approximately 2.844:1 instead of the proposed body's approximately 2.003:1. It shows repeated grooves but no complete tile boundary, certified pitch or depth. Do not stretch it across the whole body or infer millimetre relief from luminance. |
| elm_cozy_sage_05222 | One clean rectangular product-face image | 4724x2362, filename 05222_COZY_SAGE_NR_60x120. Source-face resolution is stronger than the small prior swatches; the 05222 versus 05222A identity conflict and complete face set remain unresolved. |
| elm_cozy_dove_05218 | One clean rectangular product-face image | 4724x2362, filename 05218_COZY_DOVE_NR_60x120, linked among the Sage page's available colors. It is Dove evidence, not a second Sage face. Resolve 05218 versus 05218A and full-face variation separately. |
| elm_espresso_swatch | One clean rectangular swatch | 600x1200. A single generic family image; exact SKU/calibre linkage and authentic additional faces remain open. Low resolution for close native review is a concern, not a measured render failure. |
| elm_espresso_additional2 | Furnished installation photograph | 2146x1397. Multiple floor colors, perspective, grout, chairs, tables and shadows. Not an additional Espresso-only clean face. |
| elm_espresso_additional1 | Furnished installation photograph | 1925x1557. Cafe with lit surfaces and furniture occluding floor tiles. Not a clean face or a calibrated material map. |
| porcelanosa_caliza_100280172 | Product slab image on gray canvas | 1920x1440 canvas with the tile occupying roughly 1630x810 pixels, including a shadowed edge. Exact 100280172 URL helps identity, but canvas dimensions are not tile-face resolution; full-face pack and physical stack-up remain held. |

## Image interpretation and reproducibility

All 15 files are RGB JPEGs and report EXIF orientation 1. Six contain an ICC profile; profile presence alone does not establish a color-managed capture or calibrated albedo. The receipts distinguish encoded pixel dimensions from the image area occupied by an actual tile. Nominal size names and image aspect ratio do not replace supplied body/calibre dimensions.

The two Soreno graphics show similar motifs in upper and lower rows. A bounded raw-pixel comparison found nonzero best RGB errors of approximately 11.94 and 12.95 on a 0–255 scale, at vertical offsets of 535 and 536 pixels. That limited probe does not establish pixel-identical faces, a complete distinct-face count or a repeat-free installation. The safe conclusion is unchanged: these are composite layout references with baked joints, not approved clean tile maps.

Capture chain: scripts/inventory_candidate_assets.py → source_candidates/r01/asset_inventory.json and pages/*.html; scripts/capture_candidate_images.py → image_capture.json and originals/*.jpg; scripts/inspect_candidate_images.py → image_metadata_review.json. Every write is in this worker's folder. Existing receipts are intentionally not overwritten; a future retrieval must use a new revision directory and retain its own script/hash. The repeated-image probe did not save crops or create a new face.

## Qualified source-lineage lead for material QA

The ELM Clay and Bone public image filenames contain CUIT and 60X60. The official Livingceramics Cuit page has corresponding color names and Reed/Ribbed product families, and identifies displayed swatches as representative fragments. This is a source-lineage lead, not confirmation that an ELM order code is the same supplied Livingceramics product. Product QA must establish that crosswalk before upstream physical/use data can be applied to an ELM candidate.

Official lead: https://livingceramics.com/en/productos/cuit-3/ ; official downloads entry: https://livingceramics.com/en/downloads/ . These pages were inspected during research; no request form was submitted. Ask through prime's approved process for full per-face images, exact supplied body/finish/SKU, relief pitch/depth/section and permission for the proposed wet/dry application. Do not invent or synthesize a missing face/profile.

## Gate consequences

1. Keep all candidate material applications at HOLD pending exact accepted room/scheme/revision, independent critic Gate 2, candidate-specific QA and prime authorization.
2. Treat clean single-face images as candidate source evidence only. A whole-room non-repeating result still requires an authentic accepted face set and the prescribed visual tests; no rotation, tinting, cloning or upscaling may be represented as additional manufacturer faces.
3. Keep compound host masks, original geometry/UVs, 85 fixture assemblies, 407 fixture references and all camera/lighting locks unchanged. Source acquisition is not authorization to map or save a derivative.
4. Receive the pending external Deep Research result and record each relevant disposition before final signoff. This source review does not substitute for that report.

## Exact source register

Each entry retains the page on which the image was actually observed; a color linked from a family/other-color page is not mislabeled as that page's primary color.

### milestone_sand_2448_face03

- Observed page: https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand
- Exact image: https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGSAND24X4803.jpg?v=1727085622&width=2504
- Local exact bytes: [milestone_sand_2448_face03.jpg](source_candidates/r01/originals/milestone_sand_2448_face03.jpg)
- Encoded pixels: 2504 x 1252; bytes: 441428; SHA-256: `563a389f3b36257c7dcaa2459ae0c5cb3d514f724db2907c2b779235fcf0637c`.

### milestone_sand_2424_face09

- Observed page: https://www.milestonetiles.com/products/urban-living-24x24-matte-porcelain-tile-in-sand
- Exact image: https://www.milestonetiles.com/cdn/shop/files/MILE_stone_UrbanLiving_Sand_24x24_09.jpg?v=1727085584&width=1252
- Local exact bytes: [milestone_sand_2424_face09.jpg](source_candidates/r01/originals/milestone_sand_2424_face09.jpg)
- Encoded pixels: 1252 x 1252; bytes: 218062; SHA-256: `3ed186f61639fbde001a97d91de12dbbc06fbd19e99f95229ef2728cbb046c34`.

### milestone_dustblue_2448_face04

- Observed page: https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-dust-blue
- Exact image: https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGDUSTBLUE24X4804.jpg?v=1727083883&width=2504
- Local exact bytes: [milestone_dustblue_2448_face04.jpg](source_candidates/r01/originals/milestone_dustblue_2448_face04.jpg)
- Encoded pixels: 2504 x 1252; bytes: 676632; SHA-256: `3547e059972b4cbe9d1dad43bc7cfaa1e5a5ab2c0cf6024a7776ba6111846d97`.

### msi_soreno_ivory_2448_reference

- Observed page: https://www.msisurfaces.com/porcelain-soreno/ivory/
- Exact image: https://cdn.msisurfaces.com/images/porcelainceramic/soreno-ivory-porcelain-24x48.jpg
- Local exact bytes: [msi_soreno_ivory_2448_reference.jpg](source_candidates/r01/originals/msi_soreno_ivory_2448_reference.jpg)
- Encoded pixels: 805 x 805; bytes: 133811; SHA-256: `9e2789781f3f13733668565483f51aca74f91bc700d590459862b6a1afe79c08`.

### msi_soreno_taupe_2448_reference

- Observed page: https://www.msisurfaces.com/porcelain-soreno/taupe/
- Exact image: https://cdn.msisurfaces.com/images/porcelainceramic/soreno-taupe-porcelain-24x48.jpg
- Local exact bytes: [msi_soreno_taupe_2448_reference.jpg](source_candidates/r01/originals/msi_soreno_taupe_2448_reference.jpg)
- Encoded pixels: 805 x 805; bytes: 142968; SHA-256: `7fa105e36e74c57f27b00340844bb27e987198258233e3897ed3ad1da58f9a06`.

### elm_cortar_clay_square

- Observed page: https://www.elmsurfaces.com/product/bone-reed-cortar
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6658985c9e1b3e8a3f7c7c26_CUIT_CLAY_60X60_P48_%2072PP.jpg
- Local exact bytes: [elm_cortar_clay_square.jpg](source_candidates/r01/originals/elm_cortar_clay_square.jpg)
- Encoded pixels: 1701 x 1701; bytes: 3576318; SHA-256: `3c7ed91292073ffdfa677c45b8fcfeb95eaa4276e0ac1ce45a29ef063faa0d77`.

### elm_cortar_bone_square

- Observed page: https://www.elmsurfaces.com/product/bone-reed-cortar
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665897fced54da0f5d7a66cf_CUIT_BONE_60X60_P45_%2072PP.jpg
- Local exact bytes: [elm_cortar_bone_square.jpg](source_candidates/r01/originals/elm_cortar_bone_square.jpg)
- Encoded pixels: 1701 x 1701; bytes: 3781604; SHA-256: `4906b816519e2247b8001467e420995169ab888e961f95b0ac63de9da55ea868`.

### elm_cortar_bone_additional

- Observed page: https://www.elmsurfaces.com/product/cortar-bone
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67a65cdcd1f746f987b20f0a_cortar-bone.jpg
- Local exact bytes: [elm_cortar_bone_additional.jpg](source_candidates/r01/originals/elm_cortar_bone_additional.jpg)
- Encoded pixels: 1682 x 1783; bytes: 1077252; SHA-256: `64df26500f5947944c01ad7ac2a856bd9697b030be0bc9b3d8a06bb9b4f29f4e`.

### elm_bone_reed_crop

- Observed page: https://www.elmsurfaces.com/product/bone-reed-cortar
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665f59519272c80ac644fc37_Cortar%20Bone%20Reed.jpg
- Local exact bytes: [elm_bone_reed_crop.jpg](source_candidates/r01/originals/elm_bone_reed_crop.jpg)
- Encoded pixels: 2560 x 900; bytes: 541214; SHA-256: `ff5524cd56bc4a90824423942a263548300ee403e2fc745c8ec01169aeac6cca`.

### elm_cozy_sage_05222

- Observed page: https://www.elmsurfaces.com/product/cozy-sage
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba7457ee7ce56a61bb1a1f_05222_COZY_SAGE_NR_60x120.jpg
- Local exact bytes: [elm_cozy_sage_05222.jpg](source_candidates/r01/originals/elm_cozy_sage_05222.jpg)
- Encoded pixels: 4724 x 2362; bytes: 2025431; SHA-256: `22a62893789291a80c4f0facd6ab340513e63e24ffd6dcddb5727c4fc2650fdb`.

### elm_cozy_dove_05218

- Observed page: https://www.elmsurfaces.com/product/cozy-sage
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba797d2bd87ed869f36451_05218_COZY_DOVE_NR_60x120.jpg
- Local exact bytes: [elm_cozy_dove_05218.jpg](source_candidates/r01/originals/elm_cozy_dove_05218.jpg)
- Encoded pixels: 4724 x 2362; bytes: 1905625; SHA-256: `0ed61e21a06c59963b0ae147dfb708dff2eb9fe76170dd8905b34ae5330546a5`.

### elm_espresso_swatch

- Observed page: https://www.elmsurfaces.com/product/espresso
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe75083158_elm-porcelain-tile-plaster-2.0-espresso.jpg
- Local exact bytes: [elm_espresso_swatch.jpg](source_candidates/r01/originals/elm_espresso_swatch.jpg)
- Encoded pixels: 600 x 1200; bytes: 179922; SHA-256: `2a33413d1525d012c0b2d18c2941336a40bd5bbd86220820bb3cc3863ee3180f`.

### elm_espresso_additional2

- Observed page: https://www.elmsurfaces.com/product/espresso
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67b0f75a5478f311b2304d2b_plaster-espresso2.jpg
- Local exact bytes: [elm_espresso_additional2.jpg](source_candidates/r01/originals/elm_espresso_additional2.jpg)
- Encoded pixels: 2146 x 1397; bytes: 835478; SHA-256: `3466eeb59ec2a3f2ebca3b55d3bc664765e8114aab1390b751b2714ad0e6ffe3`.

### elm_espresso_additional1

- Observed page: https://www.elmsurfaces.com/product/espresso
- Exact image: https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67b0f75b9fa12985d15ba044_plaster-espresso.jpg
- Local exact bytes: [elm_espresso_additional1.jpg](source_candidates/r01/originals/elm_espresso_additional1.jpg)
- Encoded pixels: 1925 x 1557; bytes: 1143340; SHA-256: `d1a1b286c0e68524c3b22c2640b2b6a670cdd76fb3745bd3224495040eaa5a5e`.

### porcelanosa_caliza_100280172

- Observed page: https://store.porcelanosa.com/us/bottega-caliza-23x47
- Exact image: https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100280172_T_1.jpg
- Local exact bytes: [porcelanosa_caliza_100280172.jpg](source_candidates/r01/originals/porcelanosa_caliza_100280172.jpg)
- Encoded pixels: 1920 x 1440; bytes: 237762; SHA-256: `e32a7c021b42b6b2cd257597b037176a25b3ab8db4cb2181543f193f4894621f`.
