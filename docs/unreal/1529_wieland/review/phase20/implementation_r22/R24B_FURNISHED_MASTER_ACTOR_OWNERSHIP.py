"""One small implementation prerequisite: current saved full furnished variant loaded
with exactly four copied residential interiors and none of the original units.
No renders, changes or asset saves. Unreal 5.9 does not expose get_streaming_levels.
"""
import unreal,hashlib,json,os,datetime
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland')
OUT=BASE/'review/phase20/implementation_r22/R24B_FURNISHED_MASTER_COPY_ACTORS_LOADED.json'
MAP='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
if OUT.exists():raise RuntimeError('R24B exists')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or w.get_path_name().split('.')[0]!=MAP:raise RuntimeError('HOLD: not in furnished master')
asub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
loaded=asub.get_all_level_actors()
units=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
copies={u:0 for u in units}
originals={u:0 for u in units}
for a in loaded:
 path=a.get_path_name().split(':PersistentLevel.')[0].split('.')[0]
 for u in units:
  if path=='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21':copies[u]+=1
  if path=='/Game/Wieland1529/Interiors/Levels/L_W1529_'+u:originals[u]+=1
saved=[unreal.EditorAssetLibrary.does_asset_exist('/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21') for u in units]
dirty=[x.get_path_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
status='PASS_FOUR_FURNISHED_COPIES_LOADED' if all(copies[u]>400 for u in units) and not any(originals.values()) and all(saved) and not dirty else 'HOLD_COPY_OWNERSHIP_OR_DIRTY'
rec={'schema':'phase20.r24b.native_master_source_ownership.v1','pid':os.getpid(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':status,'world':w.get_path_name(),'total_actors':len(loaded),'original_copies':originals,'furnished_copy_actors':copies,'four_saved_copy_assets':saved,'dirty_maps':dirty,'mutations':0,'saves':0,'viewport_mode_unchanged':True}
OUT.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R24B '+json.dumps({'status':status,'total_actors':len(loaded),'copies':copies,'originals':originals,'dirty':dirty,'receipt':str(OUT)}))
if status!='PASS_FOUR_FURNISHED_COPIES_LOADED':raise RuntimeError('R24B source maps HOLD')
