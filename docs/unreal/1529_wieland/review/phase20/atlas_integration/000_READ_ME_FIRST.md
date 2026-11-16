# Four-block atlas integration — live handoff (15 November 2026, Chicago)

## Read order
1. This file; then `ORCHESTRATOR_JOURNAL.md`.
2. `identity/OWNERSHIP_AND_CONDITION_RULINGS.md` and `identity/physical_identity_crosswalk.csv`: physical ownership and source holds.
3. The four geographic zone reports: `wieland_north/ARCHITECTURE_AND_GEOMETRY.md`, `wieland_south/ARCHITECTURE_AND_QC_HANDOFF.md`, `wells_north/NORTH_WELLS_ARCHITECTURE_SCHEDULE.md`, `wells_south/SOUTH_WELLS_ARCHITECTURAL_REVIEW.md`.
4. `wieland_north/PILOT_RECIPES.md`, `wieland_north/ARCH_NATIVE_MESH_AUDIT.md`, `wieland_south/NDF_785705_ARCH_PILOT_VERDICT.md`.
5. `evidence_qa/EVIDENCE_MATERIAL_QA.md` and `acceptance/ACCEPTANCE_HANDOFF.md`; the machine gates are in `acceptance/release_gates.json`, with validator `acceptance/validate_acceptance.py`.
6. Original task `../../ATLAS_REVIEW_AND_8_AGENT_HANDOFF.md`, `../../PLAN.md`, `../../phase20_results.md`, `../../phase20_nearby_detail_results.md`.

## Scope and executed state

Prime and seven separate research/QA workers worked in one run, with only prime calling the UE editor. Atlas source photos remain in the original private Downloads folder; this repository output stores factual architectural observations, source IDs, URLs, SHA-256 and locally rendered Unreal pilot frames, no copied atlas photographs.

- Source census: **134** 2025 City building footprint rows, split **Wieland South 37 / Wieland North 29 / Wells South 33 / Wells North 35**. City-to-County direct evidence confirms only **four** immediate/project-footprint identities; **71** are approximate centroid candidates and **59** are unmatched. Neither the 134 GIS polygons nor the 25 atlas frontage pages are certified 2026 physical façades.
- **Both true project neighbors identified and already modeled:** 1525 N Wieland = City 306143/County 781632; 1533–1537 N Wieland = one continuous building City 815229/County 780226. Historical 1527/1531 (County 781331/781075) remain hidden and under physical-demolition condition hold. Designed 1529 Wieland remains in Unreal; separate 1529 Wells included in atlas.
- Base read-only UE 5.9 export `ue_snapshot_20261115.json`: **5,181 actors**, **682 effective detailed NDF façade actors**, **180 effective NS street elements**, no source-read errors, no dirty packages at export, and no effective duplicate exact-ID NDF/ND/P17/SB shells in acceptance validator. SHA256 `6a0ea9a333456e0ae56976f2987daff737a812a376152d441de510fad3b3de91`.
- Native mesh review ACCEPTS existing **six curved limestone arches** in 1533, upper glass/window divisions, material separations, roof Z=**1364.14 cm**, and the separate **32-triangle** measured roof features on 1525; no duplicate arch or full-roof lifting permitted. The current post-XY roof screenshot `pilot_postfix/1533_roof_post_xy_atlas_pilot_realtime.0000.png` 1920x1080 confirms archived streaks from earlier pre-fix preview no longer appear. Independent evidence and acceptance reviewers agree *the particular old streaking defect* is resolved, but full source-identity and alternative-view optical acceptance remains conditional.
- **1448 N Wieland material architectural mismatch OPEN:** the photographed address-backed front has *three pale-stone-trimmed semicircular lower windows*. Current NDF_785705 native asset has **37 rectangular glass quads and zero arch heads**, 36 procedurally placed windows/one generic door, 3,987 triangles. Street-eye baseline `pilot_postfix/1448_street_pre_copy_realtime.0000.png` is saved. A **new copied facade asset** must pass measured controls and variant/QA before adoption; source photo alone does not establish absolute arch centers/radius/grade.
- Source photograph reuse rights are not cleared; 2026 condition gaps (1527,1531, Wells 1446 and 1520–1532 among others) remain unresolved. The original atlas and third-party photos must not be embedded in UE textures or r3.

## Release status and editor condition

**Phase 20 N10 DONE only; Phase 20 N11–N14, seven requested owner videos, and r3 local/cloud delivery are PENDING.** `acceptance/acceptance_results.json` reports **16 baseline PASS, 32 future PENDING, zero FAIL, release HOLD** before final atlas import and outputs. The archived r2 package remains valid; no supersession and no r3 cloud upload have been claimed.

**Editor clean checkpoint restored:** native pilot temporary cameras originally left the **working** `/Game/Wieland1529/L_Site_M4` map marked dirty. Prime verified **5,181/5,181 fully identical actors with zero component/transform/material/visibility differences**, zero remaining temporary cameras, and no other dirty packages. The editor's dirty-flag API could not clear a level, so after a committed PENDING journal and strict preflight the prime executed **one named `LevelEditorSubsystem.save_current_level()`** for exactly that working map. Native readback reported `saved:true`, **zero dirty maps and zero dirty content packages**, still 5,181 actors. The prohibited `L_R15_Production`, Datasmith and Save All were not touched. Do not initiate another temporary-camera render without journaling a targeted, readback-verified named cleanup.

## Delivery and scripts

- Current project: `D:/Unreal_Engine_Projects/Wieland1527 5.9/Wieland1527.uproject`; active level `/Game/Wieland1529/L_Site_M4`.
- Main worktree: `E:/Claude/3D-Model-Workflow/.claude/worktrees/1529-wieland-scene-plan-e84a03`.
- Current native dry-run/preview tool: `../../tools/atlas_pilot_capture.py`; review helper `make_review_thumbnails.py`. Temporary camera can mark map dirty; inspect and resolve before further capture.
- Final still/landmark/profile script: `../../tools/nearby_final_checks.py` plus `../../tools/nearby_final_media.py`, guarded by actual post-integration acceptance. Owner video script `../../tools/nearby_owner_video.py` follows `owner_review/paths/RENDER_REQUEST` and must render Grade Level first, then the remaining six paths, checking 8,173 planned frames total.
- `../../tools/phase19_package_r3.py` now hard-fails if any one of the exact seven videos is missing, refused, wrong path SHA, wrong aggregate frames or wrong H.264 1920x1080 30fps decoded output. Missing `delivery/owner_videos_result.json` is currently an intentional release HOLD. Provider-side Google Drive metadata and content must be verified separately; F: Drive sync readback alone does not prove cloud delivery.

## Next mechanical gates

1. Current level was restored clean by targeted named working-map save after proving zero actor differences; confirm current scene again before any further native import or render.
2. Complete 1448 copy-only source-based candidate mesh and compare to native original, current street view, grade, party wall, flat-roof datum; do not edit existing mesh or material slots without matched source evidence.
3. Reconcile any other photographic façade modifications **only for positively identified** physical buildings, preserve high-confidence native measured geometry and uncertain 2026 condition holds, then post-integration export actor/material/variant/surrounding state for acceptance.
4. Finish N11–N14 *after* geometry/material validation. Review stills/panorama labels/1024-sample D1/profile; then render all seven owner paths; decode MP4s and hash the source paths; assemble and provider-verify r3.
5. Maintain exact-path commits and `PROJECT_MEMORY.md` error log; regenerate `FILES_WRITTEN.csv` via `../../tools/recovery_file_inventory.py` once release files actually exist.
