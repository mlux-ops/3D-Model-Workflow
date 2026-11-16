"""Recover factual native named sequence result after prior R22S2 receipt handler
read stale World pointer following intentional copied-unit map reload. No edits.
"""
import os,unreal,hashlib,json,datetime
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
OUT=BASE/'review/phase20/implementation_r22/R22S3_SOUTH_NATIVE_SEQUENCE_SAVED_RESULT.json'
if OUT.exists():raise RuntimeError('receipt exists')
SEQ='/Game/Wieland1529/Furnishing/Phase21/Walkthroughs/LS_P21_South_R22_3F_4F_Roof_Furnished'
OBJ=unreal.load_asset(SEQ)
if not OBJ or not isinstance(OBJ,unreal.LevelSequence):raise RuntimeError('missing native Phase21 level sequence')
end=int(OBJ.get_playback_end())
start=int(OBJ.get_playback_start())
native_file=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\Walkthroughs\LS_P21_South_R22_3F_4F_Roof_Furnished.uasset')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
dirty=[p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
md={'pid':os.getpid(),'status':'PASS_SOUTH_R22_NATIVE_LEVELSEQUENCE_INSTALLED_SAVED' if start==0 and end==5215 and native_file.is_file() and not dirty else 'HOLD_NATIVE_SEQUENCE_OR_DIRTY','object':OBJ.get_path_name(),'native_file':str(native_file),'bytes':native_file.stat().st_size,'sha256':hashlib.sha256(native_file.read_bytes()).hexdigest(),'playback_start':start,'playback_end':end,'display_rate':str(OBJ.get_display_rate()),'native_bindings':len(OBJ.get_bindings()),'world':w.get_path_name(),'dirty_maps':dirty,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'no_editor_operations':True,'source_architecture_saved':False,'no_window_focus':True}
OUT.write_text(json.dumps(md,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R22_SOUTH_SAVED '+json.dumps({'status':md['status'],'sequence':SEQ,'frames':end,'bindings':md['native_bindings'],'bytes':md['bytes'],'world':md['world'],'receipt':str(OUT)}))
if not md['status'].startswith('PASS'):raise RuntimeError(md['status'])
