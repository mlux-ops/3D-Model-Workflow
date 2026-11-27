# Tile A/B native implementation plan — visualization integration

**2026-11-22 · worker-11 · revision 01 · DRAFT FOR GATE 2 / PRIME REVIEW.** This document is a non-mutating implementation plan. No appearance variant has been authorized or created. No owner selection, technical product approval, or final delivery is claimed.

## Authority and writing boundary

Read TASK_BRIEF.md, SOURCE_INDEX.md, REVIEW_GATES.md, project AGENTS.md, WORKFLOW.md and relevant PROJECT_MEMORY entries. Apply the 3d-model-workflow skill's physical scale, source fidelity, repeat, relief and native evidence requirements. All new files and native derivatives remain below this agents/visualization folder. Source models, r01 release, other workers' files, Revit and Smartsheet are read-only. Prime records central memory entries and handles overarching release decisions.

Native changes require a written independent critic Gate 2 decision for the exact room/scheme/revision, written product QA and explicit prime acceptance. Prime accepted this plan as PREPARATORY ONLY and reiterated the read-only native boundary. Material QA must identify unresolved product facts and block any unsupported wet/floor application. External Deep Research may be pending during controlled development, but must be dispositioned before final signoff. No worker finish or session_finish is authorized at this stage.

The first complete independent candidate review has now been read: 17 REVISE, North main Powder B REJECT composition, 0 PASS. [GATE2_DISPOSITION.md](GATE2_DISPOSITION.md) records this integrator's response. The appearance hold remains in force.

[CANDIDATE_ASSET_REVIEW.md](CANDIDATE_ASSET_REVIEW.md) adds read-only inspection of 12 official product pages and 15 captured source images. Exact bytes, hashes and source URLs are retained. A new format-specific image or higher pixel count does not resolve candidate identity/use conflicts, a missing genuine face set, relief data or Gate 2 approval.

[REVISION_RECONCILIATION_R02.md](REVISION_RECONCILIATION_R02.md) records the later active author proposals, the revised 8-REVISE/0-PASS critic review, and the exact older author versions covered by material QA. It supersedes the first proposed-product matrix and separates completed source geometry evidence from remaining visibility, mounting and physical-assembly requests. No rejected/withdrawn candidate's score or source is transferred to its replacement.

## Verified starting inventory

2026-11-22 file hashing independently matched both released r01 models to delivery/verification/SUMMARY.json. All 28 selected gallery-image hashes also matched review-manifest.json. Fresh sequential native audits of byte-identical task copies now independently match every original object state, geometry/UV/curve fingerprint and shader graph fingerprint, with zero matrix residual. All 85 assemblies/407 referenced fixture objects match and all 516 images are packed and individually byte-hashed. No scene was saved or rendered. North-native-baseline.json and South-native-baseline.json retain full evidence; their summary companions are bounded readbacks.

The fresh audit finds ZERO polygons assigned to North primary Cortar Clay side-wall and anti-slip-pan slots on shower object ending 2_4. Those retained slots do not establish a visible Clay field/pan. Full shader mask/physical-module attribution is now recorded in NATIVE_SURFACE_LAYERS.md and evidence/r01/surface-layers.json. Supplemental probes hash all 10,312 additional INT16_2D/INT32_2D records, including custom normals on 4,207 meshes, closing the caveat in the first native summaries. CAMERA_PARITY.md and its JSON reconstruct all 28 selected views and six r02 overrides. NATIVE_INVENTORY.md summarizes the verified current state; MAP_SOURCE_REVIEW.md identifies concrete source-resolution and face-variation limitations.

| Unit | Source bytes | Scene objects | Assemblies / referenced fixture objects | Recorded tile materials / origins | Packed images | Existing cameras |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| North | 497,566,595 | 5,059 | 46 / 210 | 21 / 35 | 247 | 49 |
| South | 544,363,027 | 4,158 | 39 / 197 | 17 / 26 | 269 | 44 |

North source SHA-256: `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`.

South source SHA-256: `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`.

