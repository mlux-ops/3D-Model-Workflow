"""Phase21 kitchen countertop residential styling in the loaded copied level.
Adds original warm oak boards, ivory ceramics and olive fruit bowls at actual
flat counter surfaces near modeled kitchen appliances. 0-2 source counters.
No production map edits, no new imports, no window manipulation, named-save only.
"""
import unreal,os,json,hashlib,datetime,math,traceback
from pathlib import Path
CFG=CONFIG;UNIT=CFG['unit'];BATCH=CFG['batch']
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
if UNIT not in UNITS:raise RuntimeError('invalid unit')
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=ROOT/('placement/'+BATCH+'_'+UNIT+'_KITCHEN_NATIVE_RECEIPT.json')
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21'
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
COPY=CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21.umap')
PROTECT=[CONTENT/'Wieland1529/L_Site_M4.umap',CONTENT/'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',
 *[CONTENT/('Wieland1529/Interiors/Levels/L_W1529_'+u+'.umap') for u in UNITS],
 *[CONTENT/('Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.umap') for u in UNITS if u!=UNIT]]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if OUT.exists():raise RuntimeError('HOLD R115 receipt already exists')
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not world or world.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD wrong current level')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD other dirty work present')
queue=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if queue and queue.is_rendering():raise RuntimeError('HOLD MRQ active')
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
ignore=[]
counters=[];kitchen_anchors=[];exclusions=[];existing_decor=[]
for a in actors:
 label=a.get_actor_label();low=label.lower()
 mesh=a.get_components_by_class(unreal.StaticMeshComponent)
 if mesh and not any(c.is_visible() for c in mesh):ignore.append(a);continue
 cen,ext=a.get_actor_bounds(False)
 if any(x in low for x in ('refrigerator','cooktop','dishwasher','range','oven','kitchen_appliance','stove')) and all(e>3 for e in (ext.x,ext.y,ext.z)) and 'hood' not in low:
  kitchen_anchors.append((a,cen,ext))
 if 'countertop' in low and (low.startswith('casework_') or low.startswith('countertop') or low.startswith('furniture_countertop')) and ext.x>=34 and ext.y>=16 and ext.z<75:
  counters.append((a,cen,ext))
 if any(x in low for x in ('sink','faucet','cooktop','range','stove','hob','toilet')):
  if ext.x>2 and ext.y>2:exclusions.append((a,cen,ext))
 if label.startswith('P21_'):
  existing_decor.append((a,cen,ext))
shape={n:unreal.load_asset('/Engine/BasicShapes/'+n) for n in ('Cube','Cylinder','Sphere')}
matpaths={
 'oak':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_ETH_Oak_Natural',
 'ivory':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_Porcelain__Ivory',
 'linen':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_Fabric-_Bernhardt_Design_-_White_Linen',
 'olive':'/Game/Wieland1529/Materials/Candidates/MI_W1529_C_BNQ26_Smoky_Olive_Upholstery',
 'bronze':'/Game/Wieland1529/Materials/Rebuilt/MI_W1529_R_BNQ26_Satin_Warm_Bronze'}
materials={name:unreal.load_asset(path) for name,path in matpaths.items()}
if not all(isinstance(x,unreal.StaticMesh) for x in shape.values()) or not all(isinstance(x,unreal.MaterialInterface) for x in materials.values()):raise RuntimeError('HOLD required existing project assets unavailable')
def counterscore(counter):
 a,c,e=counter;top=c.z+e.z
 best=None
 for anchor,ac,ae in kitchen_anchors:
  d=math.hypot(ac.x-c.x,ac.y-c.y)
  dz=abs(ac.z-top)
  if d>300 or dz>180:continue
  score=d+dz*.28
  if best is None or score<best:best=score
 return best
candidate_counters=[(counter,counterscore(counter)) for counter in counters]
candidate_counters=[(a,score) for a,score in candidate_counters if score is not None]
candidate_counters.sort(key=lambda x:x[1])
def find_surface(counter,direction,rad):
 a,c,e=counter;top=c.z+e.z
 horizontal='X' if e.x>=e.y else 'Y'
 shift=min(24.,max(0.,(e.x if horizontal=='X' else e.y)-rad-5))
 offsets=[shift*direction,0,-shift*direction,shift*.5*direction,-shift*.5*direction]
 for off in offsets:
  x=c.x+(off if horizontal=='X' else 0)
  y=c.y+(off if horizontal=='Y' else 0)
  if abs(x-c.x)+rad>e.x-2 or abs(y-c.y)+rad>e.y-2:continue
  # Prevent small items from hiding a sink, tap or cooktop, and avoid duplicate props.
  if any(abs(zc.z-top)<95 and abs(x-zc.x)<ze.x+rad+5 and abs(y-zc.y)<ze.y+rad+5 for _,zc,ze in exclusions):continue
  if any(abs(zc.z-top)<60 and abs(x-zc.x)<ze.x+rad+2 and abs(y-zc.y)<ze.y+rad+2 for _,zc,ze in existing_decor):continue
  heights=[];ok=True
  for sx,sy in ((0,0),(-rad,0),(rad,0),(0,-rad),(0,rad),(-.7*rad,-.7*rad),(.7*rad,.7*rad),(.7*rad,-.7*rad),(-.7*rad,.7*rad)):
   hit=unreal.SystemLibrary.line_trace_single(world,unreal.Vector(x+sx,y+sy,top+22),unreal.Vector(x+sx,y+sy,top-18),unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignore,unreal.DrawDebugTrace.NONE,True)
   if not hit:ok=False;break
   contents=hit.to_tuple()
   actor=next((v for v in contents if isinstance(v,unreal.Actor)),None)
   h=next((v for v in contents if isinstance(v,unreal.Vector)),None)
   if not actor or actor.get_path_name()!=a.get_path_name() or not h:ok=False;break
   heights.append(h.z)
  if not ok or max(heights)-min(heights)>1.6 or abs(sum(heights)/len(heights)-top)>3:continue
  return {'counter':a.get_path_name(),'counter_label':a.get_actor_label(),'x':x,'y':y,'top':sum(heights)/len(heights),'radius':rad}
 return None
