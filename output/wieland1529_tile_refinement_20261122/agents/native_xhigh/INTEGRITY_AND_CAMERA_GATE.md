# 1529 N Wieland — independent native integrity and camera gate

**Prepared:** 2026-11-22. **Role:** independent read-only native/render reviewer, worker-4. **State:** **GATE SPECIFICATION READY; DERIVATIVE CANDIDATE NOT RECEIVED; NO NATIVE OR AESTHETIC PASS.**

This is a validation contract for forthcoming versioned r02 tile-appearance derivatives, not a producer's tile scheme, product approval, critic score, or release. No original or corrected r01 Blender source, Revit file, Smartsheet row, producer artifact, camera or render was changed. Only this new reviewer file was authored. Prime alone coordinates integration and accepts release evidence.

## Routing and authority

The owner requires **GPT-6 Extra High only** and no more than seven specialists. This chat is the revived native specialist per the prime's assignment. **Routing evidence limitation:** the available CoS worker tool surface does not expose this worker's current model ID and reasoning-effort setting. Consequently I **cannot independently verify** that this particular chat retained GPT-6 xhigh routing; do not assert a verified picker state from its invitation text. Prime has been notified of that visibility limitation. This report does not downgrade or request a different route, spawn agents, or change model settings. Prime must independently confirm its worker routing from authoritative session controls before representing this review as an attested xhigh execution.

The task is **design development**. Primaries are qualified references, not approved tile selections. The external Deep Research **was completed and audited** (later STATUS.md supersedes its historical unavailable/pending lines), but its general 8.8–9.2/PASS TO BLENDER suggestions were **not adopted** as current project scores. Actual 18 producer A/B designs remain **18 REVISE / 0 PASS** as recorded in the latest critic/material audit. Deep Research identity mappings, product/SKU wet-use contradictions, interface holds and owner choices remain open. No final tile candidate or owner construction approval exists.

## Immutable r01 baseline — exact evidence

**Authoritative sources:** `/3d-model-workflow/output/wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-North-Bathrooms-r01.blend` and `Wieland-South-Bathrooms-r01.blend`. The retained r01 release is the source, rather than earlier `Refined bathroom tile`, `Approved Placements` or a historical 57-transform JSON. Evidence: `agents/visualization/evidence/r01/{baseline-sources.json,source-inventory.json,fixture-locks.json,North-native-baseline.json,South-native-baseline.json,North-surface-supplement.json,South-surface-supplement.json,tile-assignment-register.json}`.

| Immutable file | Bytes | SHA-256 | Objects | Assemblies / fixture refs | Tile materials / origins | Packed images | Cameras / lights |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| `Wieland-North-Bathrooms-r01.blend` | **497,566,595** | `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d` | **5,059** | **46 / 210** | **21 / 35** | **247** | **49 / 141** |
| `Wieland-South-Bathrooms-r01.blend` | **544,363,027** | `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864` | **4,158** | **39 / 197** | **17 / 26** | **269** | **44 / 98** |
| **Total** | **1,041,929,622** | two independently checked identities above | **9,217** | **85 / 407** | **38 / 61** | **516** | **93 / 239** |

Baseline native toolchain: **Blender 5.3.0**, build `02f0899d78e3`, executable `E:/Games/Blender/blender.exe`; staged copies opened with `--factory-startup --disable-autoexec` and verified as byte-identical to these source hashes. The original material graph/geometry/UV/curve fingerprints, integer-pair edge data, custom normals, object-state map and packed images were recorded in the r01 supplements. These are baseline *locks*, not evidence that new candidate tile imagery is good.

**Immutability test:** hash originals before and after the comparison; keep `models/baseline/r01` byte-for-byte identical, record candidate input source hash, script commit/hash, and candidate `.blend` hash. Never save over r01, import/reapply the 57 historical moves, or use older refinement scenes as the source. A changed r01 hash is a hard integrity failure even if the candidate render looks correct.

## Surface, shader and host masking — mandatory challenge tests

