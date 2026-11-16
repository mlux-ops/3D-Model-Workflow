# 1529 N. Wieland — Phase 21 native implementation R23 (2026-11-16)

**Supersedes R12 connection/recovery HOLD.** Original production map and four original interiors are preserved. The present native UE5.9 Phase21 furnished master is **loaded and partially refurnished**; building-wide furnishing is not complete.

## Working editor and non-focus control — PASS

- Supported native endpoint: Epic UE 5.9 PythonScriptPlugin `remote_execution.py`, UDP loopback multicast `239.0.0.1:6766`, bind `127.0.0.1`, TTL 0, then internal command TCP connection.
- Background controller: `recovery/r11_epic_non_focus_background_controller.py`, passes read-only PID/world identity before running an optional file. The correction in R23 aggregates Epic's `output` log entries rather than just the `result` field.
- Verified user editor PID **9468** (not the separate headless MCP PID 12868). No simulated keyboard or console input, window activation, additional editor process, or Save All was used.
- The 1529 native map was loaded in the current editor **without bringing its window into focus**. Current world: `/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.L_W1529_Phase21_Furnished`.
- `recovery/R18B_NATIVE_LOADED_COPY_ACTOR_PROOF.json`: four correct interiors actor-loaded (NorthTriplex 761, SouthTriplex 773, NorthPenthouse 590, SouthPenthouse 428), 5,553 total actors at initial map load, **zero original unit interiors actor-loaded**. Native asset-registry master dependencies also contain the four Phase21 copies and no original unit levels.

## Recoveries and applied native scene changes

1. `recovery/R08_NATIVE_THREE_INTERIOR_COPY_RECOVERY.json`: the 3 formerly missing saved UE copied interior packages were recovered using native `EditorAssetLibrary.duplicate_asset` and individually named saves. Previously saved NorthTriplex copy retained. All 4 now exist on disk.
2. `existing_removal/native_r13/R13_UNMODIFIED_LIVE_COPY_FURNITURE_BEFORE.json`: immutable original component visibility readback for exactly **195** verified loose-furniture actors.
3. `existing_removal/native_r13/R13_COPY_FURNITURE_HIDE_NAMED_SAVE_RECEIPT.json`: **195** obsolete loose actors / **223** components set invisible, all four copied levels individually named-saved, protected source maps unchanged. The 58 ambiguous objects remain HOLD (casework/doors/millwork/fixtures must not be removed on generic category alone). Matching restoration script: `existing_removal/R14_RESTORE_EXACT_COPY_FURNITURE_VISIBILITY.py` (not executed).
4. `placement/R21_ACTUAL_BEDROOM_FURNISHING_NATIVE_RECEIPT.json`: **50 newly spawned, visible native furniture actors** (18 beds + 32 nightstands) fitted within original source furniture XY AABB and to floor datum, all four copied interior maps individually named-saved. Used existing original project UE mesh assets, not yet custom material refinement. Native per-unit counts: NorthTriplex **13**, SouthTriplex **13**, NorthPenthouse **12**, SouthPenthouse **12**.
5. `placement/R22_ACTUAL_NEW_BEDROOM_AND_HIDE_NATIVE_READBACK.json`: independent native readback **PASS_50_VISIBLE_NEW_195_HIDDEN_ORIGINALS**, no original residential interior actors loaded; SHA256s and sizes of four saved copies recorded.

No new roof deck furniture, finished living/dining arrangement, laundry/rec styling, Phase21 bespoke accessory GLB imports, or material/lighting refinement is claimed in this release. Phase21 furnished full-building visual and circulation acceptance remains HOLD until those are implemented and checked.

## Debugged scripts retained for audit

- First Phase21 map load completed but `World.get_editor_property('streaming_levels')` was unsupported in UE5.9. R18B instead proved live actor level ownership plus root asset-registry dependencies. The method failing **did not affect actual map load**.
- R19/R20 attempts at bedroom placement failed before any new copied level was saved (a tuple-index bug in an in-memory source extent variable); the attempted actor was destroyed and source maps unchanged. Corrected R21 succeeded with 50 new actors saved and R22 proved visibility/ownership.
- The current R23 code/receipts are versioned. Do not repeat R08, R13 or R21 operations blindly, as they now have saved scene changes and immutable receipts.

## Remaining priority scope

Full owner-directed styling: use `design_reference/` North/B Triplex first-floor living/kitchen palette as style reference, not existing basement furniture; populate real measured room positions across all 12 unit-floor associations and both penthouse roof decks. Sources: `unit_room_map/PHASE21_SOURCE_MANIFEST.json` (40 evidence zones, not proven room polygons), 195-actor `existing_removal/` allowlist and 58 holds, `asset_library/R02_REUSABLE_NATIVE_FURNITURE_ASSET_CATALOG.json` (25 verified project UE meshes), 16 verified original GLBs under `asset_library/generated_glb_r01/` (not imported). Extend with furniture, art, textiles, plants, appliances/fixture-protected accessories, and appropriate warm contemporary material instances *inside Phase21 only*. Check real door swing, walk/egress paths, floor support and furniture overlaps before owner acceptance. Capture actual UE native stills and new saved variant. Preserve Phase20 R14/R17 source native evidence, 4in recessed lighting, hidden roof tree and rejected film release HOLD; no r3 upload until accepted.

**Do not save source architecture, `/Game/Wieland1529/L_Site_M4`, original interior levels, or unrelated `MI_R15_Glass_Blue` / `MI_R15_Glass_Clear`; never Save All.**
