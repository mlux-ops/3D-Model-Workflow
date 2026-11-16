# Phase 21 | 1529 N. Wieland — read this first (November 16, 2026)

## Source and release integrity

UE project: `D:\Unreal_Engine_Projects\Wieland1527 5.9\Wieland1527.uproject`. Preserved original production map: `/Game/Wieland1529/L_Site_M4`. Worktree: `E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03`.

**Current truthful state:** Phase 21 reference, source classification, furniture assets, and native-copy recovery are partially completed. **No full-unit furnished variant is accepted.** No 195-actor hide or new furnishings have been installed in the Unreal scene during the latest background-control phase. This document never treats a manifest or GLB as an actor placed in Unreal.

## Actual saved Unreal assets

| Asset | Observed disposition |
|---|---|
| `/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished` | SAVED `.umap`, 104,884 bytes, but streaming references to missing copies have not been re-validated after the crash |
| `.../InteriorCopies/L_W1529_NorthTriplex_P21` | SAVED through native EditorAssetLibrary; `.umap` 4,094,264 bytes; R07 receipt and SHA disk baseline |
| `.../InteriorCopies/L_W1529_SouthTriplex_P21` | MISSING on disk; requires native copy/save |
| `.../InteriorCopies/L_W1529_NorthPenthouse_P21` | MISSING on disk; requires native copy/save |
| `.../InteriorCopies/L_W1529_SouthPenthouse_P21` | MISSING on disk; requires native copy/save |

Source `L_Site_M4`, original four interior levels, `L_Trimless4in_R04`, and `L_Vegetation` are present and SHA256 inventoried in `recovery/R12_CRASH_RECOVERY_DISK_BASELINE.json`. **Never Save All**. Preserve dirty unrelated `MI_R15_Glass_Blue` and `MI_R15_Glass_Clear`. No scene purge; no unverified actor deletes.

## Non-focus-stealing Unreal execution (priority)

- The existing local MCP Python client `tools/ue_call.py` connects via HTTP to `127.0.0.1:8000/mcp`. It does not activate the Unreal window. **Current network owner PID 12868** (headless / no main window), and calls fail closed with "Editor is running a slow task", including the minimal read-only PID/world probe. Do **not** execute changes against this endpoint without a successful PID/world handshake; it is not the visible user editor.
- **Visible user editor PID 40432**. The separate Epic-supported PythonScriptPlugin `remote_execution.py` is installed but **not advertising a node in this running editor**, confirmed using both `127.0.0.1` and `0.0.0.0` discovery bind tests.
- The project `Config/DefaultEngine.ini` now includes the official **bRemoteExecution=True**, multicast `239.0.0.1:6766`, bind `127.0.0.1`, TTL 0 settings. Backups/receipts: `recovery/R10_DEFAULT_ENGINE_BEFORE_PY_REMOTE.ini` (private local rollback backup) and `R10_EPIC_PYTHON_REMOTE_NEXT_LAUNCH_CONFIG_RECEIPT.json`. No running session was restarted; settings are intended for the next normal launch. The same setting may be enabled from the running editor's **Project Settings > Plugins > Python > Enable Remote Execution**, which triggers native synchronization immediately without requiring console input.
- The background CLI `recovery/r11_epic_non_focus_background_controller.py` discovers Epic nodes and performs a **read-only process ID/world handshake before any action**. It uses zero Windows focus, input, or window operations. It currently exits with status `NO_REMOTE_NODE_ADVERTISING`, not a successful read-only verification.
- **Never use simulated console typing, WM_CHAR, window activation, or an extra Unreal Editor launch** as a substitute.

## Source-backed progress independent of the editor

- **Triplex B reference preserved:** `reference_native/` full-resolution native living/dining images and `design_reference/` real R14/R15 image contacts. Apply warm ivory, blonde oak, pale stone, curved lower sofas, restrained rust seating and black lines; disregard existing basement furniture aesthetically.
- **Furniture removal:** `existing_removal/SAFE_REVERSIBLE_HIDE_ALLOWLIST_ALL_R01.csv` identifies **195** exact loose-actor sources, while **58** ambiguous objects remain HOLD. Copy-level-only hide, current native actor validation, immutable before-state capture and named-save required. Protect all architecture, stairs, doors, casework, plumbing, appliances, lighting and glazing.
- **Building source geometry:** `unit_room_map/PHASE21_SOURCE_MANIFEST.json`, 12 original unit-floor records, 40 source furniture/functional anchor clusters, 18 bed anchors, 1323 fixed-source AABBs, 699 owner path camera centers and six source survey PNGs. Not certified room polygons or body clearances.
- **Native existing asset reuse:** `asset_library/R02_REUSABLE_NATIVE_FURNITURE_ASSET_CATALOG.json` identifies 25 physically present UE furnishing meshes, including sofas/chairs/beds/coffee tables/nightstands/rug/outdoor tables.
- **New decorations:** 16 original metre-scale GLBs in `asset_library/generated_glb_r01/`, PBR materials, checksums, sizes. All 16 independently loaded successfully in `trimesh`. They are **not imported into UE yet**.
- **Recovery script:** `recovery/r08_native_duplicate_remaining_copies.py` handles only the missing three copied interior levels by native `EditorAssetLibrary.duplicate_asset` and named saves, with source checksums, no source saves, no root save. This **has not run** because no correct editor background channel is active.

## Required native implementation sequence once a verified IPC connection exists

1. Read-only target PID/world probe using Epic `r11` (or an equivalent local MCP probe for the exact intended PID), with the editor idle and no native MRQ save/render. Refuse if not the correct live editor. The three missing maps must remain missing until a verified channel exists.
2. Execute R08, separately verify all four copy assets exist and saved on disk. Reopen/inspect the furnished root and its streaming levels to confirm **only Phase21 copies**, not original interior streams. If root still holds missing/old references, change and named-save **only** the furnished root.
3. Validate the live **195** exact actor source crosswalk against actors in copied levels. Save immutable copy-level pre-hide flags including component visibility and source mesh IDs. Hide only matched loose furniture in copies; leave all 58 ambiguous actors until source identity is resolved. Named-save copies only.
4. Place actual existing UE furniture meshes into verified room envelopes and roof; import any needed GLBs with confirmed metre/centimetre scale and pivots, check room support and circulation. Save only the Phase21 copy levels/material assets created in the Phase21 folder. Then capture real native stills and actor placement receipts.
5. Keep Phase20 R14/R17 sources, existing real native videos, protected trimless light level and roof tree hiding. No Phase20 r3 delivery or rejected video promotion until historical pathway/film acceptance gates are passed.

## Last audited control status

No qualifying non-invasive **command execution in PID 40432** has yet succeeded. This is a genuine editor connection blocker, not a request for another research phase. Any future report must distinguish new Unreal actor edits from scripts or off-editor assets.
