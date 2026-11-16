"""Phase21 original contemporary dining/coffee tabletop styling, per-unit only.

Uses R39/R42/R45/R48 actual saved new-furniture receipts, native line-traced
tables, existing project materials and primitives. No global scene or performance
audit, no other maps/material assets touched, no Save All, no UI/focus operations.
"""
import unreal,os,json,hashlib,datetime,math,traceback
from pathlib import Path
CFG=CONFIG
UNIT=CFG['unit'];BATCH=CFG['batch'];RECEIPTS=CFG['receipts']
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
if UNIT not in UNITS: raise RuntimeError('invalid unit')
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21'
OUT=ROOT/('placement/'+BATCH+'_'+UNIT+'_TABLE_VIGNETTES_NATIVE_RECEIPT.json')
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
UNITS_ALL=UNITS
PROTECT=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',
 *[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in UNITS_ALL],
 *[CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in UNITS_ALL if u!=UNIT]]
COPY=CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21.umap')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
if OUT.exists(): raise RuntimeError('Refusing to overwrite prior receipt')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD incorrect copied unit level')
dirty=[z.get_path_name() for z in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if dirty:
 # Recover the immediately preceding failed R111 transient spawn rollback.
 if dirty!=[PKG] or any(a.get_actor_label().startswith('P21_TABLETOP_R111A_ST_') for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()):
  raise RuntimeError('HOLD unknown dirty map/failed rollback residual '+str(dirty))
 if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):
  raise RuntimeError('HOLD failed to re-save reverted copy only')
 if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
  raise RuntimeError('HOLD copy remains dirty after source-only restoration')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q and q.is_rendering():raise RuntimeError('HOLD render active')
records=[];inputhash={}
for fn in RECEIPTS:
 f=ROOT/('placement/'+fn)
 d=json.loads(f.read_text(encoding='utf-8'))
 if d.get('status')!='PASS_NATIVE_FURNITURE_INSTALLED_AND_NAMED_SAVED' or d.get('unit')!=UNIT:
  raise RuntimeError('HOLD invalid native furnishing source receipt '+fn)
 inputhash[fn]=sha(f)
 for x in d['installed']:
  if x.get('role') in ('DINING_TABLE','COFFEE'):
   records.append(x)
if not records:raise RuntimeError('HOLD no actual installed table actors')
actorlist=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
actors={a.get_actor_label():a for a in actorlist}
ignore=[]
for a in actorlist:
 comps=a.get_components_by_class(unreal.PrimitiveComponent)
 if comps and not any(c.is_visible() for c in comps):
  ignore.append(a)
native_meshes={name:unreal.load_asset('/Engine/BasicShapes/'+name) for name in ('Cube','Cylinder','Sphere')}
matpaths={'ivory':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_Porcelain__Ivory',
  'bronze':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_BNQ26_Satin_Warm_Bronze',
  'olive':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_BNQ26_Smoky_Olive_Upholstery',
  'oak':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_ETH_Oak_Natural',
  'linen':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_Fabric-_Bernhardt_Design_-_White_Linen',
  'ginger':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_ETH_Fabric_Barrow_Ginger'}
mats={k:unreal.load_asset(p) for k,p in matpaths.items()}
if not all(isinstance(x,unreal.StaticMesh) for x in native_meshes.values()) or not all(isinstance(x,unreal.MaterialInterface) for x in mats.values()):
 raise RuntimeError('HOLD project primitive/material assets missing')
def test_surface(a,x,y,top,radius):
 pts=[(0,0),(-radius,0),(radius,0),(0,-radius),(0,radius),(-radius*.7,-radius*.7),(radius*.7,radius*.7),(-radius*.7,radius*.7),(radius*.7,-radius*.7)]
 samples=[];z_values=[]
 for dx,dy in pts:
  hit=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(x+dx,y+dy,top+25),unreal.Vector(x+dx,y+dy,top-22),unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignore,unreal.DrawDebugTrace.NONE,True)
  actor=next((v for v in hit.to_tuple() if isinstance(v,unreal.Actor)),None) if hit else None
  vector=next((v for v in hit.to_tuple() if isinstance(v,unreal.Vector)),None) if hit else None
  matched=actor is not None and actor.get_path_name()==a.get_path_name() and vector is not None
  if not matched: return None
  z_values.append(vector.z)
  samples.append({'offset':[dx,dy],'z_cm':round(vector.z,3)})
 if max(z_values)-min(z_values)>2.0:return None
 if abs(sum(z_values)/len(z_values)-top)>4:return None
 return {'x':x,'y':y,'surface_z':sum(z_values)/len(z_values),'samples':samples}
