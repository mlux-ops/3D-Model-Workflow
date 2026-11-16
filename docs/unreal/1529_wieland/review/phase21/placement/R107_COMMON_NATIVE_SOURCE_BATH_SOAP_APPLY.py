"""R107 small source-supported bath toiletries in one loaded P21 copy.
2 cylinders per 9-hit-supported actual countertop; no source edits, no mesh imports.
"""
import unreal,os,json,hashlib,datetime,traceback
from pathlib import Path
CFG=CONFIG; UNIT=CFG['unit'];RUN=CFG['id'];SRCID=CFG['source_id']
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
if UNIT not in UNITS:raise RuntimeError('HOLD unknown unit')
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
SOURCE=ROOT/('placement/'+SRCID+'_'+UNIT+'_NATIVE_BATH_SUPPORT.json')
OUT=ROOT/('placement/'+RUN+'_'+UNIT+'_BATH_SOAP_NATIVE_RECEIPT.json')
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21'
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
copy=CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21.umap')
protected=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',*[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in UNITS],*[CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in UNITS if u!=UNIT]]
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('R107 receipt already exists')
source=json.loads(SOURCE.read_text(encoding='utf-8'))
if source['unit']!=UNIT or source['read_only']!=True or not 1<=len(source['selected'])<=6:raise RuntimeError('HOLD no proven support')
if not all(len(r['support_samples'])==9 and all(s['supported'] for s in r['support_samples']) for r in source['selected']):raise RuntimeError('HOLD invalid source 9-hit proof')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD wrong copied unit')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD copy pre-dirty')
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():raise RuntimeError('HOLD MRQ rendering')
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors={a.get_path_name():a for a in sub.get_all_level_actors()}
shape=unreal.load_asset('/Engine/BasicShapes/Cylinder')
mats={'ceramic':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_Porcelain__Ivory','bronze':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_BNQ26_Satin_Warm_Bronze'}
material={k:unreal.load_asset(v) for k,v in mats.items()}
if not isinstance(shape,unreal.StaticMesh) or not all(isinstance(m,unreal.MaterialInterface) for m in material.values()):raise RuntimeError('HOLD native materials unavailable')
for chosen in source['selected']:
 obj=actors.get(chosen['counter_actor'])
 if not obj or obj.get_actor_label()!=chosen['counter_label']:raise RuntimeError('HOLD supporting counter source changed')
 cx,ex=obj.get_actor_bounds(False)
 if abs(chosen['x_cm']-cx.x)+2.1>ex.x or abs(chosen['y_cm']-cx.y)+2.1>ex.y:raise RuntimeError('HOLD soap is outside counter source AABB')
# nine-hit source proof, per-counter identity and reproducible hash are immutable.
labels={a.get_actor_label() for a in actors.values()}
for i in range(len(source['selected'])):
 for part in ('CERAMIC_BOTTLE','BRONZE_PUMP'):
  if 'P21_BATH_'+RUN+'_'+UNIT+'_'+str(i)+'_'+part in labels:raise RuntimeError('HOLD duplicate P21 bath actor')
prior={str(p):sha(p) for p in protected};oldcopy=sha(copy)
spawned=[];records=[];saved=False;status='HOLD_START';error=None
try:
 for i,cand in enumerate(source['selected']):
  x=float(cand['x_cm']);y=float(cand['y_cm']);top=float(cand['support_z_cm'])
  for part,dims,matkey,above in (('CERAMIC_BOTTLE',(3.6,3.6,9.0),'ceramic',4.5),('BRONZE_PUMP',(2.,2.,3.),'bronze',10.5)):
   a=sub.spawn_actor_from_object(shape,unreal.Vector(x,y,top+above),unreal.Rotator(pitch=0,yaw=0,roll=0))
   if not a:raise RuntimeError('HOLD spawning failed')
   spawned.append(a)
   if a.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD wrong actor owning level')
   label='P21_BATH_'+RUN+'_'+UNIT+'_'+str(i)+'_'+part
   a.set_actor_label(label,True)
   a.set_actor_scale3d(unreal.Vector(dims[0]/100,dims[1]/100,dims[2]/100))
   comp=a.get_components_by_class(unreal.StaticMeshComponent)
   if len(comp)!=1:raise RuntimeError('HOLD primitive component count')
   comp[0].set_material(0,material[matkey]);a.set_actor_enable_collision(False)
   center,ext=a.get_actor_bounds(False)
   if max(abs(center.x-x),abs(center.y-y))>.2 or abs(ext.x-dims[0]/2)>.3 or abs(ext.y-dims[1]/2)>.3:
    raise RuntimeError('HOLD actor scale/bounds unexpected')
   if center.z-ext.z<top-.5 or center.z+ext.z>top+13:
    raise RuntimeError('HOLD pump not on supported surface')
   records.append({'actor':a.get_path_name(),'label':label,'role':'bathroom soap dispenser','source_countertop':cand['counter_actor'],'source_sink':cand['sink_actor'],'top_z_cm':top,'size_cm':list(dims),'material':mats[matkey],'collision_off':True})
 if len(records)!=len(source['selected'])*2:raise RuntimeError('HOLD incomplete soap groups')
 if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):raise RuntimeError('HOLD copied map named save failed')
 saved=True
 if sha(copy)==oldcopy or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD failed post-save clean hash')
 if any(sha(Path(p))!=h for p,h in prior.items()):raise RuntimeError('HOLD protected packages altered')
 status='PASS_NATIVE_SOURCE_BATHROOM_SOAP_GROUPS_NAMED_SAVED'
except Exception:
 error=traceback.format_exc()
 if not saved:
  for a in reversed(spawned):
   try:sub.destroy_actor(a)
   except Exception:pass
  status='HOLD_ROLLED_BACK_IN_MEMORY_COPY_DIRTY_RECHECK'
 else:status='HOLD_AFTER_NAMED_SAVE_RECONCILE'
finally:
 protected_clean=all(sha(Path(p))==h for p,h in prior.items())
 if not protected_clean:status='HOLD_PROTECTED_MAP_SHA_CHANGED'
 report={'schema':'phase21.r107.bathroom_source_supported_soap.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'unit':UNIT,'run':RUN,'status':status,'source_proof_sha256':sha(SOURCE),'new_actor_count':len(records) if status.startswith('PASS') else 0,'new_actor_records':records,'supported_countertop_count':len(source['selected']),'copy_named_saved':saved,'saved_copy_sha256':sha(copy) if saved else None,'protected_map_hashes_unchanged':protected_clean,'asset_import_count':0,'window_focus_actions':0,'save_all_calls':0,'error':error}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('P21_R107_BATH_SOAP '+json.dumps({'unit':UNIT,'status':status,'new_actor_count':report['new_actor_count'],'supported_sites':len(source['selected']),'protected':protected_clean,'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError('Phase21 R107 not accepted; check receipt')
