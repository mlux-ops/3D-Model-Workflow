# Visualization continuation checkpoint — review hold

2026-11-22, approximately 23:30 UTC (5:30 p.m. Chicago). Worker-11. **Preparatory evidence only; no final signoff.** This checkpoint follows a connector CONTEXT_CEILING warning. Prime was notified and a preparatory handoff was requested; no authorization has arrived. The last status showed prime detached with 66 messages queued. Do not reinterpret that communication problem or this checkpoint as approval.

## Assignment and write boundary

Sole Blender visualization integrator for the nine non-primary bathrooms/powders. All writes stay under `/3d-model-workflow/output/wieland1529_tile_refinement_20261122/agents/visualization/`. Other producer files, schedules, source `.blend`, live Revit and live Smartsheet are read-only. Preserve all 85 fixture assemblies, geometry/UVs, retained stones, vanities, mirrors, lighting and the 2026-11-22 r01 originals. No parallel expensive Blender work.

The user requires independent critic review of actual outputs, technical QA, Deep Research disposition and prime authorization before appearance/final signoff. Prime previously accepted this plan as **preparatory only**. No Gate2 PASS or bounded derivative authorization has been received. No derivative appearance `.blend`, candidate map, new native render or camera has been created. Do not call `agents finish` or `session_finish` under the existing hold; route status and requested continuation through prime. Workers do not contact other workers directly.

Report with CoS Core `agents action=message to=prime`. Run ID `1a50fd2e-5c5d-4287-ab30-efbd4c4d0928`. Windows project work uses connected CoS tools, not the unrelated Linux scratch environment. The default workdir is `/3d-model-workflow`. Current user GUI Blender PID 20288 was observed before the final probes; do not close/restart it. No background Blender probe remains running.

## Read these next

1. [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md): reproducible variant strategy, protected-state diffing, material/map and UV scale checks, wet/dry scope, packed resources, camera parity, independent reopen and delivery gates.
2. [REVISION_RECONCILIATION_R02.md](REVISION_RECONCILIATION_R02.md): current producer proposals at the frozen 23:13 UTC snapshot, superseding early product tables. It records exactly which review revisions were received.
3. [INTERFACE_FINDINGS_R01.md](INTERFACE_FINDINGS_R01.md): latest read-only geometry findings, corrected powder flanks, current Ecostat and S4 mounting planes, floor/drain evidence and its limits.
4. [ROOM_FACE_ROUTING.md](ROOM_FACE_ROUTING.md), [NATIVE_SURFACE_LAYERS.md](NATIVE_SURFACE_LAYERS.md) and [CAMERA_PARITY.md](CAMERA_PARITY.md): exact original polygons/planes, shared shader branches and fixed comparison-camera reconstruction.
5. [CANDIDATE_ASSET_REVIEW.md](CANDIDATE_ASSET_REVIEW.md), [MAP_SOURCE_REVIEW.md](MAP_SOURCE_REVIEW.md) and [EVIDENCE_ERRORS.md](EVIDENCE_ERRORS.md): actual captured/inspected source evidence, no invented faces, open technical questions and required central-memory entries.

TASK_BRIEF.md, SOURCE_INDEX.md, REVIEW_GATES.md, PRIME_RESEARCH_DIRECTION.md, project AGENTS/WORKFLOW and relevant PROJECT_MEMORY lessons were read earlier. The selected 3d-model-workflow skill was read; its missing optional textures reference is documented. This checkpoint does not replace their standing constraints.

## Baseline and completed verification

Released sources remain under `output/wieland_bathroom_continuation_20261122/native/delivery/models/`.

| Unit | Original file | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| North | Wieland-North-Bathrooms-r01.blend | 497566595 | `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d` |
| South | Wieland-South-Bathrooms-r01.blend | 544363027 | `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864` |

Exact copies live in this folder's `models/baseline/r01/`. They have never been saved over. Runtime: `E:/Games/Blender/blender.exe`, Blender 5.3.0 build 02f0899d78e3, background/factory-startup/disable-autoexec/4 threads for the read-only probes.

