# DIAG01 replacement native integrator — nonrelease handoff

**2026-11-22 America/Chicago · worker-20 · GPT-6 Extra High**

**Disposition: 3/3 versioned derivatives saved and reopened; 6/6 bounded diagnostic views rendered, permanently labeled and visually inspected. NO DESIGN, MATERIAL, CONSTRUCTION OR OWNER PASS. Independent reviewer gates remain open.**

## Review entrypoint

The valid **three-column, two-camera comparison is version v002**:

`renders/DIAG01/LABELED_NONRELEASE/N3-DIAG01-THREE-COLUMN-TWO-VIEW-NONRELEASE-COMPARISON-v002.png`

SHA-256 `4666da0200284c16a8ebc7f3611c0c9438cf6f6ac8e20f1bdbc7f1602021c8be`.

Six individually labeled and auditable 800 × 600 PNGs are in `renders/DIAG01/LABELED_NONRELEASE/`; their per-image SHA-256, original raw render SHA, archived camera/fill SHA and settings are in `evidence/DIAG01/DIAG01_LABELED_IMAGES_AND_COMPARISON_RECEIPT.json`. The presentation-only first comparison v001 had footer overlap; preserved as failed layout evidence and superseded by `evidence/DIAG01/DIAG01_COMPARISON_V002_LAYOUT_FIX_RECEIPT.json`. Do not circulate raw, unannotated frames from `RAW_NOT_FOR_REVIEW`.

## Native source and derivative hashes

| Artifact | SHA-256 |
| --- | --- |
| Immutable North r01, before and after | `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d` |
| Immutable South r01, before and after | `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864` |
| `derivatives/DIAG01/Wieland-North-N3-CURRENT-EmeraldWet3Planes-FLAT_COLOR-NONRELEASE-DIAG01-v001.blend` | `ebdf831fa861d26eca92765fcc09132859d6f252e560bfe148f4bd0d34505977` |
| `derivatives/DIAG01/Wieland-North-N3-R04A-SageWet3Planes-FLAT_COLOR-NONRELEASE-DIAG01-v001.blend` | `fec74e93733c79a6828a183f16d8aa1e08169ace87ef0f613b0837158c10d1e8` |
| `derivatives/DIAG01/Wieland-North-N3-R04B-CapriWet3Planes-FLAT_COLOR-NONRELEASE-DIAG01-v001.blend` | `51d30c97cb8b7238f4072b751177cdb3f1fe2a89c0c8650191d2f6c5a92c945a` |

## Exact changed scope and frozen scene

Three separate native forks were opened directly from the same immutable North r01, one per photo-color median: Emerald `#3F4122`, Sage `#657B6E`, and Capri corrected clean-ROI v2 `#EAE5E2`. Each adds one isolated uniform opaque Diffuse BSDF and changes only object-level effective material bindings of the **existing single shower mesh** at slot 4/west polygons 404,405; slot 3/back polygons 406,407; and slot 5/east polygons 708,709. The six original triangular polygons, vertices, UVs and underlying source material datablocks survive unchanged. All three shaders have identical two-node output/diffuse network, neutral zero-roughness diffuse response, and common piecewise sRGB-to-scene-linear conversion. No tile bitmap, grout, relief, physical thickness, pan or floor modification was made.

**Fresh separate Blender 5.3 readback of each saved derivative** compared against frozen original source records and passed: 5,059 exact source scene object names/states/transforms; 5,068 `bpy.data.objects` including the same nine original unlinked tree datablocks; 49 original native cameras and their matrices/RNA; 141 original lights; 46 fixture assemblies and >=210 referenced fixture objects; unchanged 28-view selected manifest and six historical runtime r02 override definitions; all original 247 packed image hashes; geometric/UV/curve source fingerprint `1ba570d3c5a57c14f99f087965ab2fec7c68dab21e12302837e97dc90d4e1be3`; and protected original material/node/world fingerprint `cb3852a42f0727000205ceebc47b4dda65574c468acc221c4001ac0655e8940e`. The existing source glass slot2 was correctly preserved as its original OBJECT-linked softened-reflection clear-glass appearance. All records are separately saved as `evidence/DIAG01/DIAG01_{EMERALD,SAGE,CAPRI}_{BUILD_RECEIPT,READBACK}.json`.

Six original-view stills were rendered sequentially in isolated Blender 5.3 background processes with one RTX 4080 OptiX GPU, 800 × 600 pixels, fixed 32 Cycles samples, seed 0, no adaptive sampling or time limit, OptiX denoiser, identical source world/141 original lights, AgX Medium High Contrast and source exposure approximately −0.34. Temporary cameras and 10W/0.36m disk fill were rebuilt from the original archived **full camera-and-fill matrices**, including the exact North Bath3 shower view and the distinct historical r02 vanity override. The original 49 saved cameras were never changed. Temporary render objects were removed and the saved model SHA verified unchanged after each pair; no derivative was resaved during rendering. Render pair receipts: `evidence/DIAG01/DIAG01_{EMERALD,SAGE,CAPRI}_RENDER_RECEIPT.json`.

## Optical interpretation and release restrictions

The same fixed shower view supports only a limited, **uncalibrated wet-wall color-mass contrast**: dark olive Emerald, muted green Sage, pale Capri. No proposed tile joints, motifs or product body graphics are visible. The original r02 vanity view largely shows the same retained white sink, wood casework and painted walls under all states and cannot establish wet enclosure versus dry-vanity composition. **WHOLE-ROOM WET/DRY INTEGRATION INCONCLUSIVE — NO VALIDATED COMMON ROOM VIEW.** A common view and supplemental camera were expressly outside DIAG01.

The original Capri retail collage contained photographed grout and the older contaminated ROI assertion was explicitly vetoed. Only the independently reviewed **three new joint-free v2 interior photo rectangles** support the provisional color median; original product color calibration, actual manufacturer face packs/lot, reflectance, grout layout, water and wet assembly suitability, edge/trim, fixture interfaces and procurement remain unresolved. All 18 design schemes were still REVISE/0 PASS at the authorization stage. This output is a **NONRELEASE schematic color diagram**, not source-authentic tile photorealism or a finish selection.

The prime must inspect the actual version-v002 sheet and individual labeled PNGs and route saved native readback to an **independent native reviewer**, and the actual images to the **independent xhigh luxury critic and source-fidelity reviewer**. No self-scored Gate 2/3/4/5 acceptance. Neither Revit, Smartsheet, original r01 nor procurement was modified; existing user's Blender UI PID20288 was never touched.

## Recorded errors and audited correction

The first read-only native build attempt caught an original glass slot2 OBJECT-versus-DATA ownership assumption; it was corrected using a separate source slot inventory before saving a derivative. The first Emerald fresh native reopen exposed a validator access error for an image-packed-file wrapper; the corrected readback passed against all 247 packed original image hashes. The first assembled comparison sheet had a presentation footer overlap; version v002 corrects it without changing any of the six labeled frames. All three errors and recovery are logged append-only in `/3d-model-workflow/PROJECT_MEMORY.md`; previous failure receipts and comparison v001 are retained for audit. No retry was used to overwrite a saved model or receipt.
