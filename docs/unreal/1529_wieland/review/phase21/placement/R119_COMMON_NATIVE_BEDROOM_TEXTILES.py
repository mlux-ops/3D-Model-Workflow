"""Phase21 compact linen throws on actual modeled mattress-supporting bed surfaces.
Uses 9 native source-mesh surface hits per throw footprint, not room assumptions.
Changes only one loaded Phase21 copied interior, named-save; no UI, no Save All.
"""
import unreal,os,json,hashlib,datetime,traceback,collections
from pathlib import Path
cfg=CONFIG;UNIT=cfg['unit'];BATCH=cfg['batch']
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
if UNIT not in UNITS:raise RuntimeError('HOLD unknown unit')
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
SRC=ROOT/'placement/R21_ACTUAL_BEDROOM_FURNISHING_NATIVE_RECEIPT.json'
OUT=ROOT/('placement/'+BATCH+'_'+UNIT+'_BED_THROW_NATIVE_RECEIPT.json')
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21'
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
COPY=CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21.umap')
PROTECT=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',
 *[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in UNITS],
 *[CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in UNITS if u!=UNIT]]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('HOLD duplicate batch')
ref=json.loads(SRC.read_text(encoding='utf-8'))
if ref['status']!='APPLIED_50_NEW_BEDROOM_FURNITURE_ACTORS_NAMED_SAVED':raise RuntimeError('HOLD bed sources unavailable')
beds=[i for i in ref['actor_records'] if i['owner']==UNIT and i['role']=='bed']
if len(beds) not in (4,5):raise RuntimeError('HOLD unexpected modeled bed count')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD wrong copied level')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD unrelated dirty map')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q and q.is_rendering():raise RuntimeError('HOLD render active')
act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
by_path={a.get_path_name():a for a in act}
labels={a.get_actor_label() for a in act}
ignore=[]
for a in act:
 comps=a.get_components_by_class(unreal.PrimitiveComponent)
 if comps and not any(c.is_visible() for c in comps):ignore.append(a)
box=unreal.load_asset('/Engine/BasicShapes/Cube')
matpaths={'linen':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_Fabric-_Bernhardt_Design_-_White_Linen',
 'ginger':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_ETH_Fabric_Barrow_Ginger',
 'olive':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_BNQ26_Smoky_Olive_Upholstery'}
mats={k:unreal.load_asset(p) for k,p in matpaths.items()}
if not isinstance(box,unreal.StaticMesh) or not all(isinstance(x,unreal.MaterialInterface) for x in mats.values()):raise RuntimeError('HOLD original wool/linen/olive assets missing')
def candidate(a):
 c,e=a.get_actor_bounds(False);top=c.z+e.z;bottom=c.z-e.z
 is_x=e.x>=e.y
 # Long-direction offset toward a mattress end; choose a truly flat supported side.
 long=e.x if is_x else e.y;short=e.y if is_x else e.x
 across=84.0;along=38.0
 if short<across/2+8 or long<along/2+30:return None
 outputs=[]
 for direction in (-1,1):
  shift=direction*min(long*.38,long-along/2-10)
  x=c.x+(shift if is_x else 0);y=c.y+(shift if not is_x else 0)
  dims=(along,across) if is_x else (across,along)
  if abs(x-c.x)+dims[0]/2>e.x-6 or abs(y-c.y)+dims[1]/2>e.y-6:continue
  xs=[-dims[0]*.46,0,dims[0]*.46];ys=[-dims[1]*.46,0,dims[1]*.46]
  height=[];good=True
  for dx in xs:
   for dy in ys:
    hit=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(x+dx,y+dy,top+18),unreal.Vector(x+dx,y+dy,bottom+16),unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignore,unreal.DrawDebugTrace.NONE,True)
    if not hit:good=False;break
    h=hit.to_tuple()
    actor=next((v for v in h if isinstance(v,unreal.Actor)),None)
    impact=next((v for v in h if isinstance(v,unreal.Vector)),None)
    if not actor or actor.get_path_name()!=a.get_path_name() or not impact:good=False;break
    height.append(impact.z)
   if not good:break
  if not good or max(height)-min(height)>2.3:continue
  surface=sum(height)/len(height)
  if surface<bottom+22 or surface>bottom+102:continue
  outputs.append({'x':x,'y':y,'support_z':surface,'dimensions_cm':dims,'bed':a.get_path_name(),'top_bed_height':surface-bottom,'source_extents':[e.x,e.y,e.z]})
 return min(outputs,key=lambda r:r['support_z']) if outputs else None
