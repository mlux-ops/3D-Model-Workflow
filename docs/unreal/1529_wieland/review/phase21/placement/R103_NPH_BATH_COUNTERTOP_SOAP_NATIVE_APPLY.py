"""Two-piece original minimalist soap pump, R102 nine-hit countertop support only.
No Unreal UI focus, no full-world load, no new imports, no source modification.
"""
import unreal,os,json,hashlib,datetime,traceback
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
PROOF=BASE/'placement/R102_NPH_COUNTERTOP168_SOAP_FOOTPRINT_PROOF.json'
OUT=BASE/'placement/R103_NPH_BATH_COUNTERTOP_SOAP_ACTUAL_NATIVE_RECEIPT.json'
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21'
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
COPIED=CONTENT/'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21.umap'
PROTECTED=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',*[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')],*[CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in ('NorthTriplex','SouthTriplex','SouthPenthouse')]]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('R103 exists')
proof=json.loads(PROOF.read_text(encoding='utf-8'))
if proof['status']!='PASS_9_OF_9_STABLE_COUNTERTOP' or len(proof['samples'])!=9 or not all(v['supported'] for v in proof['samples']):raise RuntimeError('HOLD countertop not physically supported')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD incorrect copy map')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD pre-existing dirty map')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q and q.is_rendering():raise RuntimeError('HOLD active MRQ')
source=next((a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_path_name()==proof['counter_actor']),None)
if source is None or source.get_actor_label()!=proof['counter_label']:raise RuntimeError('HOLD source countertop changed')
primitive=unreal.load_asset('/Engine/BasicShapes/Cylinder')
matpaths={'porcelain':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_Porcelain__Ivory','bronze':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_BNQ26_Satin_Warm_Bronze'}
materials={k:unreal.load_asset(p) for k,p in matpaths.items()}
if not isinstance(primitive,unreal.StaticMesh) or not all(isinstance(m,unreal.MaterialInterface) for m in materials.values()):raise RuntimeError('HOLD native materials/primitive missing')
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
labels={a.get_actor_label() for a in sub.get_all_level_actors()}
pieces=[('CERAMIC_SOAP_DISPENSER',(3.6,3.6,9.0),'porcelain',4.5),('BRUSHED_BRONZE_PUMP',(2.0,2.0,3.0),'bronze',10.5)]
if any(('P21_BATH_NPH_R103_'+p[0]) in labels for p in pieces):raise RuntimeError('HOLD duplicate bathroom decor')
protected_hash={str(p):sha(p) for p in PROTECTED}
oldcopy=sha(COPIED)
spawns=[];records=[];saved=False;status='HOLD_PREPARED';error=None
x,y=proof['soap_xy_cm'];support=float(proof['surface_z_cm'])
try:
 for name,dims,material,offset in pieces:
  obj=sub.spawn_actor_from_object(primitive,unreal.Vector(x,y,support+offset),unreal.Rotator(pitch=0,yaw=0,roll=0))
  if obj is None:raise RuntimeError('HOLD soap vessel spawn failed')
  spawns.append(obj)
  if obj.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD spawned into wrong level')
  obj.set_actor_label('P21_BATH_NPH_R103_'+name,True)
  obj.set_actor_scale3d(unreal.Vector(dims[0]/100,dims[1]/100,dims[2]/100))
  comp=obj.get_components_by_class(unreal.StaticMeshComponent)
  if len(comp)!=1:raise RuntimeError('HOLD accessory component mismatch')
  comp[0].set_material(0,materials[material]);obj.set_actor_enable_collision(False)
  cen,ext=obj.get_actor_bounds(False)
  if abs(cen.x-x)>0.2 or abs(cen.y-y)>0.2 or abs(ext.x-dims[0]/2)>0.3 or abs(ext.y-dims[1]/2)>0.3:raise RuntimeError('HOLD soap bounds unexpectedly large')
  if cen.z-ext.z<support-0.4 or cen.z+ext.z>support+13:raise RuntimeError('HOLD soap below surface or too tall')
  records.append({'actor':obj.get_path_name(),'label':obj.get_actor_label(),'shape':'/Engine/BasicShapes/Cylinder','material':matpaths[material], 'center_cm':[round(cen.x,3),round(cen.y,3),round(cen.z,3)],'dimensions_cm':list(dims),'countertop_support':proof['counter_actor'],'collision_enabled':False})
 if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):raise RuntimeError('HOLD copied unit named-save failed')
 saved=True
 if sha(COPIED)==oldcopy:raise RuntimeError('HOLD copy hash unchanged after new actors')
 if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD copy still dirty after save')
 if any(sha(Path(p))!=h for p,h in protected_hash.items()):raise RuntimeError('HOLD protected map hash changed')
 status='PASS_TWO_BATHROOM_SOAP_COMPONENTS_NAMED_SAVED'
except Exception:
 error=traceback.format_exc()
 if not saved:
  for obj in reversed(spawns):
   try:sub.destroy_actor(obj)
   except Exception:pass
  status='HOLD_ROLLED_BACK_IN_MEMORY_COPY_NEEDS_DIRTY_RECHECK'
 else:status='HOLD_AFTER_NAMED_SAVE_RECONCILE'
finally:
 clean=all(sha(Path(p))==h for p,h in protected_hash.items())
 if not clean:status='HOLD_PROTECTED_MAP_SHA_CHANGED'
 receipt={'schema':'phase21.r103.nph.bath_small_original_soap_pump.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':status,'source_R102_sha256':sha(PROOF),'new_actor_count':len(records) if status.startswith('PASS') else 0,'new_actor_records':records,'named_saved_unit_copy':PKG if saved else None,'saved_copy_sha256':sha(COPIED) if saved else None,'protected_originals_unchanged':clean,'new_material_assets':0,'new_imported_meshes':0,'window_focus_actions':0,'SaveAll_calls':0,'error':error}
 OUT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
 print('P21_R103_SOAP '+json.dumps({'status':status,'actors':receipt['new_actor_count'],'copy_saved':saved,'protected':clean,'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError('R103 not accepted; see receipt')
