"""Install actual South R22 3F/4F/roof camera keyframes as a NEW native UE5.9
LevelSequence under the furnished Phase21 project. No scene geometry changes,
no original map/route overwrites, no UI, no render/performance tests.
"""
import unreal,os,sys,hashlib,json,datetime,traceback
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
RECORD=BASE/'review/phase20/implementation_r22/R22_ACTUAL_OWNER_ROUTE_IMPLEMENTATION_RECEIPT.json'
PATH=BASE/'owner_review/paths/North Triplex R22 Furnished Basement First Second.json'
OUT=BASE/'review/phase20/implementation_r22/R22N1_NORTH_NATIVE_P21_SEQUENCE_BUILD_RECEIPT.json'
SEQ_FOLDER='/Game/Wieland1529/Furnishing/Phase21/Walkthroughs'
SEQ_NAME='LS_P21_North_R22_B1F2F_Furnished'
SEQ=SEQ_FOLDER+'/'+SEQ_NAME
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
ORIGINALS=[CONTENT/'Wieland1529/L_Site_M4.umap',
 *[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')]]
MAP='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthTriplex_P21'
MAP_FILE=CONTENT/'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthTriplex_P21.umap'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('HOLD R22 receipt already exists')
proof=json.loads(RECORD.read_text(encoding='utf-8'))
source=proof['variants']['North']
if source['frames']!=6714 or source['points']!=279 or source['path_geometry_frames_changed']!=0 or source['new_sha256']!=sha(PATH):
 raise RuntimeError('HOLD R22 camera route not source-locked')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or w.get_path_name().split('.')[0]!=MAP:raise RuntimeError('HOLD wrong current copied South Penthouse unit')
world_before=w.get_path_name()
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD map dirty before sequence asset installation')
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():raise RuntimeError('HOLD MRQ active')
if unreal.EditorAssetLibrary.does_asset_exist(SEQ):raise RuntimeError('HOLD sequence already exists, do not overwrite')
pre={str(p):sha(p) for p in ORIGINALS+[MAP_FILE]}
sys.path.insert(0,str(BASE/'tools'))
import wieland_paths as wp
wp.SEQ_FOLDER=SEQ_FOLDER
route=wp.load(str(PATH))
if route['name']!='North Triplex R22 Furnished Basement First Second' or route['fps']!=30:raise RuntimeError('HOLD loaded wrong route')
frames,summary=wp.plan(route)
if len(frames)!=6714:raise RuntimeError('HOLD R22 planner source length mismatch')
# The isolated copied unit deliberately has no shared production Lighting level.
# Reproduce pre-existing original Phase14 source exposure settings in the camera
# keys rather than loading/saving the original production world just for cameras.
EXPOSURE_SOURCE=BASE/'review/phase14/start_state.json'
source_exposure=json.loads(EXPOSURE_SOURCE.read_text(encoding='utf-8'))['exposure']
EV_IN=float(source_exposure['LGT_Exposure_Interior_LowerTo3rd']['ev100'])
EV_4TH=float(source_exposure['LGT_Exposure_Interior_4th']['ev100'])
EV_OUT=float(source_exposure['LGT_Exposure_Outdoors']['ev100'])
if abs(EV_IN-9.0)>.05 or abs(EV_4TH-9.0)>.05 or abs(EV_OUT-14.644)>.05:
 raise RuntimeError('HOLD source volume exposure values changed')
def source_baked_exposures(native_frames,fps,route):
 segments=wp._segments(route)
 ranges=route.get('exposure_ev_by_point_range',[])
 baselines={'lower_level':EV_IN,'first_floor':EV_IN,'second_floor':EV_IN,'transition':EV_IN}
 evs=[]
 for f in native_frames:
  idx=segments[f['segment']][2]
  owner=route['points'][idx]
  plan=owner.get('plan')
  if plan not in baselines:raise RuntimeError('HOLD unknown South route exposure plan '+str(plan))
  ev=baselines[plan]
  # No outdoors exposure in North basement/first/second tour.
  for entry in ranges:
   if entry['from_index']<=idx<=entry['through_index']:
    ev=float(entry['ev100'])
  evs.append(ev)
 return wp._smooth(evs,wp.EV_TAU_S*fps)
old_exposures=wp._exposures
wp._exposures=source_baked_exposures
made=False;status='HOLD_INSTALL_NOT_STARTED';err=None;new_object=None
try:
 if not unreal.EditorAssetLibrary.does_directory_exist(SEQ_FOLDER):
  if not unreal.EditorAssetLibrary.make_directory(SEQ_FOLDER):raise RuntimeError('HOLD could not create new Phase21 sequence folder')
 seq,creation=wp.build_sequence(route,frames,SEQ_NAME)
 if creation!='made':raise RuntimeError('HOLD unexpected existing sequence')
 made=True;new_object=seq
 if not isinstance(seq,unreal.LevelSequence):raise RuntimeError('HOLD native sequence type wrong')
 if int(seq.get_playback_end())!=6714:raise RuntimeError('HOLD native sequence incomplete frame range')
 if not unreal.EditorAssetLibrary.does_asset_exist(SEQ):raise RuntimeError('HOLD sequence not registered')
 if not unreal.EditorAssetLibrary.save_asset(SEQ,only_if_is_dirty=False):raise RuntimeError('HOLD named save sequence failed')
 status='PASS_SOUTH_R22_NATIVE_FURNISHED_CAMERA_SEQUENCE_SAVED'
except Exception:
 err=traceback.format_exc()
 if not made and unreal.EditorAssetLibrary.does_asset_exist(SEQ):
  try:unreal.EditorAssetLibrary.delete_asset(SEQ)
  except Exception:pass
 status='HOLD_SEQUENCE_INSTALL_OR_ROLLBACK'
finally:
 wp._exposures=old_exposures
 # A transient CineCameraActor is created/destroyed by source sequence builder.
 # Discard that unsaved map transient, never save source or copied interior.
 dirty=[x.get_path_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
 if dirty:
  if dirty==[MAP]:
   unreal.EditorLoadingAndSavingUtils.load_map(MAP)
  else:
   status='HOLD_UNRELATED_DIRTY_MAP_AFTER_SEQUENCE_BUILD'
 original_clean=all(sha(Path(p))==h for p,h in pre.items())
 if not original_clean:status='HOLD_PROTECTED_ARCHITECTURAL_MAP_CHANGED'
 exists=unreal.EditorAssetLibrary.does_asset_exist(SEQ)
 report={'schema':'phase20.r22.north.native_phase21_level_sequence.v1',
   'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),
   'status':status,'route':str(PATH),'route_sha256':sha(PATH),
   'world_before':world_before,'sequence_path':SEQ,'sequence_exists':bool(exists),
   'native_frame_count':len(frames),'native_source_fps':30,'original_seconds':summary['seconds'],
   'phase21_unit_copy_map_unchanged':original_clean,'source_exposure_r14_file_sha256':sha(EXPOSURE_SOURCE),'only_new_levelsequence_asset_created':True,
   'original_level_saves':0,'SaveAll':False,'window_focus_operations':0,'native_render_called':False,
   'physical_collision_release':'HOLD_UNRESOLVED_ORIGINAL_BODY_CLEARANCE','error':err}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('PHASE20_R22_SOUTH_NATIVE '+json.dumps({'status':status,'asset':SEQ,'frames':len(frames),'asset_exists':bool(exists),'original_maps_unchanged':original_clean,'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError('R22 North native sequence not accepted; inspect receipt')