sites=[];skipped=[]
for i,rec in enumerate(beds):
 a=by_path.get(rec['actor'])
 if not a or a.get_actor_label()!=rec['label']:raise RuntimeError('HOLD source bed actor identity')
 s=candidate(a)
 if s:sites.append((i,rec,s))
 else:skipped.append({'bed':rec['actor'],'reason':'NO_LARGE_FLAT_MATTRESS_SURFACE_WITH_TRACED_84X38_AREA'})
plan=[]
for i,rec,s in sites:
 x,y,z=s['x'],s['y'],s['support_z'];dim=s['dimensions_cm']
 style='ginger' if i%3==0 else 'olive' if i%3==1 else 'linen'
 pieces=[('FOLDED_NATURAL_LINEN_THROW','Cube',(dim[0],dim[1],1.8),'linen',.9,0),
         ('CONTRAST_WOVEN_EDGE','Cube',(dim[0],2.0,.6),style,2.1,dim[1]*.4)]
 for name,shape,dims,material,above,offset in pieces:
  xx=x;yy=y
  if name=='CONTRAST_WOVEN_EDGE':
   if dim[0]>dim[1]:yy=y+offset
   else:xx=x+offset
  label='P21_BEDTHROW_'+BATCH+'_'+UNIT+'_'+str(i)+'_'+name
  if label in labels:raise RuntimeError('HOLD preexisting duplicate textile label')
  plan.append({'label':label,'xyz':(xx,yy,z+above),'dims':dims,'material':material,'bed':rec['actor'],'surface_z':z,'original_bed_dims':s['dimensions_cm']})
old_sha={str(p):sha(p) for p in PROTECT};oldcopy=sha(COPY)
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
spawned=[];installed=[];saved=False;status='NO_SUPPORTED_MATTRESS_SURFACE_NO_SCENE_CHANGE';error=None
try:
 for item in plan:
  obj=sub.spawn_actor_from_object(box,unreal.Vector(*item['xyz']),unreal.Rotator(pitch=0,yaw=0,roll=0))
  if not obj:raise RuntimeError('HOLD bed textile spawn failed')
  spawned.append(obj)
  if obj.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD wrong copied level for textile')
  obj.set_actor_label(item['label'],True)
  obj.set_actor_scale3d(unreal.Vector(*[d/100 for d in item['dims']]))
  comp=obj.get_components_by_class(unreal.StaticMeshComponent)
  if len(comp)!=1:raise RuntimeError('HOLD textile component count')
  comp[0].set_material(0,mats[item['material']]);obj.set_actor_enable_collision(False)
  c,e=obj.get_actor_bounds(False)
  if c.z-e.z<item['surface_z']-.3 or c.z+e.z>item['surface_z']+3:
   raise RuntimeError('HOLD folded textile above supported bed surface')
  installed.append({'actor':obj.get_path_name(),'label':obj.get_actor_label(),'bed_actor':item['bed'],'size_cm':list(item['dims']),'material':matpaths[item['material']],'supported_source_z_cm':item['surface_z']})
 if plan:
  if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):raise RuntimeError('HOLD named copied level save failed')
  saved=True
  if sha(COPY)==oldcopy or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD named-save verification failed')
  status='PASS_FOLDED_BED_TEXTILES_NAMED_SAVED'
except Exception:
 error=traceback.format_exc()
 if not saved:
  for a in reversed(spawned):
   try:sub.destroy_actor(a)
   except Exception:pass
  status='HOLD_ROLLED_BACK_IN_MEMORY'
 else:status='HOLD_AFTER_NAMED_SAVE_RECONCILE'
finally:
 clean=all(sha(Path(p))==h for p,h in old_sha.items())
 if not clean:status='HOLD_ORIGINAL_SOURCE_OR_OTHER_UNIT_CHANGED'
 receipt={'schema':'phase21.r119.mattress_supported_bed_textiles.v1','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'unit':UNIT,'status':status,'source_beds':len(beds),'textile_supported_beds':len(sites),'new_actor_count':len(installed) if status.startswith('PASS') else 0,'actor_records':installed,'holds':skipped,'named_saved':saved,'copy_sha256':sha(COPY) if saved else None,'originals_unchanged':clean,'model_imports':0,'save_all':False,'focus_operations':0,'error':error}
 OUT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
 print('P21_R119_BEDTEXTILES '+json.dumps({'status':status,'unit':UNIT,'source_beds':len(beds),'supported':len(sites),'new_actors':receipt['new_actor_count'],'holds':len(skipped),'protected':clean,'receipt':str(OUT)}))
if status.startswith('HOLD'):raise RuntimeError('R119 bed textiles aborted: '+str(OUT))
