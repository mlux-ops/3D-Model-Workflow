"""Phase21 contemporary nightstand styling: alternating sculptural brass/linen
table lamps and oak/linen books; source-traced saved R21 nightstand tops.
One loaded copied unit only; only named-save that unit, no source/lighting edits.
"""
import os,unreal,json,hashlib,datetime,traceback
from pathlib import Path
cfg=CONFIG;UNIT=cfg['unit'];BATCH=cfg['batch']
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
if UNIT not in UNITS:raise RuntimeError('HOLD unknown unit')
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
R21=BASE/'placement/R21_ACTUAL_BEDROOM_FURNISHING_NATIVE_RECEIPT.json'
OUT=BASE/('placement/'+BATCH+'_'+UNIT+'_BEDROOM_NIGHTSTAND_DECOR_RECEIPT.json')
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21'
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
COPY=CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21.umap')
PROTECTED=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',*[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in UNITS],*[CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in UNITS if u!=UNIT]]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('HOLD R116 receipt exists')
prior=json.loads(R21.read_text(encoding='utf-8'))
if prior['status']!='APPLIED_50_NEW_BEDROOM_FURNITURE_ACTORS_NAMED_SAVED':raise RuntimeError('HOLD R21 source receipt not accepted')
nightstands=[x for x in prior['actor_records'] if x['owner']==UNIT and x['role']=='nightstand']
if len(nightstands)!=8:raise RuntimeError('HOLD expected 8 original new nightstand actor positions for '+UNIT)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD incorrect loaded unit')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD unrelated dirty work')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q and q.is_rendering():raise RuntimeError('HOLD active MRQ')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
by_path={a.get_path_name():a for a in actors}
visiblelabels={a.get_actor_label() for a in actors}
ignore=[]
for a in actors:
 c=a.get_components_by_class(unreal.PrimitiveComponent)
 if c and not any(x.is_visible() for x in c):ignore.append(a)
meshes={s:unreal.load_asset('/Engine/BasicShapes/'+s) for s in ('Cylinder','Cone','Cube')}
material_names={'linen':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_Fabric-_Bernhardt_Design_-_White_Linen','bronze':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_BNQ26_Satin_Warm_Bronze','oak':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_ETH_Oak_Natural'}
mats={k:unreal.load_asset(v) for k,v in material_names.items()}
if not all(isinstance(x,unreal.StaticMesh) for x in meshes.values()) or not all(isinstance(x,unreal.MaterialInterface) for x in mats.values()):raise RuntimeError('HOLD project assets missing')
def on_top(a,base_radius):
 c,e=a.get_actor_bounds(False)
 top=c.z+e.z
 for dx,dy in ((0,0),(-5,0),(5,0),(0,-5),(0,5),(-9,0),(9,0)):
  x=c.x+dx;y=c.y+dy
  if abs(dx)+base_radius>e.x-2 or abs(dy)+base_radius>e.y-2:continue
  heights=[];ok=True
  for ox,oy in ((0,0),(base_radius,0),(-base_radius,0),(0,base_radius),(0,-base_radius),(.7*base_radius,.7*base_radius),(-.7*base_radius,.7*base_radius),(.7*base_radius,-.7*base_radius),(-.7*base_radius,-.7*base_radius)):
   hit=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(x+ox,y+oy,top+20),unreal.Vector(x+ox,y+oy,top-18),unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignore,unreal.DrawDebugTrace.NONE,True)
   if not hit:ok=False;break
   row=hit.to_tuple()
   hactor=next((v for v in row if isinstance(v,unreal.Actor)),None)
   point=next((v for v in row if isinstance(v,unreal.Vector)),None)
   if not hactor or hactor.get_path_name()!=a.get_path_name() or not point:ok=False;break
   heights.append(point.z)
  if ok and max(heights)-min(heights)<2.0 and abs(sum(heights)/len(heights)-top)<4:
   return (x,y,sum(heights)/len(heights))
 return None
