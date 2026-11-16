"""One readback of already saved North R22 native LevelSequence."""
import unreal,os,json,hashlib,datetime
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
OUT=BASE/'review/phase20/implementation_r22/R22N2_NORTH_NATIVE_SEQUENCE_SAVED_RESULT.json'
SEQ='/Game/Wieland1529/Furnishing/Phase21/Walkthroughs/LS_P21_North_R22_B1F2F_Furnished'
FILE=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\Walkthroughs\LS_P21_North_R22_B1F2F_Furnished.uasset')
if OUT.exists():raise RuntimeError('R22N2 receipt exists')
seq=unreal.load_asset(SEQ)
if not isinstance(seq,unreal.LevelSequence):raise RuntimeError('HOLD missing native sequence')
end=int(seq.get_playback_end());start=int(seq.get_playback_start())
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
dirty=[x.get_path_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
status='PASS_NORTH_R22_NATIVE_LEVELSEQUENCE_SAVED' if end==6714 and start==0 and FILE.is_file() and not dirty else 'HOLD_INCOMPLETE_NORTH_SEQUENCE'
data={'schema':'phase20.r22.north.saved_source_native_readback.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
'status':status,'sequence_path':seq.get_path_name(),'sequence_file_bytes':FILE.stat().st_size if FILE.is_file() else None,
'sequence_sha256':hashlib.sha256(FILE.read_bytes()).hexdigest() if FILE.is_file() else None,
'frame_start':start,'frame_end':end,'fps':str(seq.get_display_rate()),'bindings':len(seq.get_bindings()),'world':w.get_path_name(),'dirty_packages':dirty,
'physical_circulation_status':'HOLD_R17_R18_NORTH_STAIR_AND_CLOSED_BATHROOM_DOOR',
'new_original_map_edits':0,'read_only':True}
OUT.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R22_NORTH_NATIVE '+json.dumps({'status':status,'sequence':data['sequence_path'],'frames':end,'bytes':data['sequence_file_bytes'],'bindings':data['bindings'],'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError(status)
