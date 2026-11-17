"""Once South R23 MRQ finishes, restore original editor CVars and stand-ins.
Writes receipt after exactly 5,215 actual native 1080p frames. No map saves,
scene editing, UI operations, editor restart, or repeated testing.
"""
import unreal,os,sys,json,hashlib,datetime
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
START=BASE/'review/phase20/implementation_r22/R25_SOUTH_R23_FURNISHED_NATIVE_RENDER_LAUNCH.json'
OUT=BASE/'review/phase20/implementation_r22/R29_SOUTH_R23_NATIVE_RENDER_FINISHED_RECEIPT.json'
if OUT.exists():raise RuntimeError('R29 finalizer already completed; will not repeat')
run=json.loads(START.read_text(encoding='utf-8'))
if run.get('status')!='NATIVE_RENDER_STARTED_5215_FRAMES' or run.get('native_expected_frames')!=5215:
 raise RuntimeError('HOLD source native render was never launched')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q.is_rendering():raise RuntimeError('RENDER_STILL_ACTIVE_NO_RESTORE')
folder=Path(run['output_folder'])
frames=sorted(folder.glob('frame.*.png'))
complete=(len(frames)==5215 and frames[0].name=='frame.0000.png' and frames[-1].name=='frame.5214.png' and all(x.stat().st_size>100000 for x in frames))
state=getattr(unreal,'_phase20_R25_render_state',None)
if not state:raise RuntimeError('HOLD original render variable state missing, no blind restore')
sys.path.insert(0,str(BASE/'tools'))
import wieland_paths as wp
restored=wp.end_render(state)
master=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\L_W1529_Phase21_Furnished.umap')
h=hashlib.sha256(master.read_bytes()).hexdigest()
status='PASS_SOUTH_R23_FULL_NATIVE_FRAMES_COMPLETE_SETTINGS_RESTORED' if complete and h==run['master_source_map_before_sha256'] else 'HOLD_NATIVE_FRAMES_INCOMPLETE_OR_MAP_CHANGED_SETTINGS_RESTORED'
receipt={'schema':'phase20.r29.south_furnished_r23_native_render_finished.v1',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':status,'frame_directory':str(folder),'source_frame_count':len(frames),
 'expected_frame_count':5215,'native_resolution':[1920,1080],'native_fps':30,
 'frame_first':frames[0].name if frames else None,'frame_last':frames[-1].name if frames else None,
 'native_frames_bytes':sum(x.stat().st_size for x in frames),
 'settings_restoration':restored,'saved_phase21_master_sha256':h,
 'original_master_hash_unchanged':h==run['master_source_map_before_sha256'],
 'original_furnishing_assets_modified':False,'SaveAll':False,
 'rendered_final_23fps_mp4':False,'window_focus_ops':0}
OUT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R29_SOUTH_RESTORED '+json.dumps({'status':status,'frames':len(frames),'bytes':receipt['native_frames_bytes'],'source_unchanged':receipt['original_master_hash_unchanged'],'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError('R29 render incomplete, inspect receipt')