plan=[];hold=[]
for i,item in enumerate(nightstands):
 a=by_path.get(item['actor'])
 if not a or a.get_actor_label()!=item['label']:raise RuntimeError('HOLD source nightstand identity changed')
 c=a.get_components_by_class(unreal.StaticMeshComponent)
 if not c or not any(x.is_visible() for x in c):raise RuntimeError('HOLD source nightstand mesh hidden')
 role='LAMP' if i%2==0 else 'BOOKS'
 surface=on_top(a,5.0 if role=='LAMP' else 7.2)
 if not surface:
  hold.append({'actor':a.get_path_name(),'reason':'NO_NATIVE_FLAT_NIGHTSTAND_TOP'})
  continue
 x,y,z=surface
 if role=='LAMP':
  parts=[('BRASS_LAMP_BASE','Cylinder',(10.0,10.0,1.4),'bronze',.7),
         ('BRASS_LAMP_STEM','Cylinder',(1.7,1.7,22.0),'bronze',12.4),
         ('WARM_LINEN_LAMP_SHADE','Cone',(16.0,16.0,13.0),'linen',29.9)]
 else:
  parts=[('OAK_DESIGN_BOOK','Cube',(14.0,10.0,2.2),'oak',1.1),
         ('LINEN_DESIGN_BOOK','Cube',(12.5,9.0,1.6),'linen',3.0)]
 for part,mesh,dims,material,above in parts:
  label='P21_BEDSIDE_'+BATCH+'_'+UNIT+'_'+str(i)+'_'+part
  if label in visiblelabels:raise RuntimeError('HOLD decorative nightstand duplication')
  plan.append({'label':label,'mesh':mesh,'dims':dims,'mat':material,'location':[x,y,z+above],'nightstand':a.get_path_name(),'surface_z':z,'style':role})
old_sha={str(p):sha(p) for p in PROTECTED}
oldcopy=sha(COPY);sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
created=[];records=[];saved=False;status='NO_SUPPORTED_SOURCES';error=None
try:
 for item in plan:
  p=item['location']
  a=sub.spawn_actor_from_object(meshes[item['mesh']],unreal.Vector(*p),unreal.Rotator(pitch=0,yaw=0,roll=0))
  if not a:raise RuntimeError('HOLD bedside actor spawn failed')
  created.append(a)
  if a.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD new actor level ownership mismatch')
  a.set_actor_label(item['label'],True)
  a.set_actor_scale3d(unreal.Vector(*[d/100 for d in item['dims']]))
  components=a.get_components_by_class(unreal.StaticMeshComponent)
  if len(components)!=1:raise RuntimeError('HOLD bedside mesh component count')
  components[0].set_material(0,mats[item['mat']]);a.set_actor_enable_collision(False)
  cc,ee=a.get_actor_bounds(False)
  if (cc.z-ee.z)<item['surface_z']-.5 or (cc.z+ee.z)>item['surface_z']+39:raise RuntimeError('HOLD excessive vertical bedside object')
  records.append({'actor':a.get_path_name(),'label':a.get_actor_label(),'furniture_surface':item['nightstand'],'role':item['style'],'dimensions_cm':list(item['dims']),'material':material_names[item['mat']],'center_cm':[round(cc.x,2),round(cc.y,2),round(cc.z,2)]})
 if plan:
  if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):raise RuntimeError('HOLD copied bedroom level named-save failed')
  saved=True
  if sha(COPY)==oldcopy or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD copied map not saved/clean')
  status='PASS_BEDSIDE_TABLE_LAMPS_AND_BOOKS_NAMED_SAVED'
except Exception:
 error=traceback.format_exc()
 if not saved:
  for a in reversed(created):
   try:sub.destroy_actor(a)
   except Exception:pass
  status='HOLD_ROLLBACK_IN_MEMORY'
 else:status='HOLD_AFTER_NAMED_SAVE_RECONCILE'
finally:
 clean=all(sha(Path(p))==h for p,h in old_sha.items())
 if not clean:status='HOLD_PROTECTED_MAP_SHA_CHANGED'
 report={'schema':'phase21.r116.source_nightstand_decor.v1','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'unit':UNIT,'status':status,'source_nightstand_count':len(nightstands),'supported_nightstands':len(nightstands)-len(hold),'new_actor_count':len(records) if status.startswith('PASS') else 0,'records':records,'holds':hold,'copy_saved':saved,'saved_copy_sha256':sha(COPY) if saved else None,'protected_originals_and_other_unit_copies_unchanged':clean,'new_light_emitter_count':0,'new_asset_import_count':0,'save_all':False,'window_operations':0,'error':error}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('P21_R116_BEDSIDE '+json.dumps({'unit':UNIT,'status':status,'supported':len(nightstands)-len(hold),'new_actors':report['new_actor_count'],'holds':len(hold),'protected':clean,'receipt':str(OUT)}))
if status.startswith('HOLD'):raise RuntimeError('R116 not accepted')
