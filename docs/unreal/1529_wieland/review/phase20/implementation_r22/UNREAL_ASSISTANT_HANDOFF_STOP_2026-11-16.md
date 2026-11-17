# 1529 N. Wieland — Unreal in-app assistant handoff (STOP WORK)

Recorded November 16, 2026, approximately 20:19 America/Chicago. Owner requested STOP WORK and record a portable handoff for continuation on a different computer. This is a documentation checkpoint: no further Unreal/editor commands, process control, renders, saves, or scene edits were performed after this request.

## 1. Immediate status — live render on original PC

At the last READ-ONLY observation, the sole visible UnrealEditor.exe PID 12216 was responsive and displayed Movie Pipeline Render (Preview), job **32% completed**. Actual South R23 Movie Render Queue output contained **1,675 / 5,215 native 1920x1080 PNG frames**, from frame.0000.png through frame.1674.png, totaling 2.84 GB. The active render was NOT stopped or interrupted. It may continue to progress on the original PC after this checkpoint. Do NOT assume those 1,675 frames are the final count. No finished new R23 MP4 existed at that observation.

Original PC native output:
H:\Wieland1529_Phase20_FrameArchive\South_R23_Furnished_3F_4F_Roof_Native_20261116

Launch receipt:
docs/unreal/1529_wieland/review/phase20/implementation_r22/R25_SOUTH_R23_FURNISHED_NATIVE_RENDER_LAUNCH.json

Do not relaunch a duplicate MRQ while the original session may still be rendering. Do not terminate the original editor solely to make a handoff; completed native frames are valuable.

## 2. Source project — transfer entire UE project, not just Git

Original Windows Git workspace:
E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03

Original native Unreal Engine 5.9 project:
D:\Unreal_Engine_Projects\Wieland1527 5.9\Wieland1527.uproject

Current Git commit: 60f7925f ("Launch furnished South R23 native render and implement North R24 stair path").

The repository source/receipts live under docs/unreal/1529_wieland. The native project Content folder has .umap/.uasset maps, materials, meshes and sequence assets NOT carried by Git. Transfer the whole .uproject + Content + Config + needed Plugins and external dependencies to the new computer. DerivedDataCache and Intermediate generally regenerate; do not drop actual native sources. Copy the H: render PNGs separately if doing the video encoding on the new PC.

### Phase21 furnished model

Protected original production level:
/Game/Wieland1529/L_Site_M4

Current furnished master:
/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished

Four saved copied interiors:
/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthTriplex_P21
/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthTriplex_P21
/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21
/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthPenthouse_P21

Last accepted Phase21 saved-map checkpoint: 553 new furniture/decor actors (383 earlier + 170 later); 195 old loose-furniture actors reversibly hidden; 14 existing scoped furniture-material overrides; 58 ambiguous source elements protected/HOLD. Source originals were not altered.

Portable saved map checkpoint:
docs/unreal/1529_wieland/review/phase21/recovery/R120_POST_553_P21_SAVED_MAPS_CHECKPOINT_20261116/R120_SAVED_P21_MAPS_MANIFEST.json

Read:
docs/unreal/1529_wieland/review/phase21/PHASE21_AGENT_READ_ME_FIRST_R121.md

## 3. Actual installed walkthrough assets

Three saved native UE5.9 LevelSequences in:
/Game/Wieland1529/Furnishing/Phase21/Walkthroughs/

- LS_P21_North_R22_B1F2F_Furnished — 6,714 camera frames at 30fps; 223.80 seconds.
- LS_P21_South_R22_3F_4F_Roof_Furnished — 5,215 frames at 30fps; 173.83 seconds.
- LS_P21_South_R23_3F_4F_Roof_Smooth — preferred/latest South, 5,215 frames; 173.83 seconds. Original 4F/roof landing backtracks removed. This sequence is the CURRENT native MRQ source.

Original R14/R15 paths, files and rejected-film release holds remain intact. Native asset snapshots (3 .uasset files, approximately 4.30MB) are copied under:
docs/unreal/1529_wieland/review/phase20/implementation_r22/recovery/R23_NATIVE_FURNISHED_WALKTHROUGH_SEQUENCES_20261116/

Those .uasset backups are UNTRACKED by Git; do not rely solely on Git transfer.

Read the native receipts:
docs/unreal/1529_wieland/review/phase20/implementation_r22/R22N2_NORTH_NATIVE_SEQUENCE_SAVED_RESULT.json
docs/unreal/1529_wieland/review/phase20/implementation_r22/R22S3_SOUTH_NATIVE_SEQUENCE_SAVED_RESULT.json
docs/unreal/1529_wieland/review/phase20/implementation_r22/R23S2_SOUTH_SMOOTH_NATIVE_SEQUENCE_SAVED_RESULT.json
docs/unreal/1529_wieland/review/phase20/implementation_r22/PHASE20_R23_IMPLEMENTATION_READ_ME_FIRST.md

