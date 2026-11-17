"""Start actual South R23 furnished connected UE5.9 MRQ render, 1920x1080,
native 30fps. For final 23fps conversion preserve original walking seconds.
One editor, one queue, no window manipulation, no original map saves.
"""
import unreal,os,sys,json,hashlib,datetime,time,traceback
from pathlib import Path
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
FILE=ROOT/'owner_review/paths/South Penthouse R23 Furnished Smooth Landings.json'
OUTPUT=ROOT/'review/phase20/implementation_r22/R25_SOUTH_R23_FURNISHED_NATIVE_RENDER_LAUNCH.json'
SEQ='/Game/Wieland1529/Furnishing/Phase21/Walkthroughs/LS_P21_South_R23_3F_4F_Roof_Smooth'
WORLD='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
FOLDER=r'H:\Wieland1529_Phase20_FrameArchive\South_R23_Furnished_3F_4F_Roof_Native_20261116'
if OUTPUT.exists():raise RuntimeError('HOLD R25 launch receipt already exists')
if os.path.exists(FOLDER) and os.listdir(FOLDER):raise RuntimeError('HOLD native output folder not empty')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or w.get_path_name().split('.')[0]!=WORLD:raise RuntimeError('HOLD wrong world')
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():raise RuntimeError('HOLD MRQ already active')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD dirty map before native render')
seq=unreal.load_asset(SEQ)
if not isinstance(seq,unreal.LevelSequence) or int(seq.get_playback_end())!=5215:
 raise RuntimeError('HOLD source cinematic mismatch')
route=json.loads(FILE.read_text(encoding='utf-8'))
if route['name']!='South Penthouse R23 Furnished Smooth Landings' or route['fps']!=30 or route['resolution']!=[1920,1080]:
 raise RuntimeError('HOLD R23 output format mismatch')
sys.path.insert(0,str(ROOT/'tools'))
import wieland_paths as wp
import wieland_truth as wt
if wt.cvar(wt.NANITE_MODE)!=0:
 raise RuntimeError('HOLD native Nanite raytracing cvar changed; renderer not launched')
before_map=hashlib.sha256(Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\L_W1529_Phase21_Furnished.umap').read_bytes()).hexdigest()
started_at=datetime.datetime.now(datetime.timezone.utc).isoformat()
state=None
try:
 state=wp.start_render(route,seq,FOLDER,start_frame=0,end_frame=5215)
 unreal._phase20_R25_render_state=state
 unreal._phase20_R25_render_info={'phase':'R25','sequence':SEQ,'frames_expected':5215,'output_folder':FOLDER,'active_since_utc':started_at}
 report={'schema':'phase20.r25.actual_unreal_full_furnished_south_r23_movie_render_launch.v1',
   'utc':started_at,'pid':os.getpid(),'status':'NATIVE_RENDER_STARTED_5215_FRAMES',
   'native_source_sequence':SEQ,'source_route_sha256':hashlib.sha256(FILE.read_bytes()).hexdigest(),
   'world':w.get_path_name(),'output_folder':FOLDER,'native_resolution':[1920,1080],
   'native_fps':30,'target_final_fps':23,'preserve_original_walking_duration_s':173.83,
   'native_expected_frames':5215,'cvars_before_render':state.get('before',{}),
   'master_source_map_before_sha256':before_map,
   'window_focus_calls':0,'simulated_input':0,'restart':False,
   'original_map_saves':0,'SaveAll_calls':0,'frame_delivery_status':'IN_PROGRESS'}
 OUTPUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('PHASE20_R25_SOUTH_NATIVE_STARTED '+json.dumps({'status':report['status'],'frames':5215,'resolution':[1920,1080],'folder':FOLDER,'receipt':str(OUTPUT)}))
except Exception:
 if state:
  try:wp.end_render(state)
  except Exception:pass
 raise