selected=[];used_counters=set();holds=[]
for counter,score in candidate_counters:
 a,c,e=counter
 if len(used_counters)>=2:break
 if a.get_path_name() in used_counters:continue
 board=find_surface(counter,-1,7.2)
 bowl=find_surface(counter,1,6.2)
 if board and bowl and math.hypot(board['x']-bowl['x'],board['y']-bowl['y'])<22:
  bowl=None
 if board or bowl:
  used_counters.add(a.get_path_name())
  if board:selected.append(('BOARD',board))
  if bowl:selected.append(('BOWL',bowl))
 else:holds.append({'counter':a.get_path_name(),'reason':'NO_SUPPORTED_CLEAR_KITCHEN_COUNTER_FOOTPRINT'})
plan=[]
for i,(role,s) in enumerate(selected):
 if role=='BOARD':
  specs=[('NATURAL_OAK_BOARD','Cube',(18.0,12.0,1.5),'oak',.75,0,0),
         ('LINEN_TEA_TOWEL','Cube',(15.0,8.0,.7),'linen',1.85,0,0)]
 else:
  specs=[('SCULPTURAL_CERAMIC_BOWL','Cylinder',(12.0,12.0,3.0),'ivory',1.5,0,0),
         ('OLIVE_FRESH_FRUIT','Sphere',(4.5,4.5,4.5),'olive',4.8,-2.1,0),
         ('GINGER_FRESH_FRUIT','Sphere',(4.5,4.5,4.5),'bronze',4.8,2.1,0)]
 for name,primitive,dims,mat,above,dx,dy in specs:
  plan.append({'label':'P21_KITCHEN_'+BATCH+'_'+UNIT+'_'+str(i)+'_'+name,'shape':primitive,'dims':dims,'mat':mat,'x':s['x']+dx,'y':s['y']+dy,'z':s['top']+above,'support':s})
original_sha={str(p):sha(p) for p in PROTECT};copyhash=sha(COPY)
sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
spawned=[];installed=[];saved=False;status='HOLD_NO_INSTALL';error=None
try:
 for item in plan:
  obj=sub.spawn_actor_from_object(shape[item['shape']],unreal.Vector(item['x'],item['y'],item['z']),unreal.Rotator(pitch=0,yaw=0,roll=0))
  if not obj:raise RuntimeError('HOLD kitchen object spawn failed')
  spawned.append(obj)
  if obj.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD spawned into original/other level')
  obj.set_actor_label(item['label'],True)
  obj.set_actor_scale3d(unreal.Vector(*[v/100 for v in item['dims']]))
  cmp=obj.get_components_by_class(unreal.StaticMeshComponent)
  if len(cmp)!=1:raise RuntimeError('HOLD bad primitive component count')
  cmp[0].set_material(0,materials[item['mat']])
  obj.set_actor_enable_collision(False)
  cc,ee=obj.get_actor_bounds(False)
  if cc.z-ee.z<item['support']['top']-.5 or cc.z+ee.z>item['support']['top']+12:raise RuntimeError('HOLD counter item incorrect height')
  installed.append({'actor':obj.get_path_name(),'label':obj.get_actor_label(),'support_countertop':item['support']['counter'],'role':'kitchen styling','dimensions_cm':list(item['dims']),'material':matpaths[item['mat']],'center_cm':[round(cc.x,2),round(cc.y,2),round(cc.z,2)]})
 if plan:
  if not unreal.EditorAssetLibrary.save_asset(PKG,only_if_is_dirty=False):raise RuntimeError('HOLD copied unit named save failed')
  saved=True
  if sha(COPY)==copyhash or unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD saved source hash or dirty copy')
  status='PASS_NATIVE_KITCHEN_COUNTER_STYLING_NAMED_SAVED'
 else:status='NO_SOURCE_VERIFIED_KITCHEN_COUNTER_POSITIONS_NO_SCENE_CHANGE'
except Exception:
 error=traceback.format_exc()
 if not saved:
  for a in reversed(spawned):
   try:sub.destroy_actor(a)
   except Exception:pass
  status='HOLD_ROLLBACK_IN_MEMORY'
 else:status='HOLD_AFTER_NAMED_SAVE'
finally:
 clean=all(sha(Path(p))==h for p,h in original_sha.items())
 if not clean:status='HOLD_PROTECTED_ORIGINAL_MAP_CHANGED'
 report={'schema':'phase21.r115.verified_kitchen_counter_styling.v1','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'pid':os.getpid(),'status':status,'unit':UNIT,'appliance_anchors':len(kitchen_anchors),'native_countertop_candidates':len(candidate_counters),
  'styled_countertops':len(used_counters),'new_actor_count':len(installed) if status.startswith('PASS') else 0,
  'items':installed,'skipped':holds,'map_named_saved':saved,'saved_copy_sha256':sha(COPY) if saved else None,
  'protected_maps_unchanged':clean,'new_asset_imports':0,'source_material_asset_edits':0,'save_all':False,'window_actions':0,'error':error}
 OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print('P21_R115_KITCHEN '+json.dumps({'unit':UNIT,'status':status,'styled_countertops':len(used_counters),'new_actors':report['new_actor_count'],'candidate_counters':len(candidate_counters),'appliances':len(kitchen_anchors),'protected':clean,'receipt':str(OUT)}))
if status.startswith('HOLD'):raise RuntimeError('R115 kitchen batch not accepted')
