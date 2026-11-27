# Corrected r01 inventory — visualization integrator

**2026-11-22 · worker-11 · read-only evidence complete; native appearance work HELD.** Prime accepted IMPLEMENTATION_PLAN.md as preparatory only. Critic Gate 2, exact material/product QA and prime acceptance are required before any appearance derivative. The external Deep Research process is reported started by prime; its report is still pending. No final signoff or owner approval is claimed.

## Native baseline and preservation

Both released r01 files were independently SHA-256 matched to the release SUMMARY, copied byte-for-byte inside this visualization folder, and opened sequentially in Blender 5.3.0/build 02f0899d78e3 with factory startup and autoexec disabled. All 28 selected gallery files also matched the recorded hashes. All 28 were visually inspected at their native 800 x 600 resolution.

| Check | North | South |
| --- | ---: | ---: |
| Corrected source bytes | 497,566,595 | 544,363,027 |
| Original object-name/state matches | 5,059 | 4,158 |
| Fixture assemblies | 46 | 39 |
| Unique referenced fixture objects | 210 | 197 |
| Maximum object matrix residual | 0 | 0 |
| Tracked tile materials | 21 | 17 |
| Retained tile origins | 35 | 26 |
| Packed image resources, individually hashed | 247 | 269 |
| Camera objects captured | 49 | 44 |
| Light objects captured | 141 | 98 |
| Mesh datablocks captured | 3,187 | 2,918 |
| Extra integer-pair attribute records hashed | 5,490 | 4,822 |
| Meshes with custom-normal data hashed | 2,303 | 1,904 |
| Tile material/object bindings, including hidden source users | 35 | 34 |
| Tile bindings eligible in active view layer | 26 | 22 |
| Native save or render during audit | None | None |

The original geometry/UV/curve and material-graph fingerprints match both prior independent r01 reopen receipts. The supplemental audit closes INT32_2D edge-vertex and INT16_2D custom-normal coverage that the first extended snapshot explicitly marked incomplete. Source and staged bytes remain unchanged after both inspections. These facts preserve all 85 assemblies and all 9,217 objects; they do not constitute material-source or aesthetic acceptance.

North SHA-256: `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`.

South SHA-256: `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`.

## Corrections to a name-only material inventory

1. North primary `Cortar Clay shower side wall` is retained in material slot 4 of shower object ending `2_4`, but **zero polygons use it**. `Cortar Clay anti-slip pan`, slot 3, also has **zero polygons**. The current side wall uses Capri Oyster in slot 7 (two polygons); the pan uses Carbone Ash in slot 6 (66 polygons); the return uses Carbone Ash in slot 8 (two polygons). The old Clay slot names must not be described as visible tile on that object.
2. The North primary main wall's Clay shader branch and later Carbone branch have the same coordinate/normal selection region. The later Carbone branch overrides the older Clay branch in that region. Retaining the Clay bitmap in the graph does not mean it remains the visible field.
3. Both main floor shaders contain spatially bounded secondary-room layers. Their primary-bath names do not describe every floor face. Current bounds, branch precedence, exact modules, images and face coordinates are recorded below.
4. Native material `Nominal tile module (m)` is a saved shader value. It is not a manufacturer dimension check or proof of grout, floor, wet-wall, pan or overhead suitability.

## Current floor layers by room

The following mapping uses the actual shader layer bounds and source images, cross-checked against the room locations in the prior native review. Values are model metres. These are current modeled modules; no source schedule was changed.

| Room/layer | Current image source | X x Y module, m | Layer selector |
| --- | --- | --- | --- |
| North Primary / WC | 101129526.jpeg, Carbone Ash named layer | 0.601548 x 1.201496 | Main floor Mix Shader.003; oak-overlay material Mix Shader.001; two bounded regions each |
| North Bath 2 | Cortar_Clay_BaseColor.jpg | 0.609600 x 0.304800 | Main floor Mix Shader.001 |
| North Bath 3 | Cortar_Grey_BaseColor.jpg | 0.609600 x 0.304800 | Main floor Mix Shader.002 |
| North Bath 4 | Cortar_Bone_BaseColor.jpg | 0.609600 x 0.304800 | Dedicated Bone floor material, two bounded regions |
| South Primary / WC / modeled shower floor | 101488070.jpeg, Capri Oyster named layer | 0.600532 x 0.600532 | Shared floor Mix Shader.004; three bounded regions |
| South Bath 2 | Cortar_Grey_BaseColor.jpg | 0.609600 x 0.304800 | Shared floor Mix Shader.002 |
| South Bath 3 | Cortar_Bone_BaseColor.jpg | 0.609600 x 0.304800 | Shared floor Mix Shader.003 |
| South Bath 4 | Cortar_Charcoal_BaseColor.jpg | 0.609600 x 0.304800 | Shared floor Mix Shader.001 |

Powder-room floor product identity is not established by the tracked tile rows. Retain it pending a separately evidenced scope decision. Earlier broad primary Clay/Bone masks remain fallback branches outside their later overlays; the exact exclusion conditions matter.

### Exact secondary floor mask bounds