Sources are `output/wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-{North,South}-Bathrooms-r01.blend`. Do not restage from older refined-tile or approved-placement files, and do not reapply the historical 57 placement changes.

Machine evidence is in evidence/r01/: baseline-sources.json, source-inventory.json, fixture-locks.json, tile-assignment-register.json and camera-parity.json. The fixture manifest retains every assembly's review metadata and expected object states; all 9,217 scene objects remain the broader preservation boundary, including objects not counted in the 85 assemblies.

## Material/room routing to verify natively

These are modeled material/source strings, not independently confirmed manufacturer identities or product permissions. Multiple suffixed datablocks can represent one surface family. A material appearing in a visible object's slots does not prove that the slot has rendered polygons or that its branch contributes to the shader.

| Room | Existing tile families in recorded assignments | Integration concern |
| --- | --- | --- |
| North primary | Carbone Ash 24 x 48; Capri Oyster secondary wall; Cortar Clay side wall/pan/vanity relief | Several families coexist in one shower object and floor shaders; determine actually contributing branches before substituting. |
| North Bath 2 | Tones Copper; Tones Sandstone niche on IFC wall 12459747 | Copper/niche share a mesh. Preserve exact extents and material slots; no entire-wall substitution by name alone. |
| North Bath 3 | Tones Emerald and .001/.002 on the same shower liner | Three face orientations/layout origins require coordinated handling. |
| North Bath 4 | Cortar Charcoal wall and .001–.003; Cortar Bone Soft floor | One wall material spans four wall objects. Basin/tub choices remain unresolved. |
| North Powder | Camel and Wheat; Haze_Camel_BaseColor.png | Retain expressive stone vessel, shelf, gold faucet and mirror. Verify compound horizontal-band graph. |
| North Lower Powder | Indigo Edge; VeraForma_Indigo_Edge_BaseColor.png | Narrow dry feature wall; do not infer floor or wet approval. |
| South primary | Capri Oyster 24 x 48 walls; Capri Oyster 24 x 24 multi-room floor; Cortar Bone relief | Shared floor shader reaches other bathrooms; primary material name is not a safe room boundary. |
| South Bath 2 | Tones Sapphire tub surround and .001–.004 | Five wall datablocks, including restored party wall and shared wall slots. |
| South Bath 3 | Tones Opal tub surround and .001/.002 | Tub remains as modeled; drain conflict does not authorize a pan conversion. |
| South Bath 4 | Cortar Bone Ribbed wall and .001/.002 | Preserve retained basin, Roccesco faucet and deck opening; verify relief under grazing light. |
| South Powder | Earth Lines; VeraForma_Earth_Lines_BaseColor.png | Preserve vessel/faucet/stone hierarchy; no inferred new stone selection. |

North material `North primary bath and WC | Carbone Ash 24 x 48` records eight X/Y origins on `Floors_Floor_Wood_Joist_16__-_Wood_Finish_2`. South material `South primary bath, shower floor and WC | Capri Oyster 24 x 24` records ten origins on `Floors_Floor_Generic_-_1_-2_`. These are explicit signs of compound layouts spanning several regions. Exact source graph, polygon use, coordinate masks and room boundaries must be captured before editing them. No global string replacement is acceptable.

## Reproducible folder and revision scheme

- scripts/: inventory, staging, read-only native inspection, explicit variant application, matched rendering and independent comparison programs.
- evidence/r01/: immutable source hashes, baseline native snapshots, fixture locks and camera/lighting records.
- models/baseline/r01/: byte-identical r01 copies, used only for inspection and baseline renders; never saved over.
- inputs/<scheme-revision>/: accepted room matrix, critic decision, material QA disposition, exact sources and approved edit allow-list.
- variants/<revision>/<A-or-B>/: complete North and South derivative .blend files, material changes, map manifest and save receipts.
- renders/<revision>/<baseline-A-B>/<unit>/: unchanged-view comparisons, full-room views and separate diagnostic views.
- review/<revision>/: labeled comparisons, independent native results, critic/QA comments and unresolved items.

