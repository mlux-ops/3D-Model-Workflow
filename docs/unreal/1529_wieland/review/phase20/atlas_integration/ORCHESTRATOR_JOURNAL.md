# Phase 20 atlas integration — prime journal

Working tree: `claude/1529-wieland-scene-plan-e84a03`.
Project: `D:/Unreal_Engine_Projects/Wieland1527 5.9/Wieland1527.uproject`.
Authoritative task: `docs/unreal/1529_wieland/ATLAS_REVIEW_AND_8_AGENT_HANDOFF.md`.
Scope: full four-block surroundings with Schiller-to-North photographic subset. Source atlas private/read-only.

| Step | State | Scope | Result/evidence |
|---|---|---|---|
| A00 | DONE | Read task, inspect repository, historical checkpoint and atlas; allocate seven exclusive worker folders | Seven assigned (identity, four zones, evidence QA, acceptance QA); initial read-only repo status includes preexisting untracked media; preserved |
| A01 | DONE | Live UE5.9 read-only baseline, active-job reconciliation and full actor/asset/transform/material/visibility snapshot for workers | 5,181 actors; 682 visible NDF; 180 visible NS; 0 dirty map/content packages; no export errors. Full snapshot `ue_snapshot_20261115.json`, SHA256 `6a0ea9a333456e0ae56976f2987daff737a812a376152d441de510fad3b3de91`. Workers received full path |
| A02 | PENDING | Physical building crosswalk and immediate-neighbor identity verdict | Await identity worker, separate 1525/1527 and 1533-1537 |
| A03 | PENDING | Pilot architecture translation and independent evidence/geometry reviews | Two immediate neighbors, dated W8 and one Wells frontage |
| A04 | PENDING | Native serial atlas integration; preserve 682-facade/180-street baseline and all variants | Only if pilot passes |
| A05 | PENDING | Fresh Phase20 N11–N14 final 1080p views/panorama, D1 1024-sample still, grazing views, frame/video-memory profile | Only after integration passes |
| A06 | PENDING | Seven owner-requested videos and frame/duration/format inspections | Grade Level first; model final |
| A07 | PENDING | r3 local+Drive package, evidence and full absolute-path hash inventory | Verify content before superseding r2 |
| A03a | DONE | Fresh current-asset 1533 roof XY material neutral pilot capture at 1920x1080 | `pilot_postfix/1533_roof_post_xy_atlas_pilot_realtime.0000.png` 3,540,780 bytes, rendered from live current `MI_Neighbour1533_Roof`, after prior XY material fix. Visual inspection at 960x540 shows *no* former vertical repeated bands; current roof has nearly uniform matte bitumen. Receipt `pilot_postfix/pilot_receipt.json` 1920x1080, realtime 8 samples, saved, no render error; state restored Nanite mode 0, append 10000, pre-exposure 4. No mesh/material/level asset modification. Existing dated screenshot with bands was pre-fix. Independent source and acceptance worker review requested |
| A03b | PENDING | Fresh 1448 Wieland photo-to-geometry comparison | Worker Wieland South confirms original NDF_785705 generic 36 rectangular windows/3987 triangles versus source 1448 THREE limestone-trimmed lower semicircular arches. Before edit, capture current actor from camera (11650,-600,900) toward (11690,1804,750) via named native new `pilot_postfix/1448_street_pre_copy_realtime.0000.png` (no overwrite). Preserve surveyed dimensions, original mesh, and exact actor labels |
| A03c | PENDING | Clear temporary-render-induced dirty flag on site map without a save | Before and after pilot camera: actor count 5,181, zero `TEMP_truth_camera` live, map /Game/Wieland1529/L_Site_M4 dirty solely from spawn/destroy temporary render camera. Use exact `EditorAssetSubsystem.set_dirty_flag(world, False)` only after verifying actor/camera parity and then read back zero dirty maps. Do not save map or edit any actor |

Rules: prime sole editor writer and committer; workers only write their own atlas_integration subfolders. Before each editor/render/delivery mutation mark a journal step PENDING and commit exact paths. No Save All, no production-map/Datasmith mutations, no editor restart/close, no source-photo textures or unlicensed republication, no memory-trigger cancellation. Read back and restore modified settings. Never infer actual demolition from permit status.
