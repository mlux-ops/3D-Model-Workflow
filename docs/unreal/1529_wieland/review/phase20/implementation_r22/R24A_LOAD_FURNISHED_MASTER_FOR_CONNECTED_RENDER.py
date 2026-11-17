"""Load Phase21 saved furnished master for real South R23 connected native
Movie Render Graph scene, without saving maps or foreground operations.
"""
import unreal,os,json,hashlib,datetime
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
OUT=BASE/'review/phase20/implementation_r22/R24A_FURNISHED_MASTER_LOADED_FOR_NATIVE_RENDER.json'
MAP='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
PROTECT=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',*[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+unit+'.umap') for unit in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')]]
SHA=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('R24A receipt already exists')
if not unreal.EditorAssetLibrary.does_asset_exist(MAP):raise RuntimeError('Missing saved Phase21 full master')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or not w.get_path_name().startswith('/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/'):raise RuntimeError('HOLD active world is not a saved isolated Phase21 copy')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q and q.is_rendering():raise RuntimeError('HOLD MRQ rendering; will not interrupt')
dirty=[x.get_path_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if dirty:raise RuntimeError('HOLD dirty maps; will not discard active save '+str(dirty))
before={str(f):SHA(f) for f in PROTECT}
was=w.get_path_name()
unreal.EditorLoadingAndSavingUtils.load_map(MAP)
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world or world.get_path_name().split('.')[0]!=MAP:raise RuntimeError('HOLD loaded wrong map')
levels=world.get_streaming_levels()
names=[]
for s in levels:
 try:names.append(str(s.get_world_asset_package_name()))
 except Exception:names.append(str(s.get_name()))
units=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
needed=['/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21' for u in units]
present=all(x in names for x in needed)
old=[f'/Game/Wieland1529/Interiors/Levels/L_W1529_{u}' for u in units]
original_streams_present=any(x in names for x in old)
originals_unchanged=all(SHA(Path(p))==h for p,h in before.items())
if not present or original_streams_present or not originals_unchanged:raise RuntimeError('HOLD master variant wrong copies or original asset changed')
print('R24A_WORLD '+json.dumps({'loaded':world.get_path_name(),'streams':len(levels),'unit_copies':len(needed),'orig_streams':original_streams_present,'protected_unchanged':originals_unchanged}))
report={'schema':'phase20.r24a.actual_furnished_variant_native_master_open.v1','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'status':'PASS_FURNISHED_MASTER_LOADED_SOURCE_PROTECTED','world_before':was,'world_now':world.get_path_name(),'streams':names,'four_furnished_copies_present':present,'original_interiors_streamed':original_streams_present,'protected_maps_sha256_unchanged':originals_unchanged,'native_renders_started':0,'named_map_saves':0,'SaveAll':False,'editor_focus_operations':0}
OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