Never overwrite a receipt, rendered comparison or derivative from an earlier revision. Each .blend records its baseline hash, scheme ID, input manifest hash and builder revision in task metadata. File changes must not depend on unrecorded live state.

## Read-only native audit before implementation

1. Confirm Blender 5.3.0/build 02f0899d78e3 and available disk space. Stage exact source bytes into models/baseline/r01; verify SHA-256 before opening. Use `E:/Games/Blender/blender.exe --background --factory-startup --disable-autoexec --python-exit-code 1`. Run one Blender process/job at a time. Leave the user's existing Blender window and all other applications untouched.
2. Open each staged file, capture object states and compare them with r01 expectedObjectStates. Recompute the original geometry/UV/curve and shader fingerprints with the retained signature implementation. Add per-datablock geometry, material, image, camera, light, world, collection, modifier and constraint records for precise later diffing.
3. Confirm all 85 assemblies/407 referenced fixture objects, all original names, parents, transforms, visibility, custom properties and material assignments. Capture any additional retained vanity, mirror, stone, hardware and lighting through the complete object-state map.
4. For every recorded tile material, inventory exact object slots, polygon counts, UV layer names, coordinate mode, mapping inputs, origins, contributing shader branches, image dimensions/color space/packing and physical module. Inspect shared multi-room floors and shower liners explicitly. A slot-only check cannot establish rendered product extent.
5. Capture complete camera matrix, lens, shift, sensor dimensions/fit, projection/clipping and aspect; snapshot scene units, active frame, color management, world, lights and visibility. This initial audit renders nothing and saves no .blend. Rehash both staged and source files afterward.

## Inputs required from design / material QA / critic

[INPUT_COORDINATION.md](INPUT_COORDINATION.md) checks the nine rooms' submitted A/B briefs against the native scope and records finite unresolved items. [POWDER_FINISH_PLANES.md](POWDER_FINISH_PLANES.md) supplies exact North/South room-side wall planes without opening or changing a model. Neither document grants appearance authority.

[ROOM_FACE_ROUTING.md](ROOM_FACE_ROUTING.md) records the newly verified existing backing-wall planes, niche sill/head and partial-height conditions. Its source polygons and camera-wall rays are preparatory evidence, not accepted finish bounds or new native renders.

The accepted matrix must name unit, room, A/B ID, revision and each allowed surface: dry floor, wet wall, niche back/returns, pan where one already exists, dry feature wall, and existing ceiling only if explicitly included. Each entry needs exact product URL/manufacturer/series/SKU/color/finish; nominal and actual size where known; edge/thickness; validated installed module and grout width/color; layout orientation and offset; start/stop boundaries; corner/edge/niche treatment; face-source count and source bitmap links; floor/wet/pan/overhead permission; source date; evidence status and any unresolved item.

No product is represented as verified from a filename or rendering. Material QA independently confirms technical suitability. Unverified stock, price and lead time remain PENDING. Design proposals may stay draft where allowed, but a critical wet/floor/overhead unknown blocks treating that surface as an accepted implementation input.

The allow-list will name exact source object, material slot or existing shader branch/coordinate region, source material hash, replacement material ID and approved parameter changes. Shared datablocks/node groups/images must be cloned before editing if another room or retained material uses them. A/B versions start separately from r01; B is never a patch on A.

## Allowed native changes and invariant checks

Allowed: new tile materials/maps and recorded tile assignment/mapping parameters inside accepted surface boundaries; task provenance metadata on new materials/files. Existing wall and floor meshes, fixture assemblies and placements remain unchanged. Existing UV data should remain unchanged: use material-level mapping against existing UV/object/world coordinates. If a requested design truly requires a mesh/UV change or new geometry, stop that portion and refer the specific issue to prime rather than quietly broadening this task.

Retain every original object, mesh/curve, modifier, parent, constraint, transform, visibility flag, material outside the allow-list, light, mirror, stone vanity and opening. Preserve the 30 r01 mounting-correction object transforms and the five corrected South mini-towel-bar labels. Keep the North freestanding Levoir filler, South Bath 4 Roccesco assembly, original tubs and existing drains.