**Tile names, assigned material slots, and polygon use are different things.** `NATIVE_INVENTORY.md` confirms the North primary shower source object includes two retained `Cortar Clay` slots (side wall slot 4 and pan slot 3) with **zero contributing polygons**; the currently assigned shower/pan/return faces instead include Capri Oyster (side wall slot 7, two polygons) and Carbone Ash (pan slot 6, 66 polygons; return slot 8, two polygons). The main North primary wall's older Clay and later Carbone masks overlap; the higher-priority Carbone branch overrides the older Clay where both test true. A material-name find/replace or changes to the buried Clay bitmap would not reproduce the visible desired field. Demand source **object + polygon indices + effective node branch + mask exclusion priority + rendered contribution** for each edited surface.

**Shared floor risk:** North primary/WC material `Interior finish study | North primary bath and WC | Carbone Ash 24 x 48` also contains North Bath 2 and Bath 3 masked floor layers; South primary shared floor shader `Interior finish study | South primary bath, shower floor and WC | Capri Oyster 24 x 24` includes South Bath 2, 3 and 4. Never modify a shared material, nested node group, source image or world-coordinate expression globally merely because its top-level label names a single room. Clone datablocks/nodes/images where the affected user set extends beyond the accepted room. Require full user inventory, visible polygon region and before/after branch effects for all other rooms.

**Exact inherited secondary-floor mask boundary safeguards** (model metres; positive selection also requires `Normal.Z > 0.9200000` and recorded Z-slab window):

| Existing layer | X interval | Y interval | Z interval |
| --- | --- | --- | --- |
| North Bath 2, main floor `Mix Shader.001` | -13.8624001 to -12.2934999 | 20.1877995 to 22.5107994 | 5.2712002 to 5.2951999 |
| North Bath 3, main floor `Mix Shader.002` | -13.7671003 to -12.2426996 | 22.5548000 to 24.7714005 | 5.2712002 to 5.2951999 |
| South Bath 2, shared floor `Mix Shader.002` | -7.4425001 to -5.9340000 | 12.2995996 to 14.4621000 | 8.5223999 to 8.5464001 |
| South Bath 3, shared floor `Mix Shader.003` | -3.3340001 to -1.2254000 | 16.2015991 to 17.7229004 | 8.5223999 to 8.5464001 |
| South Bath 4, shared floor `Mix Shader.001` | -2.8450999 to -1.3207000 | 22.6564007 to 24.7901993 | 8.5223999 to 8.5464001 |

These numeric masks are **r01 conditions** rather than permission to tile the entire rectangles, and the priority/exclusion stack must be read from `NATIVE_SURFACE_LAYERS.md` / `evidence/r01/surface-layers.json` (70 connected leaves). Do not replace a branch without evaluating all higher-priority masks and fallback behavior, normal selectors, exact polygons, exposed area and adjacent retained material. The **61 recorded world-coordinate origins** and body/module axes are alignment locks unless a specific tile origin is separately authorized; nominal 24x48 labels do not establish actual body W/H or grout.

**Specific native face and interface hazards to preserve:**

1. **North Bath 2:** IFC wall **12459747**, Sandstone niche back polygons **33–34**, front plane Y **22.421659470 m**, back Y **22.510559082 m**, sill Z **6.502399921 m** and head Z **6.959599972 m**. Replacing the back image does not automatically finish sill/head/returns. Low wall IFC **15501471** stops at Z **6.502399921 m**; Ecostat plate top reaches **6.577199459 m** (74.800 mm above cap), so tile overlay must not assume a full-height solid support or move hardware.
2. **North Bath 3:** vanity backing IFC **16437951**, X **-13.766904831 m**, crosses past shower/front context Y **23.405904770 m**. Protect shower glass, jamb and termination. The visually detected shower glass occupies source slots: a wall-ray hit is not automatically a tile face.
3. **North Bath 4:** fitting-wall IFC **16275500** at Y **23.415433884 m** extends far beyond the current small Charcoal wall mask (X about **-13.8992004 to -12.9027996 m**). Do not tile the full host. Basin/tub is unresolved; preserve original geometry.
4. **Powders:** actual inside-wall corners and **18-inch flush mirror** boundaries control flank extents. North Powder flank widths **330.105/352.520 mm**, North Lower Powder **228.330/352.695 mm**, South Powder **408.492/405.895 mm** (X-min/X-max). Raw wall host width and wall-height extremes are not exposed finish area; some surfaces lie behind mirror, return or ceiling.
5. **South Bath 3:** vanity host IFC **10870528** spans **over 10 m** beyond this room; local slots 2 and 3 contribute near vanity. A broad host material replacement can spill into other units. Preserve modeled alcove tub and scheduled-drain conflict.
6. **South Bath 4:** shared wall IFC **16428814**, X **-1.320904613 m**, has Ribbed material in a source slot, but effective Ribbed mask on that face ends near Y **23.6102009 m**; vanity sightline at Y **24.1390438 m** lies outside it. Corrected shower/towel fitting backs are within roughly submillimetre of current face, and added 9–11.5 mm tile buildup could bury trim without moving geometry. Keep faucet, deck opening, drain, basin and existing host fixed.
7. **South primary / multi-room floor:** the actual Capri branch and masked Cortar Bone/Grey/Charcoal branches share the same floor host. `Mix Shader.004` (primary/WC/shower Capri) has several disjoint regions and highest precedence; never declare the whole floor Capri solely from its material name. A renamed or duplicated bitmap may change multiple bathrooms inadvertently.

