"""R18 guarded load of existing saved Phase21 furnished variant, no named saves."""
import json,hashlib,datetime,os
from pathlib import Path
import unreal
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery')
OUT=ROOT/'R18_PHASE21_MASTER_NATIVE_LOAD_VALIDATION.json'
MASTER='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
U=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
COPIES=['/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21' for u in U]
ORIG=['/Game/Wieland1529/Interiors/Levels/L_W1529_'+u for u in U]
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
PROTECT=[CONTENT/'Wieland1529/L_Site_M4.umap', *[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in U]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('HOLD R18 receipt already exists')
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
before=world.get_path_name()
if before.split('.')[0]!='/'+'Game/Wieland/R15_Landscape/L_R15_Production':raise RuntimeError('HOLD unexpected original world '+before)
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD current editor has dirty maps')
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():raise RuntimeError('HOLD MRQ active')
reg=unreal.AssetRegistryHelpers.get_asset_registry();opts=unreal.AssetRegistryDependencyOptions()
for f in [x for x in dir(opts) if x.startswith('include_')]:
    try:opts.set_editor_property(f,True)
    except Exception:pass
deps=[str(v) for v in reg.get_dependencies(MASTER,opts)]
if not all(p in deps and unreal.EditorAssetLibrary.does_asset_exist(p) for p in COPIES):raise RuntimeError('HOLD missing copies or package dependencies')
if any(o in deps for o in ORIG):raise RuntimeError('HOLD original unit level still asset dependency')
oldhash={str(p):sha(p) for p in PROTECT}
loaded=unreal.EditorLoadingAndSavingUtils.load_map(MASTER)
newworld=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if newworld.get_path_name().split('.')[0]!=MASTER:raise RuntimeError('HOLD variant not active after native load')
stream=[]
for entry in newworld.get_editor_property('streaming_levels'):
    stream.append(str(entry.get_world_asset_package_f_name()))
valid=all(x in stream for x in COPIES) and not any(o in stream for o in ORIG)
source_unchanged=all(Path(s).exists() and sha(Path(s))==h for s,h in oldhash.items())
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
r={'schema':'phase21.r18.native_master_load','status':'PASS_STREAMS_COPIES_EXCLUSIVELY' if valid and source_unchanged else 'HOLD_VARIANT_STREAM','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'world_before':before,'world_after':newworld.get_path_name(),'expected_copy_levels':COPIES,'original_interior_levels':ORIG,'stream_levels':stream,'copies_all_streamed':all(x in stream for x in COPIES),'source_interiors_not_streamed':not any(o in stream for o in ORIG),'actor_count':len(actors),'original_maps_unchanged':source_unchanged,'save_all_count':0,'asset_saves_count':0,'active_editor_focus_changed':False}
OUT.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print('PHASE21_R18 '+json.dumps({'status':r['status'],'pid':os.getpid(),'actor_count':len(actors),'world':newworld.get_path_name(),'source_unchanged':source_unchanged,'stream_count':len(stream),'receipt':str(OUT)}))
if r['status']!='PASS_STREAMS_COPIES_EXCLUSIVELY':raise RuntimeError('R18 root map stream check failed; see receipt')