Independent diff must enumerate changed material slots, graph nodes/links/defaults, maps, mapping scales/origins and metadata. Report newly added datablocks and any orphaned unused materials. All object/geometry/UV/fixture changes outside this allow-list fail. A global material fingerprint is expected to change; every non-tile material and shared dependency must still match independently. Never accept a count-only comparison.

## Texture, map and UV-scale quality

Use genuine flat product-face references; exclude installed-room images and baked-light photographs from albedo construction. Record every source URL, retrieval date, pixel size, crop, accepted/rejected reason and SHA-256. Do not invent a manufacturer's missing tile face or produce untraceable AI textures as a verified product.

Represent manufacturer dimensions honestly. Record tile body W/H, joint width and installed module separately; reconcile nominal versus actual dimensions so the joint is not added twice. Use scene metres explicitly and record each tile axis, layout origin and approved orientation. Verify adjacent planes and niche returns by measured module, not visual approximation. Preserve a genuine rectified/manufactured edge rather than imposing perfectly sharp grout.

Albedo is sRGB; roughness/height/normal are data maps. Keep registered map dimensions, physical scale, deterministic seed and tile-face arrangement. Export height at verified 16-bit depth; record normal convention and transformations. Retain precision during processing. No arbitrary per-tile tinting, mirrored grain, rotated single-face pseudo-variation or resolution upscaling presented as new detail.

Test a 3 x 3 wrap, the largest uninterrupted intended surface, more than one atlas repeat, close view and room view. Record face count, variation method/seed, atlas physical size, tested extent and visible repetition verdict. Limited source faces remain a visible acceptance limitation until resolved.

For sculpted/ribbed material: separate pattern relief from grout recess. Record pattern amplitude, actual relief in millimetres, grout step and positive clearance above grout floor. Verify in grazing light. Use appearance-only relief that preserves the existing geometry and avoids changing fixture contact surfaces; a proposed true displacement or changed build-up needs an explicit geometry/clearance decision before use.

## Wet/dry and construction truth

Maintain the existing room configuration. Do not add a shower pan to a tub room, replace a tub with a walk-in, move a drain, revise slopes or infer waterproofing. Dry powder feature tile is not a wet-area approval. Floor slip values, wet use and shower-pan suitability are separate questions for material QA. An unresolved primary ceiling product/assembly cannot be shown or labeled as a newly accepted overhead finish.

Render visible grout alignment, corners, existing niches, thresholds and returns using the approved scheme; retain actual geometry and annotate details that require construction coordination. A render cannot prove waterproofing, structure, substrate, movement-joint compliance or installation approval.

## Camera and lighting parity

The retained render script is native/render_review.py in the prior task. It runs Cycles/RTX 4080 OptiX, 800 x 600, 32 samples, adaptive threshold 0.10, minimum 4 samples, OptiX denoise and 12-second time limit. A temporary 10 W disk area fill (0.36 m) follows the temporary review camera; existing-camera views disable that fill. These choices explain the prior review images and are not an unrecorded lighting baseline.

Six selected views use framing-r02 and override the original all-mode view: North Primary-shower, North Bath-2-vanity, North Bath-3-vanity, North Correction-north-0-1, South Bath-2-vanity and South Bath-3-vanity. Recover exact location/target/lens from camera-parity.json and the observed script. Freeze all other camera fields explicitly, including factory defaults that the original receipt omitted.

Build one camera/lighting manifest per view and use the same manifest for baseline, A and B. Freeze camera matrix/projection/lens/sensor/shift/clipping, output aspect, units, frame, world, all lights/fill, color management/exposure/look, seed, samples, denoiser and visibility. Do not brighten, alter white balance or add lights only for a candidate. Baselines must be freshly rendered with the same candidate settings; an old 12-second image is contextual evidence, not a controlled high-quality comparator.

Use bounded 800 x 600 previews to diagnose mapping. For reviewed comparisons use a documented fixed sample count and resolution with time-limit disabled so materials receive equivalent sampling; start at 1600 x 1200 / 128 samples and increase only where concrete noise or texture evidence warrants it. Render one scene/job at a time. Record actual settings, runtime, device, file hashes and warnings. No unscheduled bulk rendering while Gate 2 is pending.