**Image/relief risks:** Existing primary Carbone source is **148×292 px** (horizontal 292×148) and is one repeated face in different orientation; Capri floor 292×292 and Tones narrow-color strips are also single packed sources, not proven factory face sets. Current 18 tile-related bitmaps supply **no verified multi-face product set**. Do not claim manufacturer-authentic variation, nonrepetition, tile-body scale, photometric relief or wet-floor permission from pixel dimensions or shader module alone. Ribbed and Vera Forma photographic shading is not verified 3D depth; test measured relief vs grout step under grazing light without changing geometry or face contact. Reject product-texture comparisons that silently stretch directional flutes or substitute context photography for albedo.

## The six required r02 framing-parity rules

**Source of truth:** `agents/visualization/evidence/r01/camera-parity-manifest.json` (28 views, per-view camera matrices/targets, lighting/fill and scene fields), `CAMERA_PARITY.md` and original `native/render_review.py`. The six rows below are **r02 framing overrides**, not six additional room approvals. Locations and targets are model world metres; lens millimetres. All are temporary `Continuation review camera`, perspective, 36 mm sensor width, 24 mm height, AUTO sensor fit, shift X/Y 0, clip 0.1–1000 m, DOF off, look-at using `Vector(target-location).to_track_quat('-Z','Y').to_euler()`. Each uses the retained temporary disk fill, **10 W / 0.36 m**, glossy visibility disabled, at the recorded camera-relative position/matrix.

| # | Unit/view | Locked camera position (XYZ m) | Locked look-at target (XYZ m) | Lens | Mandatory parity rule |
| --- | --- | --- | --- | ---: | --- |
| 1 | North **Primary-shower** | (-12.11, 12.50, 6.62) | (-12.11, 13.60, 6.60) | **12.0** | Show full corrected shower/head/handbar/valve in baseline and derivative with identical framing; no restoring former tight crop. |
| 2 | North **Bath-2-vanity** | (-12.90, 21.10, 6.74) | (-12.44, 20.53, 6.18) | **26.0** | Preserve vanity framing, with fixture and wet/dry wall adjacency; never compare an old tub-focused frame to an r02 sink close-up. |
| 3 | North **Bath-3-vanity** | (-12.70, 24.15, 6.78) | (-13.55, 24.508, 6.15) | **28.0** | Preserve sink/wood cabinet and nearby opening; retain same glass and source wall context. |
| 4 | North **Correction-north-0-1** | (-12.60, 13.35, 6.42) | (-11.40, 13.35, 6.42) | **27.0** | Both Levoir wall feet and complete vertical rail/handset must be visible; watch tile/metal contact across both heights (~604 mm separation). |
| 5 | South **Bath-2-vanity** | (-6.45, 13.88, 9.82) | (-7.25, 14.192, 9.18) | **26.0** | Keep lavatory/faucet in both states rather than replacing with the tub/WC historical crop. |
| 6 | South **Bath-3-vanity** | (-2.24, 16.85, 9.83) | (-1.38, 16.43, 9.18) | **28.0** | Keep the sink visible and dry/wet boundary comparable; do not hide the existing tub/drain conflict by reframing. |

**Global parity assertions for each of six and other 22 selected views:**