| Room | X bounds, m | Y bounds, m | Z slab selection, m | Surface-normal test |
| --- | --- | --- | --- | --- |
| North Bath 2 | -13.8624001 to -12.2934999 | 20.1877995 to 22.5107994 | 5.2712002 to 5.2951999 | Normal.Z > 0.9200000 |
| North Bath 3 | -13.7671003 to -12.2426996 | 22.5548000 to 24.7714005 | 5.2712002 to 5.2951999 | Normal.Z > 0.9200000 |
| South Bath 2 | -7.4425001 to -5.9340000 | 12.2995996 to 14.4621000 | 8.5223999 to 8.5464001 | Normal.Z > 0.9200000 |
| South Bath 3 | -3.3340001 to -1.2254000 | 16.2015991 to 17.7229004 | 8.5223999 to 8.5464001 | Normal.Z > 0.9200000 |
| South Bath 4 | -2.8450999 to -1.3207000 | 22.6564007 to 24.7901993 | 8.5223999 to 8.5464001 | Normal.Z > 0.9200000 |

Full primary/WC/shower, North Bath 4, wall and niche conditions are in NATIVE_SURFACE_LAYERS.md and evidence/r01/surface-layers.json. The JSON retains all 70 connected shader leaves, including fallback conditions and higher-priority exclusions. These masks are not floor-area takeoffs. The surface supplements retain each material slot's actual polygon indices, world vertices, normal and active-layer eligibility; any candidate must reuse these boundaries or receive explicit approval for a changed tile extent.

## Room and source caveats

The independent material QA register remains the authority for observed live schedule rows and external product evidence. It reports primary schedule/model discrepancies: North is modeled with Carbone Ash/Capri while scheduled Cortar Clay; South is modeled with Capri while scheduled Cortar Bone. Current native evidence establishes those contributing layers but does not decide which should be selected.

North Bath 2 has a documented Sandstone niche assignment with two polygons on IFC wall 12459747. A matching Sandstone or Clara Caviar product assignment for the other scheduled niches is not established by the 38 tracked material records. Do not interpret this limited register as proof that no other niche geometry exists in the full model. North Bath 4 basin/tub, South Bath 3 tub/drain discrepancy, primary tub variants and no-primary-niche schedule notes remain open exactly as received.

The North freestanding filler, South Bath 4 Roccesco faucet/basin/open deck, corrected shower wall feet/valve, corrected towel/paper-holder positions, stone vessels, mirrors and lighting are retained. No 57-move placement import was replayed.

## Camera/render inventory

The source render script is native/render_review.py in the prior task. Its selected gallery contains 19 room views plus nine retained-fixture/correction details. All 28 settings have been reconstructed in evidence/r01/camera-parity-manifest.json and indexed in CAMERA_PARITY.md. All six framing-r02 overrides are explicit. Maximum reconstructed position residual against the retained render receipts is 0.0000009156 m; maximum lens residual is 0.000000763 mm.

Source settings: Cycles/RTX 4080 OptiX, 800 x 600, 32 samples, denoise and a 12-second limit. Temporary views use the existing script's 10 W, 0.36 m disk fill; inherited-camera views turn that temporary fill off. Fresh snapshots retain exact camera matrices/DOF, scene units, color management, world, lights, collections, render and Cycles settings. Temporary-camera matrices use the observed look-at algorithm and current same-build RNA defaults. This is a setting reconstruction, not a new rendered image or pixel-equivalence claim.

Candidate comparisons must rerender baseline and A/B under one identical controlled manifest, including a fixed sampling policy. Several secondary vanity views are intentionally close fixture crops. Wider full-room views are still required to judge dry/wet coherence, alongside the existing matched views and detail/grazing tests. No camera or light is saved back into r01.

South's inherited 72 > 64 Cycles shader-closure warning remains recorded and its exact originating material remains unisolated. None of this read-only work renders or certifies its absence.

## Evidence index and next gate

- IMPLEMENTATION_PLAN.md: accepted as preparatory; precise preservation, map, wet/dry, versioning, parity and independent reopen requirements.
- evidence/r01/baseline-sources.json and source-inventory.json: source/gallery hashes and prior receipt inventory.
- evidence/r01/fixture-locks.json: all 85 assembly references and expected baseline object states.
- evidence/r01/North-native-baseline.json and South-native-baseline.json: complete fresh native snapshots; compact native-summary companions describe the first audit.
- evidence/r01/North-surface-supplement.json and South-surface-supplement.json: full custom-normal/edge attribute hashes, material-slot polygons, exact packed image exports and temporary-camera defaults. These close the additional-attribute caveat in the first summary.
- NATIVE_SURFACE_LAYERS.md and evidence/r01/surface-layers.json: exact graph-derived selection regions, modules and source layers.
- CAMERA_PARITY.md and evidence/r01/camera-parity-manifest.json: all 28 selected views and six r02 overrides.
- MAP_SOURCE_REVIEW.md, evidence/r01/source-map-review.json and map-review/: actual source-image quality/face limitations.
- EVIDENCE_ERRORS.md: exact inspection failures, retained logs and verified resolutions routed to prime for central memory.

**Next required input:** room/scheme/revision-specific critic Gate 2 decision, written exact material QA and prime acceptance. Until received, appearance derivatives, candidate renders and final signoff remain unstarted. The inventory is an interim review input; the worker has not finished or called a lifecycle finish hook.
