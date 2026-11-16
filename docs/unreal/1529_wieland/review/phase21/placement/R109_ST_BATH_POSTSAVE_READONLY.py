import unreal,json,os,datetime,hashlib
from pathlib import Path
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=ROOT/'placement/R109_ST_BATH_AND_FURNISHED_COPY_READBACK.json'
COPY=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\InteriorCopies\L_W1529_SouthTriplex_P21.umap')
prior=json.loads((ROOT/'placement/R107C_ST_SouthTriplex_BATH_SOAP_NATIVE_RECEIPT.json').read_text(encoding='utf-8'))
if OUT.exists() or prior['status']!='PASS_NATIVE_SOURCE_BATHROOM_SOAP_GROUPS_NAMED_SAVED':raise RuntimeError('invalid R109 prerequisites')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthTriplex_P21':raise RuntimeError('wrong world')
lookup={a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
rows=[]
for p in prior['new_actor_records']:
 a=lookup.get(p['actor'])
 if not a or a.get_actor_label()!=p['label']:raise RuntimeError('missing soap part')
 comps=a.get_components_by_class(unreal.StaticMeshComponent)
 if len(comps)!=1 or not comps[0].is_visible():raise RuntimeError('soap hidden')
 rows.append({'actor':a.get_path_name(),'label':a.get_actor_label(),'material':comps[0].get_material(0).get_path_name()})
h=hashlib.sha256(COPY.read_bytes()).hexdigest()
if h!=prior['saved_copy_sha256'] or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('saved copy hash or dirty mismatch')
report={'schema':'phase21.r109.st.soaps_saved_native_readback','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'status':'PASS_FOUR_NEW_SOAP_COMPONENTS_VISIBLE_AND_SAVED','source_receipt_sha256':hashlib.sha256((ROOT/'placement/R107C_ST_SouthTriplex_BATH_SOAP_NATIVE_RECEIPT.json').read_bytes()).hexdigest(),'visible_actors':rows,'saved_copy_sha256':h,'map_dirty':False,'saves':0,'focus_operations':0}
OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('P21_R109_ST_READBACK '+json.dumps({'status':report['status'],'actors':len(rows),'saved_sha':h[:16]}))