North: 5,059 objects / 46 assemblies / 210 fixture objects / 3,187 meshes / 21 tile materials / 35 origins / 247 packed images / 49 cameras / 141 lights. South: 4,158 / 39 / 197 / 2,918 / 17 / 26 / 269 / 44 / 98. All matrices matched, as did source/staged bytes and geometry/material state. Supplemental hashing closed 10,312 INT16_2D/INT32_2D records and 4,207 custom-normal mesh checks. Existing 28 gallery views were hash-verified and visually reviewed. Twenty unique packed tile-related source images were inspected in five contact sheets. Native integrity and visual acceptance remain separate.

Fingerprints:

- North geometry/UV/curve: `1ba570d3c5a57c14f99f087965ab2fec7c68dab21e12302837e97dc90d4e1be3`; material: `cb3852a42f0727000205ceebc47b4dda65574c468acc221c4001ac0655e8940e`.
- South geometry/UV/curve: `7777746859199f8a597f8453b076781dcb05643016a79a2d94d2d7a607e31869`; material: `c0e49ba3c273821e5dec3e47ce1c44c340e7d7a9c2692acdf60a369c45c0cc0a`.

## Last completed finite step

`scripts/run_finish_interfaces.py` ran **once**, sequentially North then South, in CoS terminal session **8839**, and exited 0. North 20.052 seconds, South 22.513 seconds. No save, render, camera creation or material change. Both source/staged byte hashes, all object states and geometry/material fingerprints matched afterward. Do not replay the launcher: output-path assertions intentionally reject overwrite. The earlier source and supplemental receipts also remain immutable.

New receipts in `evidence/interfaces_r01/`:

- `North-interface-probe.json`: 4,620,416 bytes, SHA-256 `7430a8608ebf2d5e27ef420680da2b1e20973363f8cada0095483801802d2304`.
- `South-interface-probe.json`: 4,293,761 bytes, SHA-256 `ac1dd8fe54cdf45b8db21462c786129b3793be587fba944307563a992326f3d5`.
- Per-unit logs, `interface-summary.json`, `interface-findings.json`.
- Exact native probe `scripts/inspect_finish_interfaces.py`; offline reducers `summarize_finish_interfaces.py`, `query_interface_evidence.py`, `write_interface_findings.py`.

Offline reducers ran once successfully (sessions 60928 and 56072 for the writing reducers). The query script only prints bounded selections. The findings generator/report received a label-only correction after successful generation: X-min/X-max instead of viewpoint-dependent left/right. Its numerical facts are unchanged. First patch's exact-context failure changed nothing; fresh read verified this before a corrected patch was applied. See error log. Native receipts are untouched.

Key findings to route to producers/critic/QA:

- North main powder inside corners reduce the X-min mirror flank to **330.105 mm / 12.996 in**, X-max **352.520 mm / 13.879 in**. The earlier 17.746-inch raw X-min value included concealed wall behind IFC15803155. Both are narrower than nominal 16-inch Espresso stock; actual calibre, faces, joints/edges and assembly still prevent a cut-schedule approval.
- North lower powder flanks: X-min **228.330 mm / 8.989 in**, X-max **352.695 mm / 13.886 in**. Existing mirror/ceiling top Z **1.549399972 m**. South powder: X-min **408.492 mm / 16.082 in**, X-max **405.895 mm / 15.980 in**. See report for actual corner IFCs and near-ceiling qualifications.
- N2 current Ecostat is on low wall **IFC15501471**, not legacy host12459687. Its plate top is **74.7995 mm above the cap**, rear-most vertices **72.7191 mm above cap**. Confirmed model condition, concealed support unresolved; no fixture/wall change allowed.
- S4 valve is on west wall **IFC16428619** (+X), rail feet and shower-arm flange on east/shared wall **IFC16428814** (-X), despite stale legacy labels all citing front wall16428805. Current dry bar/counter contacts give essentially zero added-layer allowance. The precise rear-most coordinates are in the receipts; they are not actual mounting-hole details.
- S4 floor evidence is essentially flat. At the drain, floor polygon212 is Z **8.534399986 m**; modeled frame top is **3.39985 mm** and inner plate top **4.19998 mm** above it. No sloped pan/waterproofing/drain-flange assembly is established. The shared floor material's Capri name does not identify the room branch; use the material graph evidence.
- All nine rooms have 25/25 overhead and floor sample hits. Actual wall/corner/ceiling intersections invalidate whole-host heights as visible tile scope. Automatic source_tile_plane rows include adjacent-room geometry and untrimmed large intersections. Never use them as an assignment allowlist.
- Hidden original powder counters/basins are present in the historical static register; ineligibility is explicit. Do not mistake them for the active expressive shelf/counter. Current counter and soap-dish bearing geometry still needs finite review if prime requests it.

