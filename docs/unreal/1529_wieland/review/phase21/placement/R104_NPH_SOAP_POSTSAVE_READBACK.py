"""Read-only Phase21 R103 actual saved two-piece NPH bathroom readback."""
import os,json,unreal,hashlib,datetime
from pathlib import Path
B=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
RECEIPT=B/'placement/R103_NPH_BATH_COUNTERTOP_SOAP_ACTUAL_NATIVE_RECEIPT.json'
OUT=B/'placement/R104_NPH_BATH_SOAP_SAVED_ACTOR_READBACK.json'
if OUT.exists():raise RuntimeError('R104 exists')
prior=json.loads(RECEIPT.read_text(encoding='utf-8'))
if prior['status']!='PASS_TWO_BATHROOM_SOAP_COMPONENTS_NAMED_SAVED':raise RuntimeError('R103 was not accepted')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21':raise RuntimeError('world mismatch')
actors={a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
rows=[]
for expected in prior['new_actor_records']:
 a=actors.get(expected['actor'])
 if not a or a.get_actor_label()!=expected['label']:raise RuntimeError('missing soap actor')
 comps=a.get_components_by_class(unreal.StaticMeshComponent)
 if len(comps)!=1 or not comps[0].is_visible():raise RuntimeError('soap missing visual mesh')
 cc,ee=a.get_actor_bounds(False)
 rows.append({'actor':a.get_path_name(),'label':a.get_actor_label(),'visible':True,'center_cm':[cc.x,cc.y,cc.z],'extents_cm':[ee.x,ee.y,ee.z],'material':comps[0].get_material(0).get_path_name()})
file=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\InteriorCopies\L_W1529_NorthPenthouse_P21.umap')
sha=hashlib.sha256(file.read_bytes()).hexdigest()
status='PASS_TWO_NEW_VISIBLE_NPH_BATH_SOAP_ACTORS_SAVED' if sha==prior['saved_copy_sha256'] and not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() else 'HOLD_ASSET_HASH_OR_DIRTY'
report={'schema':'phase21.r104.nph.soap_postsave_native_readback','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'status':status,'visible_soap_actor_count':len(rows),'actors':rows,'saved_copy_sha256':sha,'dirty_maps':len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()),'window_operations':0,'save_calls':0}
OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('P21_R104_READBACK '+json.dumps({'status':status,'saved_hash':sha[:16],'soap_actors':len(rows)}))
if not status.startswith('PASS'):raise RuntimeError(status)
