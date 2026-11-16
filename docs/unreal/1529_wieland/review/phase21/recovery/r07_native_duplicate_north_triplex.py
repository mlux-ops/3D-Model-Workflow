"""One guarded UE5.9 asset duplicate/save. Never save original maps or unrelated material assets."""
import unreal
import json
import datetime
from pathlib import Path

OUT=Path(r"E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery\R07_NORTH_TRIPLEX_NATIVE_DUPLICATE_RECEIPT.json")
SOURCE="/Game/Wieland1529/Interiors/Levels/L_W1529_NorthTriplex"
TARGET="/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthTriplex_P21"
PROJECT=Path(r"D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529")
TARGET_FILE=PROJECT/"Furnishing"/"Phase21"/"InteriorCopies"/"L_W1529_NorthTriplex_P21.umap"
if OUT.exists() or TARGET_FILE.exists() or unreal.EditorAssetLibrary.does_asset_exist(TARGET):
    raise RuntimeError("HOLD: R07 target already present; no overwrite")
if not unreal.EditorAssetLibrary.does_asset_exist(SOURCE):
    raise RuntimeError("HOLD: source map missing")
before_world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if before_world.split(".")[0] != "/Game/Wieland/R15_Landscape/L_R15_Production":
    raise RuntimeError("HOLD: active world changed; re-preflight required")
new_obj=unreal.EditorAssetLibrary.duplicate_asset(SOURCE,TARGET)
if not new_obj:
    raise RuntimeError("HOLD: duplicate_asset returned no asset")
exists_after=bool(unreal.EditorAssetLibrary.does_asset_exist(TARGET))
saved=bool(unreal.EditorAssetLibrary.save_asset(TARGET,only_if_is_dirty=False)) if exists_after else False
file_exists=TARGET_FILE.exists()
report={
 "schema":"phase21.r07.crash_recovery_native_single_duplicate.v1",
 "utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "source":SOURCE,"target":TARGET,
 "world_before":before_world,
 "world_after":unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name(),
 "duplicate_object":new_obj.get_path_name(),
 "asset_exists":exists_after,
 "named_target_save_success":saved,
 "target_file":str(TARGET_FILE),"file_exists":file_exists,
 "file_bytes":TARGET_FILE.stat().st_size if file_exists else 0,
 "source_modified":False,"save_all_called":False,
 "protected_materials_saved":False
}
OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
if not (exists_after and saved and file_exists):
    raise RuntimeError("HOLD: duplicate not fully persisted: "+str(report))
print("PHASE21_R07_NORTH_DUPLICATE_SAVED "+str(TARGET_FILE))