def pick_surface(a,radius,sign=0):
 c,e=a.get_actor_bounds(False);top=c.z+e.z
 dominant='X' if e.x>=e.y else 'Y'
 delta=min(22.0,max(0,(e.x if dominant=='X' else e.y)-radius-6))
 trials=[0,delta,-delta,delta*.5,-delta*.5]
 if sign<0:trials=[-delta,-delta*.5,0,delta*.5,delta]
 if sign>0:trials=[delta,delta*.5,0,-delta*.5,-delta]
 for off in trials:
  x=c.x+(off if dominant=='X' else 0)
  y=c.y+(off if dominant=='Y' else 0)
  if abs(x-c.x)+radius>e.x-2 or abs(y-c.y)+radius>e.y-2:continue
  hit=test_surface(a,x,y,top,radius)
  if hit:
   hit['source_center']=[c.x,c.y,c.z]
   hit['source_extents']=[e.x,e.y,e.z]
   hit['source_actor']=a.get_path_name()
   return hit
 return None
# Create a true, source-supported table styling plan without any scene mutations yet.
surfaces=[];holds=[]
for t in records:
 a=actors.get(t['new_label'])
 if not a or a.get_path_name()!=t['actor_path']:
  holds.append({'label':t['new_label'],'reason':'SOURCE_ACTOR_NOT_LOADED'});continue
 if not any(c.is_visible() for c in a.get_components_by_class(unreal.StaticMeshComponent)):
  holds.append({'label':t['new_label'],'reason':'SOURCE_FURNITURE_NOT_VISIBLE'});continue
 if t['role']=='DINING_TABLE':
  s=pick_surface(a,8.3,0)
  if s:surfaces.append({'role':'DINING','label':t['new_label'],'surface':s})
  else:holds.append({'label':t['new_label'],'reason':'NO_NATIVE_FLAT_8CM_RADIUS_DINING_SURFACE'})
 else:
  for direction,kind,radius in ((-1,'BOOKS',6.7),(1,'VASE',5.0)):
   s=pick_surface(a,radius,direction)
   if s and not any(x['surface']['source_actor']==s['source_actor'] and math.hypot(x['surface']['x']-s['x'],x['surface']['y']-s['y'])<23 for x in surfaces):
    surfaces.append({'role':kind,'label':t['new_label'],'surface':s})
   else:holds.append({'label':t['new_label'],'reason':'NO_SEPARATE_FLAT_SOURCE_SURFACE_FOR_'+kind})
if not surfaces:
 raise RuntimeError('HOLD all source surfaces unsupported, no actors modified')
existinglabels=set(actors)
plan=[]
for i,site in enumerate(surfaces):
 s=site['surface'];x,y,z=s['x'],s['y'],s['surface_z']
 if site['role']=='DINING':
  specs=[('LOW_STONE_CENTERPIECE','Cylinder',(16.0,16.0,3.0),'ivory',1.5),
         ('SCULPTURAL_OLIVE_OBJECT','Sphere',(5.0,5.0,5.0),'olive',5.5),
         ('EARTH_CERAMIC_OBJECT','Sphere',(5.5,5.5,5.5),'ginger',5.75),
         ('ACCENT_WARM_GOLD_OBJECT','Sphere',(4.0,4.0,4.0),'bronze',5.0)]
 elif site['role']=='BOOKS':
  specs=[('OAK_ART_BOOK','Cube',(15.0,10.0,2.1),'oak',1.05),
         ('LINEN_ART_BOOK','Cube',(13.8,9.0,1.6),'linen',2.9)]
 else:
  specs=[('CERAMIC_SCULPTURAL_VASE','Cylinder',(9.0,9.0,13.0),'ivory',6.5),
         ('BRONZE_VASE_LIP','Cylinder',(9.4,9.4,1.0),'bronze',13.5)]
 for j,(name,shape,dims,matkey,zoffset) in enumerate(specs):
  # Sculptural spheres in bowl have controlled side offsets; books/vases centered.
  ox=0;oy=0
  if site['role']=='DINING' and j>0:
   ox=(-3.0,3.0,0)[j-1];oy=(1.8,0,-2.5)[j-1]
  label='P21_TABLETOP_'+BATCH+'_'+UNIT+'_'+str(i)+'_'+name
  if label in existinglabels:raise RuntimeError('HOLD duplicate label '+label)
  plan.append({'label':label,'shape':shape,'dims':dims,'mat':matkey,'x':x+ox,'y':y+oy,'z':z+zoffset,'support_z':z,'source_actor':s['source_actor'],'style':site['role'],'src_label':site['label']})
