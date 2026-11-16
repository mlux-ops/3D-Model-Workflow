"""Phase21 R08: guarded Unreal-native recovery of the three missing copied interiors.

Execute only through an authenticated background MCP Python connection to the correct
Unreal Editor PID; no foreground UI or console. Does not touch originals or variant root.
"""
import unreal, hashlib, json, datetime, os
from pathlib import Path

BASE=Path(r"E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery")
PROJECT=Path(r"D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529")
OUT=BASE/"R08_NATIVE_THREE_INTERIOR_COPY_RECOVERY.json"
ASSET_ROOT="/Game/Wieland1529"
TARGET_ROOT=ASSET_ROOT+"/Furnishing/Phase21/InteriorCopies"
SOURCES=(
  ("SouthTriplex","L_W1529_SouthTriplex"),
  ("NorthPenthouse","L_W1529_NorthPenthouse"),
  ("SouthPenthouse","L_W1529_SouthPenthouse"),
)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError("HOLD output already exists; do not overwrite")
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world:raise RuntimeError("HOLD: no current editor world")
before_world=world.get_path_name()
allowed=("/Game/Wieland/R15_Landscape/L_R15_Production.L_R15_Production",
         "/Game/Wieland1529/L_Site_M4.L_Site_M4")
if before_world not in allowed:
    raise RuntimeError("HOLD: unexpected current level, cannot safely recover assets:"+before_world)
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():
    raise RuntimeError("HOLD: native MRQ job active; refuse simultaneous save")
root_map=PROJECT/"Furnishing"/"Phase21"/"L_W1529_Phase21_Furnished.umap"
if not root_map.exists():raise RuntimeError("HOLD: furnished variant root not saved")
original_map=PROJECT/"L_Site_M4.umap"
if not original_map.exists():raise RuntimeError("HOLD: missing original master")
originals={original_map:str(sha(original_map))}
jobs=[]
for unit,name in SOURCES:
  source=ASSET_ROOT+"/Interiors/Levels/"+name
  target=TARGET_ROOT+"/"+name+"_P21"
  src_file=PROJECT/"Interiors"/"Levels"/(name+".umap")
  tgt_file=PROJECT/"Furnishing"/"Phase21"/"InteriorCopies"/(name+"_P21.umap")
  if not src_file.is_file() or not unreal.EditorAssetLibrary.does_asset_exist(source):
      raise RuntimeError("HOLD: original interior source missing "+unit)
  if tgt_file.exists() or unreal.EditorAssetLibrary.does_asset_exist(target):
      raise RuntimeError("HOLD: copy already exists; fresh readback needed "+unit)
  original=str(sha(src_file)); originals[src_file]=original
  jobs.append({"unit":unit,"source":source,"target":target,"source_file":str(src_file),"target_file":str(tgt_file),"source_sha_before":original})
results=[]
result={"schema":"phase21.r08.saved_copies_recovery.v1","pid":os.getpid(),
  "time_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "world_before":before_world,"operations":[],"source_unchanged":None,
  "save_all_calls":0,"source_map_saves":0,"protected_mi_saves":0,
  "variant_root_save_performed":False,"status":"INCOMPLETE_NOT_ACCEPTED"}
try:
  for job in jobs:
    obj=unreal.EditorAssetLibrary.duplicate_asset(job["source"],job["target"])
    if not obj:raise RuntimeError("HOLD: native duplicate rejected "+job["unit"])
    exists=bool(unreal.EditorAssetLibrary.does_asset_exist(job["target"]))
    saved=bool(unreal.EditorAssetLibrary.save_asset(job["target"],only_if_is_dirty=False)) if exists else False
    target_file=Path(job["target_file"])
    rr=dict(job)
    rr.update({"asset_exists":exists,"named_save_ok":saved,"file_exists":target_file.is_file(),
      "bytes":target_file.stat().st_size if target_file.is_file() else 0,
      "target_sha":sha(target_file) if target_file.is_file() else None})
    results.append(rr)
    if not (rr["asset_exists"] and rr["named_save_ok"] and rr["file_exists"]):
      raise RuntimeError("HOLD: copy failed native save "+job["unit"])
  result["status"]="THREE_COPIES_SAVED_AWAIT_VARIANT_LOAD_AND_STREAM_READBACK"
except Exception as e:
  result["error"]=repr(e)
finally:
  result["operations"]=results
  result["source_unchanged"]=all(f.exists() and sha(f)==h for f,h in originals.items())
  result["world_after"]=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
  if result["world_after"]!=before_world:
    result["status"]="HOLD_WORLD_SWITCHED"
  if not result["source_unchanged"]:
    result["status"]="HOLD_ORIGINAL_SOURCE_CHANGED"
  OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"receipt":str(OUT),"pid":result["pid"],"status":result["status"],
 "saved":len(results),"source_unchanged":result["source_unchanged"],
 "world_after":result["world_after"]},indent=2))
if result["status"]!="THREE_COPIES_SAVED_AWAIT_VARIANT_LOAD_AND_STREAM_READBACK":
  raise RuntimeError("R08 not accepted; see receipt "+str(OUT))