1. Match **full camera world matrix**, lens/projection, sensor fit/size, shifts, clipping, DOF, active frame and camera UUID/name. Do not accept position-and-lens-only equality; orientation and projection can drift.
2. Match temporary fill `cameraAndFillSha256`, its 10 W disk properties, light matrix and glossy visibility. Existing r01 camera views instead have temporary fill **disabled**; never apply a candidate-only light. Retain 141 North and 98 South source light objects and lighting/world/collection hashes unless a separately authorized symmetric baseline-and-candidate diagnostic is recorded.
3. Freeze scene units, visibility, color management (r01 **AgX / Medium High Contrast**, exposure approximately **−0.34**, gamma **1**), world, HDR/environment, adaptive sampling, render device, seed, denoiser, output pixel aspect, material context and image format in a **single view manifest**. Source r01 time-limited 800×600, 32-sample pictures are **context**, not a controlled baseline-versus-candidate comparison.
4. Render **fresh** baseline, A and B with the same fixed policy (proposed starting controlled comparison: **1600×1200, 128 samples, no time limit, adaptive sampling off, fixed seed 0, animated seed off**), with identical camera/light/display/scene visibility and a traceable per-view settings hash. Do not brighten only the weaker scheme or switch render time limits between versions.
5. Preserve **all 28** labeled source gallery view identities and specifically the six r02 overrides above; supplementary close/grazing or full-room views must be identically constructed per comparison and separately named. The existing tighter crops cannot replace required wider wet/vanity/threshold coherence checks.
6. Verify saved derivative camera and world/light state by fresh-process reopen and compare to manifest before rendering; hash all baseline/candidate render outputs. A screenshot similarity claim is insufficient without saved native settings and actual image evidence. Track inherited South Cycles warning **`Maximum number of closures exceeded: 72 > 64`** and compare warning counts/visible black-pink surfaces; do not edit unrelated source shader graphs to silence it.

## Preservation assertions and test protocol for a received derivative

**PASS is conditional and future-only.** The producer must supply an actual named r02 derivative `.blend`, source SHA, scheme/material input manifest, targeted object/polygon/material-node allow-list, builder/source-map hashes, archived CLI stdout and scene-open/save/reopen receipts, plus controlled matching renders. Until then every row below is **NOT TESTED**; a previous r01 PASS does not pass the new candidate.

| Invariant | Exact independent comparison | Candidate fail condition |
| --- | --- | --- |
| Source r01 immutable | Rehash both original files and staged baseline bytes; compare exact values above | Any mutated r01 byte; older parent substituted; no provenance receipt |
| **9,217** named scene objects | Compare full object-name key sets **5,059 North / 4,158 South**, object types, parent IDs, local/world transforms, constraints, modifiers, visibility, collection membership and user properties | Missing/extra/renamed object or scene-matrix drift outside explicit authorized scope |
| **85 fixture assemblies / 407 fixture refs** | Read `fixture-locks.json` + fresh object states; exact matrices, fixture custom labels, material slots, names, hide flags, source host relationships | Any placement movement, host rotation, hidden fitting, geometry change, or reversal of five corrected South `694722-GL` **mini towel-bar** labels |
| Prior r01 mounting corrections | Check original r01 object matrices and actual model host/finish contact for North primary valve/Levoir both feet, North Bath 3 towel bar, North Powder 2 shelf-roll, South Bath 4 rail | Tile graph/bump or overlay buries plate, foot or rail; intersects new relief; restores window/doorway placement |
| Non-tile structural geometry | Diff mesh topology, vertex/face data, evaluated bounds, UV layers and values, integer-pair edge attributes, custom normals, curve splines, materials of unmodified objects, non-tile shader graph fingerprint | Any geometry, UV or modifier delta not explicitly allowed as a separate task |
| Stone and vanities | Preserve all three powder shelf/vessel pairs, stone volume/cutout, six powder drain parts, later three powder-faucet positions and **15** component matrices; retain primary and secondary cabinetry, wood, appliances and basin solids | Changed vanity geometry, vessel drain alignment, visible/hidden predecessor states, stone shader or edge |
| Mirrors | Retain three 18-inch powder mirror widths/heights/face planes, polished-silver material and intended ceiling/contact offsets; South prior rounded mirror stays hidden | Mirror moved, re-scaled, unhidden or newly buried behind tile; missing mirror flange/visible reflection due to wall-mask spill |
| Special fixtures | Preserve North freestanding Levoir filler and South Bath 4 `650110LF-BNX` Roccesco faucet/basin/open Iron Plains deck. r01 faucet model **9.125011 in** high, spout reach **6.187577 in**, clear basin deck; existing tub and drains remain | Filler replaced or moved, South faucet/basin/deck altered, drain relocated, tub switched to invented pan |
| Non-tile materials and shared users | Inventory all material datablocks, linked node groups/images and effective user sets. Compare all non-allowlisted graph hashes, image hashes, slots/polygons and active branch results | Shared-shader changes bleed into another bathroom or retained fixture/wood/stone; hidden fallback unexpectedly visible |
| Approved tile-only changes | Diff exact source slot/branch/node parameters, texture maps, UV scale/origin, grout size, active masks, physical module, source-face IDs, image paths; preserve unmodified tile regions | Changed floor/pan/overhead without approved scope; masked other room; single face rotated/tinted and called a genuine face set |
| Packing/reopen | Reopen derivative in fresh Blender 5.3 with `--factory-startup --disable-autoexec`; verify used image/font/library path resolution and packed material inputs | Open or render only in builder memory; missing external path; source model overwritten |
| Camera/light parity | Recompute all 28 view state hashes and six r02 overrides; compare fresh baseline/A/B render settings and images | Frame, exposure, DOF, world, fill, camera target, lens or seed differs between compared views |

