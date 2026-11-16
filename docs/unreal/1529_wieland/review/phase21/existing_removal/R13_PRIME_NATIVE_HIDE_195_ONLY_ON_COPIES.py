"""R13 Phase21 ONLY: exact 195-actor copy-level reversible native hide, no source edits.

NOT automatically executed. Requires separately verified Epic remote Python identity,
all 4 saved duplicate interiors STREAMED in the saved Phase21 furnishing world.
For every unit, fail closed unless ALL source actor identities and component meshes match.
Create an immutable pre-hide receipt before any scene modification. No Save All.

Use with R11 remote background client ONLY once all native project recovery gates pass.
"""
from __future__ import annotations
import unreal
import csv,json,hashlib,os,datetime
from pathlib import Path
ROOT=Path(r"E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21")
RECEIPTS=ROOT/"existing_removal"/"native_r13"
RECEIPTS.mkdir(parents=True,exist_ok=True)
PRE=RECEIPTS/"R13_UNMODIFIED_LIVE_COPY_FURNITURE_BEFORE.json"
AFTER=RECEIPTS/"R13_COPY_FURNITURE_HIDE_NAMED_SAVE_RECEIPT.json"
ALLOW=ROOT/"existing_removal"/"REVERSIBLE_HIDE_PREHIDE_BASELINE_R01.json"
P21="/Game/Wieland1529/Furnishing/Phase21"
MASTER=P21+"/L_W1529_Phase21_Furnished"
UNITS=("NorthTriplex","SouthTriplex","NorthPenthouse","SouthPenthouse")
MAP={u:(P21+"/InteriorCopies/L_W1529_"+u+"_P21") for u in UNITS}
SOURCE_ROOT="/Game/Wieland1529/Interiors/Levels/"
PROJECT=Path(r"D:\Unreal_Engine_Projects\Wieland1527 5.9\Content")
PROTECTED=[
  "Wieland1529/L_Site_M4.umap",
  *["Wieland1529/Interiors/Levels/L_W1529_"+u+".umap" for u in UNITS],
  "Wieland1529/Lighting/L_Trimless4in_R04.umap",
  "Wieland1529/Vegetation/L_Vegetation.umap",
]
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
if PRE.exists() or AFTER.exists():
    raise RuntimeError("HOLD: immutable Phase21 R13 receipt already exists, do not overwrite")
if not ALLOW.is_file():raise RuntimeError("HOLD: missing source loose allowlist")
source=json.loads(ALLOW.read_text(encoding="utf-8-sig"))
listed=source["allow_actors"]
if len(listed)!=195 or source["total_exact_actor_allowlist"]!=195:
    raise RuntimeError("HOLD: original source 195 manifest unexpected")
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_path_name().split(".")[0]!=MASTER:raise RuntimeError("HOLD: wrong persistent world")
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():raise RuntimeError("HOLD: MRQ running")
if any(not unreal.EditorAssetLibrary.does_asset_exist(x) for x in MAP.values()):
    raise RuntimeError("HOLD: not all Phase21 duplicate interiors saved")
original_files={PROJECT/x:digest(PROJECT/x) for x in PROTECTED}
snapshot={}
for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    snapshot[actor.get_path_name()]=actor
loaded_level_names={path.split(':PersistentLevel.')[0].split('.')[0] for path in snapshot if ':PersistentLevel.' in path}
expected_streams=set(MAP.values())
if not expected_streams.issubset(loaded_level_names):
    raise RuntimeError("HOLD: duplicate interiors not actually actor-loaded")
if any(SOURCE_ROOT in name and any(name.endswith('/L_W1529_'+u) for u in UNITS) for name in loaded_level_names):
    raise RuntimeError("HOLD: original unit interiors actor-loaded in variant")
registry=unreal.AssetRegistryHelpers.get_asset_registry()
dependency_options=unreal.AssetRegistryDependencyOptions()
for key in [s for s in dir(dependency_options) if s.startswith('include_')]:
    try:dependency_options.set_editor_property(key,True)
    except Exception:pass
master_dependencies={str(x) for x in registry.get_dependencies(MASTER,dependency_options)}
if not expected_streams.issubset(master_dependencies):
    raise RuntimeError("HOLD: root saved dependencies missing exact copied interiors")
if any(SOURCE_ROOT in name and any(name.endswith('/L_W1529_'+u) for u in UNITS) for name in master_dependencies):
    raise RuntimeError("HOLD: root still has original unit map package dependency")