old_hash={str(f):sha(f) for f in PROTECT}
originalcopy=sha(COPY)
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
spawned=[];installed=[];saved=False;status='HOLD_NOT_STARTED';error=None
try:
 for e in plan:
  obj=sub.spawn_actor_from_object(native_meshes[e['shape']],unreal.Vector(e['x'],e['y'],e['z']),unreal.Rotator(pitch=0,yaw=0,roll=0))
  if not obj:raise RuntimeError('HOLD native decor actor spawn failed')
  spawned.append(obj)
  if obj.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD actor spawned into wrong level')
  obj.set_actor_label(e['label'],True)
  obj.set_actor_scale3d(unreal.Vector(*[v/100 for v in e['dims']]))
  comps=obj.get_components_by_class(unreal.StaticMeshComponent)
  if len(comps)!=1:raise RuntimeError('HOLD primitive mesh component count')
  comps[0].set_material(0,mats[e['mat']])
  obj.set_actor_enable_collision(False)
  cc,ee=obj.get_actor_bounds(False)
  if abs(cc.x-e['x'])>.2 or abs(cc.y-e['y'])>.2 or (cc.z-ee.z)<e['support_z']-.5 or (cc.z+ee.z)>e['support_z']+22:
   raise RuntimeError('HOLD installed table vignette bounds not credible')
  installed.append({'actor':obj.get_path_name(),'label':obj.get_actor_label(),'source_table':e['source_actor'],'role':e['style'],'mesh':e['shape'],'material':matpaths[e['mat']],'dimensions_cm':list(e['dims']),'position_cm':[round(cc.x,3),round(cc.y,3),round(cc.z,3)],'source_top_cm':round(e['support_z'],3),'collision_off':True})
 if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):raise RuntimeError('HOLD named save copy failed')
 saved=True
 if sha(COPY)==originalcopy or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD copy save hash/clean failed')
 if not all(sha(Path(p))==h for p,h in old_hash.items()):raise RuntimeError('HOLD protected original/other copy modified')
 status='PASS_TABLETOP_VIGNETTES_NATIVE_NAMED_SAVED'
except Exception:
 error=traceback.format_exc()
 if not saved:
  for a in reversed(spawned):
   try:sub.destroy_actor(a)
   except Exception:pass
  status='HOLD_TABLETOP_ROLLED_BACK_IN_MEMORY'
 else:
  status='HOLD_AFTER_NAMED_SAVE_RECONCILE'
finally:
 protect_clean=all(sha(Path(p))==h for p,h in old_hash.items())
 if not protect_clean:status='HOLD_PROTECTED_MAP_CHANGED'
 report={'schema':'phase21.r111.native_dining_coffee_source_styling.v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pid':os.getpid(),'status':status,
 'unit':UNIT,'source_tables':len(records),'source_tables_styled':len(set(x['source_table'] for x in installed)) if status.startswith('PASS') else 0,
 'actual_new_actors':len(installed) if status.startswith('PASS') else 0,
 'vignettes':len(surfaces),'skipped':holds,'native_source_sha256':inputhash,'actor_records':installed,
 'named_saved_unit':PKG if saved else None,'saved_map_sha256':sha(COPY) if saved else None,
 'originals_and_other_unit_maps_unchanged':protect_clean,'material_assets_modified':0,'new_asset_imports':0,'save_all':False,'window_operations':0,'error':error}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('P21_R111_TABLES '+json.dumps({'status':status,'unit':UNIT,'source_tables':len(records),'styled':report['source_tables_styled'],'new_actors':report['actual_new_actors'],'skipped':len(holds),'protected':protect_clean,'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError('R111 did not complete: inspect receipt')


