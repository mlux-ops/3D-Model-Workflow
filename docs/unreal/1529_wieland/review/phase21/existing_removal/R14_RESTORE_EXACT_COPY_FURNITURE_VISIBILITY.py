"""R14 Phase21 revert R13 exact copied actors to their immutable live saved visibility.

Not automatically executed. Refuses if any copied actor component mesh mismatches
or if current world / streams differ. Never touches original four interior maps.
"""
import unreal,json,hashlib,datetime,os
from pathlib import Path
ROOT=Path(r"E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21")
AREA=ROOT/"existing_removal"/"native_r13"
BEFORE=AREA/"R13_UNMODIFIED_LIVE_COPY_FURNITURE_BEFORE.json"
AFTER=AREA/"R13_COPY_FURNITURE_HIDE_NAMED_SAVE_RECEIPT.json"
OUT=AREA/"R14_COPIED_FURNITURE_VISIBILITY_RESTORE_RECEIPT.json"
MASTER="/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished"
LEVELS={name:"/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_"+name+"_P21" for name in ("NorthTriplex","SouthTriplex","NorthPenthouse","SouthPenthouse")}
if OUT.exists():raise RuntimeError("HOLD: R14 immutable restore receipt already present")
if not BEFORE.exists() or not AFTER.exists():raise RuntimeError("HOLD: live prehide/apply receipts missing")
before=json.loads(BEFORE.read_text(encoding="utf-8"))
applied=json.loads(AFTER.read_text(encoding="utf-8"))
if before.get("actor_count")!=195 or applied.get("status")!="APPLIED_AND_FOUR_COPIED_LEVELS_NAMED_SAVED":
    raise RuntimeError("HOLD: R13 not accepted; restoration would be unjustified")
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_path_name().split(".")[0]!=MASTER:raise RuntimeError("HOLD: wrong world")
actors={a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
restores=[]
for row in before["entries"]:
 a=actors.get(row["copy_path"])
 if not a or a.get_actor_label()!=row["label"]:
     raise RuntimeError("HOLD: copied actor missing or identity changed "+row["copy_path"])
 components={c.get_name():c for c in a.get_components_by_class(unreal.StaticMeshComponent)}
 for cdata in row["components"]:
     c=components.get(cdata["name"])
     if not c:raise RuntimeError("HOLD missing component")
     m=c.get_editor_property("static_mesh")
     if not m or m.get_path_name()!=cdata["mesh"]:raise RuntimeError("HOLD unexpected source mesh")
     restores.append((c,bool(cdata["visible_before"])))
if len(restores)<195:raise RuntimeError("HOLD invalid original state")
for c,val in restores:
 c.set_visibility(val,True)
for level in LEVELS.values():
 if not unreal.EditorAssetLibrary.save_asset(level,only_if_is_dirty=False):
    raise RuntimeError("HOLD: copied level did not named-save after restore "+level)
out={"schema":"phase21.r14.copy_furniture_restore.v1","pid":os.getpid(),
 "utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"RESTORED_ALL_195_COPY_ACTOR_VISIBILITY_STATES",
 "restored_components":len(restores),"world":MASTER,"saved_copies":list(LEVELS.values()),
 "prehide_sha256":hashlib.sha256(BEFORE.read_bytes()).hexdigest(),
 "source_asset_saves":0,"SaveAll":False,"original_scene_maps_saved":False}
OUT.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print("R14_ALL_COPIED_FURNITURE_RESTORED "+str(OUT))