### Source route JSONs

Located in docs/unreal/1529_wieland/owner_review/paths/ :
- North Triplex R22 Furnished Basement First Second.json
- South Penthouse R22 Furnished Third Fourth Roof.json
- South Penthouse R23 Furnished Smooth Landings.json
- North Triplex R24 Furnished Smooth Stair Landings.json

IMPORTANT: newer **North R24 is only a source JSON route**, NOT yet installed as a native UE LevelSequence. It removes old source backtrack indices 131,132,137; 276 source points, 6,714 frames and the same 223.8-second duration. R26_NORTH_R24_FURNISHED_NATIVE_SEQUENCE_BUILD.py was prepared but NOT executed while South render was active. Install it as a NEW named UE LevelSequence when the renderer is idle. Never overwrite R22 or any original owner path.

## 4. Current film production and next actions

Current South R23 native source: 5,215 PNG images expected at full 1920x1080, 30fps. Source duration 173.83 seconds; final H.264 movie requirement is CONSTANT 23fps with unchanged duration.

Prepared, but NOT executed finalization tools:
- review/phase20/implementation_r22/R29_SOUTH_R23_NATIVE_RENDER_FINISH_AND_RESTORE.py — must run in SAME original Python/editor process after MRQ ends, since it needs in-memory unreal._phase20_R25_render_state to restore original render CVars. Do NOT blindly run on the new computer or after process restart; restore saved CVars from source if that state is unavailable.
- review/phase20/implementation_r22/R30_SOUTH_R23_ENCODE_NATIVE_FRAMES_TO_23FPS.py — expects exactly 5,215 PNGs, original H: input path, old PC ffmpeg executable path, and R29 completion receipt. Adapt these paths on the new PC, confirm complete images, then encode and ffprobe actual 1920x1080 H.264 23/1 fps. Only claim a completed MP4 after verifying it exists.

No new accepted 23fps South R23 film yet. Do not publish prior rejected footage or final r3 Drive package.

### True physical geometry HOLDs (do not fake a pass)

- North basement-to-first stair: native R17/R18 found actual Wall114 body collision and uncertain stair tread support. Do not move the body camera through guessed floor/stair coordinates.
- North first-to-second stair: R24 removes source backtracks but human-body path remains unverified. It is not a safety clearance certificate.
- North rear bath: original path 165->166->167 intersects a combined modeled door/jamb, with no independently hinged/open leaf. Do not rotate the whole imported wall/door assembly or pretend a door is open.
- South R23: two small direct model-supported landing endpoint splices remove reverse motion, but full human capsule clearance has not been independently certified.
- Do not re-edit protected 4-inch recessed lighting, IES source components, roof-tree treatment, source architecture, or unrelated R15 glass materials.

## 5. New-PC Unreal assistant instructions

Work from the full copied Unreal 5.9 project. Confirm saved assets actually exist before any write. Prioritize direct IMPLEMENTATION and the film, not unrelated audits or performance campaigns. Use in-app Unreal assistant's supported native editor API for non-invasive automation; avoid simulated keys, console typing, foreground focus, multiple Unreal processes or editor restarts. Save only the exact intended new assets by name. NEVER use Save All.

Keep only one copied interior loaded when editing if practical: the old machine suffered a D3D12 E_OUTOFMEMORY failure with two Unreal processes, low Windows commit headroom and full furnished master load. Set the viewport Unlit if convenient; Movie Render Queue lighting is independent. Do not interpret the old editor PID 12216, installed local bridge or absolute H:/D:/E: paths as applicable to the new PC.

Proceed without duplicate work:
1. Let the original South R23 Movie Render Queue complete, or transfer its complete 5,215-frame archive when finished. Do not start a duplicate film unnecessarily.
2. Transfer native project and this workspace/receipts plus .uasset backup and H: frame archive separately. Confirm Phase21 furnished master and four interior copies reference the copies, not originals.
3. Finish genuine South R23 H.264 1080p constant 23fps from complete native frames; keep it review/HOLD until owner acceptance.
4. When no MRQ is active, install the newer North R24 route as its own native UE LevelSequence (prepared script R26).
5. Resolve physically source-backed stair/door constraints before declaring a North path walkable or final video releasable.

The owner specifically said to STOP work here and RECORD for handoff. This document is the stopping point. No new Unreal operations followed the stop request.
