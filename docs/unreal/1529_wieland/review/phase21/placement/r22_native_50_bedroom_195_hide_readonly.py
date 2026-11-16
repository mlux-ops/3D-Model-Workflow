"""R22 read-only native verification of exactly 50 saved new bedrooms plus R13 old hide."""
import os,json,unreal,datetime,collections,hashlib
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
ROOT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529')
OUT=BASE/'placement/R22_ACTUAL_NEW_BEDROOM_AND_HIDE_NATIVE_READBACK.json'
if OUT.exists():raise RuntimeError('R22 already recorded')
R21=json.loads((BASE/'placement/R21_ACTUAL_BEDROOM_FURNISHING_NATIVE_RECEIPT.json').read_text())
PRE=json.loads((BASE/'existing_removal/native_r13/R13_UNMODIFIED_LIVE_COPY_FURNITURE_BEFORE.json').read_text())
R13=json.loads((BASE/'existing_removal/native_r13/R13_COPY_FURNITURE_HIDE_NAMED_SAVE_RECEIPT.json').read_text())
if R21['placed_actor_count']!=50 or R13['old_actor_count']!=195:raise RuntimeError('HOLD prior receipts not accepted')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
expected='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
if w.get_path_name().split('.')[0]!=expected:raise RuntimeError('HOLD loaded world changed')
actor_index={a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
not_visible=[];not_found=[]
byunit=collections.Counter()
for row in R21['actor_records']:
 a=actor_index.get(row['actor'])
 if not a:not_found.append(row['actor']);continue
 meshes=a.get_components_by_class(unreal.StaticMeshComponent)
 if not meshes or not any(c.is_visible() for c in meshes):not_visible.append(row['actor'])
 byunit[row['owner']]+=1
hidden=0;unhidden=[]
for row in PRE['entries']:
 a=actor_index.get(row['copy_path'])
 if not a:unhidden.append('MISSING:'+row['copy_path']);continue
 comps=a.get_components_by_class(unreal.StaticMeshComponent)
 if any(c.is_visible() for c in comps):unhidden.append(row['copy_path'])
 else:hidden+=1
U=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
saved={u:ROOT/('Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in U}
paths={u:('/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21') for u in U}
imported=[p for p in actor_index if p.startswith('/Game/Wieland1529/Interiors/Levels/L_W1529_') and any('/L_W1529_'+u in p for u in U)]
passed=not not_found and not not_visible and not unhidden and hidden==195 and len(R21['actor_records'])==50 and not imported and all(p.is_file() for p in saved.values())
r={'schema':'phase21.r22.native_installed_furniture_and_reversible_hide_audit.v1','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'status':'PASS_50_VISIBLE_NEW_195_HIDDEN_ORIGINALS' if passed else 'HOLD_NATIVE_ACTOR_INCONSISTENCY','world':w.get_path_name(),'new_furniture_count':len(R21['actor_records']),'new_furniture_by_unit':dict(byunit),'new_furniture_not_found':not_found,'new_furniture_not_visible':not_visible,'old_hidden_actor_count':hidden,'old_unhidden_or_missing_count':len(unhidden),'old_unhidden_or_missing':unhidden[:20],'original_unit_actors_loaded':len(imported),'loaded_actor_count':len(actor_index),'named_saved_copies':{u:{'path':paths[u],'bytes':saved[u].stat().st_size,'sha256':hashlib.sha256(saved[u].read_bytes()).hexdigest()} for u in U},'material_refinements_in_unreal_count':0,'new_living_room_furniture_count':0,'new_roof_deck_furniture_count':0,'read_only':True}
OUT.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print('PHASE21_R22_READBACK '+json.dumps({'status':r['status'],'new_visible':50-len(not_visible)-len(not_found),'old_hidden':hidden,'byunit':dict(byunit),'world':w.get_path_name(),'receipt':str(OUT)}))
if not passed:raise RuntimeError('R22 native actor proof failed')
