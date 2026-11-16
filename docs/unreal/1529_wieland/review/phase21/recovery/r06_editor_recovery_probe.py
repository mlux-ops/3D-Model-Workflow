"""Read-only Phase21 crash/restart preflight; do not save or modify Unreal."""
import unreal
import json
import datetime
from pathlib import Path
base=Path(r"E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery")
root="/Game/Wieland1529"
source=["NorthTriplex","SouthTriplex","NorthPenthouse","SouthPenthouse"]
files=[root+"/L_Site_M4",root+"/Furnishing/Phase21/L_W1529_Phase21_Furnished"]
for x in source:
    files.append(root+"/Interiors/Levels/L_W1529_"+x)
    files.append(root+"/Furnishing/Phase21/InteriorCopies/L_W1529_"+x+"_P21")
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
records=[]
for path in files:
    try:
        exists=bool(unreal.EditorAssetLibrary.does_asset_exist(path))
        asset=unreal.EditorAssetLibrary.find_asset_data(path)
        records.append({"path":path,"asset_exists":exists,"asset_data_valid":bool(asset and asset.is_valid())})
    except Exception as e:
        records.append({"path":path,"error":repr(e)})
try:
    streaming=[str(x.get_world_asset_package_f_name()) for x in world.get_editor_property("streaming_levels")]
except Exception as e:
    streaming=["ERR: "+repr(e)]
try:
    actor_count=len(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())
except Exception as e:
    actor_count="ERR: "+repr(e)
report={"schema":"phase21.r06.native_crash_restart_preflight.v1","time_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"world":world.get_path_name() if world else None,"actor_count":actor_count,"streaming":streaming,"assets":records,"mutations":0,"scene_saves":0}
out=base/"R06_NATIVE_EDITOR_RESTART_PREFLIGHT.json"
if out.exists(): raise RuntimeError("Refusing to overwrite existing preflight receipt")
out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print("PHASE21_PREFLIGHT_SAVED "+str(out))
