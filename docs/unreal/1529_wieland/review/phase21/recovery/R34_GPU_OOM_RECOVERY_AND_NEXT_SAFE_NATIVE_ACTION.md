# 1529 Phase 21 | Unreal Engine 5.9 GPU/commit exhaustion — R34 recovery

**Observed crash:** November 16, 2026 approximately 12:02 Chicago time. Source: `D:\Unreal_Engine_Projects\Wieland1527 5.9\Saved\Logs\Wieland1527_3.log`, lines ~85372–85557 / crash folder `Saved\Crashes\UECC-Windows-DD16A5494995D187C7B5BEBEF324D2BB_0000`.

## Exact native error

`LogD3D12RHI: Adapter->CreateCommittedResource ... failed ... E_OUTOFMEMORY` followed by `D3D12Util.cpp:815 Out of video memory trying to allocate a rendering resource` on Background Worker #5.

At the crash Unreal logged **30,522.98 MB physical memory used / 1,370.90 MB free**, and **80,478.84 MB committed virtual memory used / 567.04 MB free** out of 81,045.89 MB. It is not defensible to attribute this solely to the 16 GB RTX 4080 VRAM: Windows system commit was also nearly exhausted. The pagefile on D: is approximately 48 GB allocated, while current available D: disk capacity is approximately 4.5 GB. GPU memory seen free after crash is not the historical allocation budget.

Other relevant native resource allocations listed near the crash: Virtual Shadow Map physical page pool ~512 MiB, distance-field brick texture ~256 MiB, TSR history color ~143 MiB. These are context, not proven individual root cause. Background distance-field mesh builds had just completed. A recent exploratory console GLB import generated several mesh/material assets but had **no verified named asset saves** and is not to be counted as imported or placed.

## Crash recovery snapshot (created before any further editor operation)

`recovery/R33_PRE_RECOVERY_SAVED_MAP_SNAPSHOT_20261116/` includes independent verified SHA256 copies of all five saved Phase21 `.umap` packages (13,011,605 bytes total), `R33_SNAPSHOT_MANIFEST.json`, and a filtered crash-log excerpt. Current original production map and four original interior source `.umap` SHA256s **all match** the pre-crash R12 baseline. The snapshot did **not** overwrite originals, edit content, restart Unreal, save all, or touch the protected unrelated R15 glass materials.

Last independently accepted native furnishing receipts:
- `placement/R22_ACTUAL_NEW_BEDROOM_AND_HIDE_NATIVE_READBACK.json`: 50 visible new bedroom actors; 195 original loose actors invisible.
- `placement/R31_FRACTIONAL_SPAWN_ROLLBACK_CLEAN_SAVE.json`: failed recent living/dining trial left zero residual new actors; named-save only North Penthouse copy after guard check; all 50 previous new furnishings and 195 source hides remained correct.
- `placement/R28_*` and `R29_*`: failed source-footprint test, rolled back before actor save.
- R32 attempted after the previous test; the Epic remote node disappeared due to crash. No accepted R32 native receipt or R32 named-save exists.

## First safe recovery actions

1. Treat the crashed UE PID 9468 as terminal, **never send further Python commands to it**. A newer visible UE editor instance has appeared after the crash; verify PID and active world via a **fresh read-only Epic remote handshake**, but only after memory stabilizes. Do not automatically relaunch or force-terminate either Unreal process.
2. A second headless Unreal instance launched with `/Game/Wieland1529/L_Site_M4` has been observed consuming **~12.55 GB private committed memory**. Confirm whether it is required and whether it has unsaved work *before asking the user to close it*. Do not forcibly kill it without owner confirmation. Running two full Unreal editors in 31 GB physical memory is a likely contributor.
3. Resolve Windows commit pressure before loading all four furnishing interiors. D: has very limited remaining free space for pagefile growth. Free safe space or use a drive with adequate capacity for a system-managed pagefile (system change requires the owner's OS decision/restart); do not shrink, delete, or move pagefile.sys blindly.
4. Relaunch or continue in a light editor world first. Disable viewport realtime or reduce preview rendering scalability / screen percentage for inspection; do not degrade final Phase20 render requirements. **Do not load all four furnished levels for mass GLB import**, mesh distance-field generation, and full-quality preview simultaneously. Stage imports into an empty/light map or dedicated folder, then load one copy level at a time for placement. Do not modify the original `/Game/Wieland1529/L_Site_M4` production world.
5. Run `r11_epic_non_focus_background_controller.py probe` (read only) and confirm correct PID/project/world, queue idle, no dirty maps before new native writes. Do not use Windows focus/keyboard automation. No `Save All`. Named-save only the Phase21 copy levels and newly imported Phase21 assets.
6. The intended new R32 living/dining/roof batch is **not accepted**. Inspect the R27 candidates for source-grounded fit; skip source-undersized/over-height replacements and partition installation into small, independently saved unit batches. The protected original maps should not change; compare SHA before/after.

**Do not automatically restore autosaves**: no newer Phase21 autosave matching the source-saved copies was found at the initial recovery scan. The five R33 backed-up saved maps are the recoverable baseline. Do not promote rejected Phase20 films or publish r3.
