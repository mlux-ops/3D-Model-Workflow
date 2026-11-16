"""One post-save inventory of actual South R23 source-anchored smooth landing
native LevelSequence; required to distinguish from retained R22 asset.
"""
import unreal,os,json,hashlib,datetime
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
SEQ='/Game/Wieland1529/Furnishing/Phase21/Walkthroughs/LS_P21_South_R23_3F_4F_Roof_Smooth'
FILE=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\Walkthroughs\LS_P21_South_R23_3F_4F_Roof_Smooth.uasset')
OUT=BASE/'review/phase20/implementation_r22/R23S2_SOUTH_SMOOTH_NATIVE_SEQUENCE_SAVED_RESULT.json'
SOURCE=BASE/'owner_review/paths/South Penthouse R23 Furnished Smooth Landings.json'
if OUT.exists():raise RuntimeError('R23S2 receipt exists')
seq=unreal.load_asset(SEQ)
if not isinstance(seq,unreal.LevelSequence):raise RuntimeError('R23 native sequence missing')
dirty=[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
end=int(seq.get_playback_end())
good=FILE.is_file() and not dirty and end==5215
r={'schema':'phase20.r23.south.native_smooth_landing_asset.v1','status':'PASS_SOUTH_R23_SMOOTH_LANDING_FURNISHED_SEQUENCE_SAVED' if good else 'HOLD_R23_SEQUENCE_INCONSISTENT','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'sequence':seq.get_path_name(),'asset_bytes':FILE.stat().st_size if FILE.is_file() else None,'asset_sha256':hashlib.sha256(FILE.read_bytes()).hexdigest() if FILE.is_file() else None,'route_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'frame_start':int(seq.get_playback_start()),'frame_end':end,'fps':str(seq.get_display_rate()),'bindings':len(seq.get_bindings()),'world':unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name(),'dirty_packages':dirty,'implementation_not_rendered':True,'physical_body_clearance':'HOLD','original_maps_saved':False}
OUT.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R23_SAVED '+json.dumps({'status':r['status'],'frames':end,'bytes':r['asset_bytes'],'native_asset':r['sequence'],'receipt':str(OUT)}))
if not good:raise RuntimeError('HOLD R23 native asset inconsistent')