Keep matched wet and vanity views for every bath and a full-room/doorway view that shows the relation between both zones. The gallery's tight crops alone cannot establish whole-room coherence. Powder views must show wall extents, vanity, mirror, floor junction and retained fittings. Add identical A/B close views for corners, niches, tile joints, floor transitions and grazing-light relief. Diagnostic lighting is a separately labeled series, applied equally to baseline/A/B and never substituted for the retained room lighting.

South currently emits an inherited Cycles warning: Maximum number of closures exceeded: 72 > 64. Its source material has not been isolated. Preserve the original record; inspect scoped candidates for missing/black/pink materials and warning changes. Any shader simplification outside the authorized tile graph needs prime direction. Do not claim warning-free output merely because a render completed.

## Save, reopen and independent verification

Save derivatives under new names only after in-memory allow-list checks pass. Pack every used image/resource into each derivative and also retain documented companion maps; do not rely on the source workstation's absolute paths. Inventory fonts, linked libraries and any non-image dependencies. Relative external companions are acceptable only if explicitly recorded and independently resolved; no silent missing resource.

End the builder process. Start a fresh Blender process with factory startup and autoexec disabled, open the saved derivative and rederive all geometry/object/fixture/material/map/camera assertions from file bytes. Compare with both r01 baseline and the approved edit manifest. Verify product/texture metadata, packed-resource availability, physical mapping and changed material users. Generate a fresh reopen proof image from the saved derivative. Saving successfully or inspecting the builder's memory is insufficient.

Recheck the original corrected mounting parts at the measured locations if a changed appearance could visually bury a plate/foot; fixture geometry/transforms and source support surfaces remain identical. Required reference checks include two North Levoir wall feet about 604 mm apart, the North valve plate region, corrected solid-wall accessory positions, and the South Bath 4 deck opening/faucet dimensions.

## Review sequence and stopping conditions

Send initial inventory and this plan to prime now. Route exact material-user maps to material QA. Obtain Gate 2 critique/prime acceptance for exact scheme revisions, then implement a small representative pilot containing one large-format surface, one glazed narrow tile and one powder wall before bulk renders. Review its precise diff, map quality and actual native comparisons. Continue remaining accepted rooms only after that review resolves material/mapping problems.

After rendering, the independent critic reviews actual images and scores the stated rubric; material QA rechecks the final source matrix; prime resolves required revisions and pending Deep Research findings. An 8.5 weighted score with no criterion below 7 and no critical construction unknown is the project's candidate target, not owner approval. After two failed visual iterations, preserve evidence and request a specific direction from prime; do not churn variations indefinitely.

The final candidate package, verification receipt, open owner-choice list and acceptance matrix are the last substantive outputs after cross-review. Hold worker finish until explicit prime signoff. No Drive publication or owner-approved finish claim is part of this draft plan.

## Current hold register

| Item | State | Evidence required to clear |
| --- | --- | --- |
| Source hashes and 28 gallery-image hashes | PASS | evidence/r01/source-inventory.json |
| New read-only native inventory | PASS for r01 locks and supplementary coverage | Native snapshots, surface supplements and layer records; no saves/renders |
| 28-view / six-r02 camera settings | Reconstructed; new render proof pending | CAMERA_PARITY.md and camera-parity-manifest.json |
| Genuine face sets / map quality | HOLD for candidate use | MAP_SOURCE_REVIEW.md; insufficient provenance/resolution for unqualified final claims |
| Exact scheme/material input matrix | PENDING | Design author revisions + technical QA |
| Critic Gate 2 / prime native acceptance | PENDING | Written room/scheme/revision decisions |
| Native A/B variants and matched renders | NOT STARTED | Accepted inputs and completed baseline locks |
| Final critic and material QA | PENDING | Actual saved variants and rendered evidence |
| External Deep Research disposition | PENDING | Prime's received report and disposition |
| Owner product selections / construction release | OPEN | Owner decisions; not inferred by this work |