seen={}
entries=[]
for orig in listed:
    src_path=orig["actor_path"]
    prefix=src_path.split(".")[0]
    owner=prefix.rsplit("/",1)[-1].replace("L_W1529_","")
    if owner not in MAP:raise RuntimeError("HOLD unknown owner "+owner)
    if not src_path.startswith(prefix+"."):
        raise RuntimeError("HOLD malformed original actor path")
    actor_tail=src_path.split(":PersistentLevel.")[-1]
    copy_path=MAP[owner]+"."+MAP[owner].rsplit("/",1)[-1]+":PersistentLevel."+actor_tail
    actual=snapshot.get(copy_path)
    if actual is None:
        raise RuntimeError("HOLD missing expected copied actor "+copy_path)
    if actual.get_class().get_name()!=orig["actor_class"]:
        raise RuntimeError("HOLD changed actor class "+copy_path)
    if actual.get_actor_label()!=orig["actor_label"]:
        raise RuntimeError("HOLD changed actor label "+copy_path)
    loc=actual.get_actor_location()
    expected_loc=orig["actor_location_cm"]
    if any(abs(v-w)>0.5 for v,w in zip((loc.x,loc.y,loc.z),expected_loc)):
        raise RuntimeError("HOLD actor moved beyond 0.5cm source "+copy_path)
    comp_map={c.get_name():c for c in actual.get_components_by_class(unreal.StaticMeshComponent)}
    if len(comp_map)!=len(orig["saved_components"]):
        raise RuntimeError("HOLD component count changed "+copy_path)
    comps=[]
    for expected in orig["saved_components"]:
        name=expected["component_name"]
        c=comp_map.get(name)
        if c is None:raise RuntimeError("HOLD component missing "+copy_path+"/"+name)
        mesh=c.get_editor_property("static_mesh")
        mesh_name=mesh.get_path_name() if mesh else None
        if mesh_name!=expected["exact_mesh_asset"]:
            raise RuntimeError("HOLD component mesh changed "+copy_path+"/"+name)
        comps.append({"name":name,"mesh":mesh_name,
            "visible_before":bool(c.is_visible()),
            "component_hidden_in_game":bool(c.get_editor_property("hidden_in_game"))})
    if copy_path in seen:raise RuntimeError("HOLD duplicate manifest target")
    seen[copy_path]=actual
    entries.append({"unit":owner,"source_path":src_path,"copy_path":copy_path,
      "label":actual.get_actor_label(),"components":comps,
      "actor_hidden_editor_before":bool(actual.is_hidden_ed()),
      "actor_hidden_game_before":bool(actual.get_editor_property("hidden"))})
if len(entries)!=195:
    raise RuntimeError("HOLD incomplete actor match")
live={"schema":"phase21.r13.immutable_copy_prehide.v1",
      "world":world.get_path_name(),"pid":os.getpid(),
      "utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "source_allowlist_sha":digest(ALLOW),"source_sha_before":{str(p):h for p,h in original_files.items()},
      "actor_count":len(entries),"entries":entries}
PRE.write_text(json.dumps(live,indent=2)+"\n",encoding="utf-8")
if not PRE.exists() or json.loads(PRE.read_text(encoding="utf-8"))["actor_count"]!=195:
    raise RuntimeError("HOLD immutable before-state not readable")
# All-or-nothing edit. If any unexpected exception occurs, restore in memory.
changed=[]
saved=[]
status="HOLD_INCOMPLETE"
error=None
try:
    for entry in entries:
        actor=seen[entry["copy_path"]]
        allcomp={c.get_name():c for c in actor.get_components_by_class(unreal.StaticMeshComponent)}
        for info in entry["components"]:
            c=allcomp[info["name"]]
            changed.append((c,info["visible_before"]))
            c.set_visibility(False,True)
            if c.is_visible():raise RuntimeError("HOLD component visibility still true")
    for owner in UNITS:
        if not unreal.EditorAssetLibrary.save_asset(MAP[owner],only_if_is_dirty=False):
            raise RuntimeError("HOLD failed named save for "+owner)
        saved.append(MAP[owner])
    status="APPLIED_AND_FOUR_COPIED_LEVELS_NAMED_SAVED"
except Exception as exc:
    error=repr(exc)
    for c,was_visible in reversed(changed):
        c.set_visibility(was_visible,True)
    status="HOLD_RESTORED_IN_MEMORY_REOPEN_SAVED_COPIES_BEFORE_RETRY"
finally:
    source_unchanged=all(p.exists() and digest(p)==h for p,h in original_files.items())
    if not source_unchanged:status="HOLD_ORIGINAL_SOURCE_PACKAGE_HASH_CHANGED"
    actual_after=world.get_path_name().split(".")[0]
    if actual_after!=MASTER:status="HOLD_ACTIVE_WORLD_CHANGED"
    report={"schema":"phase21.r13.hide_and_save_receipt.v1","utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "pid":os.getpid(),"status":status,"error":error,"old_actor_count":195,"visibility_changes":len(changed),
      "saved_copy_assets":saved,"originals_unchanged":source_unchanged,
      "world":actual_after,"save_all_called":False,"source_map_saved":False,
      "protected_r15_materials_saved":False,"prehide_sha256":digest(PRE)}
    AFTER.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"receipt":str(AFTER),"status":status,"source_unchanged":source_unchanged,
                   "modified_components":len(changed),"saved_copies":len(saved)},indent=2))
if status!="APPLIED_AND_FOUR_COPIED_LEVELS_NAMED_SAVED":
    raise RuntimeError("Phase21 native hide not accepted; refer to receipt "+str(AFTER))