Native validation must explicitly distinguish **changed tile shader/material fingerprints (allowed only in specified scope)** from **non-tile shader/geometry fingerprints (expected identical)**. A blanket assertion that every shader fingerprint matches would contradict the authorized objective; a blanket assertion that all material differences are permitted would conceal cross-room drift.

### Candidate QA checklist — mark each independently

- [ ] Actual r02 variant identity, scheme revision, producer, input/mapping/source hashes and complete edit allow-list delivered; immutable r01 hashes confirmed before/after.
- [ ] Complete 9,217-object and 85-assembly / 407-fixture object state comparison and 30 prior corrected transforms / five South label properties preserved; no 57-move replay.
- [ ] Three stone/vanity/faucet/drain/mirror powder configurations, South Bath 4 deck geometry and North filler intact; correct hidden predecessors and visibility.
- [ ] 38 baseline tile material IDs and 61 origin/selector records accounted for; accepted changes trace to explicit polygon/branch boundaries, full active user lists and exact source face IDs.
- [ ] Shared North/South floor shader containment and all overlapping mask precedence/fallbacks evaluated; source wall/niche/return/window/cap interfaces protected.
- [ ] No undeclared mesh, curve, UV, custom-normal, material outside scope, modifier, parent, light, camera, world or collection changes.
- [ ] Exact product faces with source provenance/date/size verified; UV/body/joint scale, nonrepetition, 3×3 wrap, largest-room test and physical relief/grout clearance demonstrated.
- [ ] Native reopen on independently launched process validates packed resources and actual effective visible material assignments on polygon faces, not merely datablock/slot names.
- [ ] Six r02 camera view and fill hashes, remaining 22 camera settings and global render scene settings match; baseline and variant rendered at identical controlled resolution/samples/exposure/seed.
- [ ] Matched wet/vanity/wider room views plus niches, mirror returns, stone contacts, pan/floor thresholds, edge grout, grazing-light tests inspected by independent reviewer; inherited South closure warning disposition recorded.
- [ ] Producer/technical QA/critic/prime authorizations attached to exact scheme revisions; external Deep Research conflicts dispositioned; any owner purchase/constructability choice still explicitly OPEN.
- [ ] Actual candidate receives documented **FAIL / REVISE / PASS only after** all relevant evidence, with exact observed discrepancy and view/source identifiers. No candidate/no renders means **UNTESTED**, never a critic PASS.

## Current handoff to prime

**Completed now:** evidence-grounded preservation and camera gate; exact immutable hashes, source-face/mask hazards, six framed-view locks, fixture/mirror/vanity assertions and future r02 QA list. **Not completed or claimed:** an actual derivative readback, r02 same-view render, quality score, product approval, critic clearance, final tile selection, procurement or Drive publication.

**Prime should provide for the next independent pass:** a frozen scope/allow-list and candidate files/receipts with full controlled comparison render manifest. On receipt, the native reviewer can test the exact derivative against this gate and report measured deviations; until then disposition is **READY FOR REVIEW / NO CANDIDATE TO VALIDATE**.