## Review and source state at the last frozen snapshot

`inputs/review_only/r02/INPUT_RECEIPT.json` records 34 exact source snapshots, each stable during capture and hash-matched. These are **not an accepted manifest**. Both frozen North secondary r03 visual-brief PNGs were visually inspected individually after a failed two-image batch. Their source cards are palette references, not native candidates or genuine face libraries.

Current proposals: N2 Cordova+Chalk / Dove; N3 Sage / Capri; N4 Bone horizontal / complete Clay vertical; North lower powder Reed / Bottega Topo; North main powder Espresso / new Terra Soft; S2 Dust Blue+Sand / Jasper+Sand; S3 Cordova+Sand / Sand+Jasper; S4 Clay / conditional Bone Ribbed plus flat Bone, separate held Anti-Slip pans; South powder Caliza / reserve Reed. Soreno withdrawn throughout. Earlier Carved rejected and retired; new Terra does not inherit that rejection or a PASS. See reconciliation matrix for exact scope.

Fully read independent critic REVISION_REVIEW_R02, timestamp 23:11:44 UTC: North compact r04 plus South secondary r03 **8 REVISE / 0 PASS**. Earlier scorecard **17 REVISE / 1 Carved composition REJECT / 0 PASS** remains historical. Newer North secondary/powder/S4 revision review was not received at this snapshot. Material QA timestamp 23:02:27 UTC reviewed earlier producer versions and gave **no whole-scheme PASS**; new Chalk/Capri/Topo/Jasper/Terra versions require fresh disposition. Deep Research: **STARTED / REPORT PENDING**. Source QA worker3 was sleeping at the last status. Critic requests controlled studies for image-dependent questions, but this is not permission; prime must authorize exact scope after the relevant review.

Source investigation completed: 12 exact public page captures, 15 original JPEG captures, every hash verified and image inspected. Exact URLs and classifications are in CANDIDATE_ASSET_REVIEW.md and `source_candidates/r01/`. Sand square is a distinct real source face. Soreno images were installed boards and are now historical. Cortar/ELM fragments are not complete rectangular face packs; Reed profile/pitch remains unverified. No calibrated material claim or invented variation. New products require review of authors' actual source evidence; do not recapture or replace supplied assets blindly.

## What remains held

No A/B native implementation or comparisons. No independent reopening of a derivative (none exists). No new full-room camera/render. No packed-resource validation of a candidate. No final owner approval or delivery upload. Those stages remain pending exact prime authorization and completed required review disposition. The next useful move is review coordination, not repeating successful native probes.

Central PROJECT_MEMORY updates are routed through prime because this worker cannot write outside its folder. Latest items to route: resolved two-image context truncation, corrected coordinate-side labels/exact-context patch failure, confirmed unresolved N2 plate support/legacy host discrepancy, and connector context ceiling. Distinguish existing model limitations from probe failures.

Continue with bounded reads, usually below 15 KB, and one image per call. Preserve exact original operation/session IDs. A successful command followed by output trouble is not permission to rerun it. No blocking waits beyond 60 seconds; if prime remains detached, state the gate and elapsed hold instead of repeatedly polling. This checkpoint is an interim continuity record, not a final deliverable or approval.
