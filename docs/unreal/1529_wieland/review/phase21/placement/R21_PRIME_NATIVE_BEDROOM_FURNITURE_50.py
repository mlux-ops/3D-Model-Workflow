"""R19 guarded installed bedroom furnishings in four Phase21 copies.

Reuses source-proven beds/nightstands at exact previously furnished positions,
chooses alternate saved native meshes when possible, and fits to old AABB so
circulation/door boxes cannot grow. No original levels, materials or Save All.
"""
import unreal,json,hashlib,datetime,os,collections,traceback
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=BASE/'placement/R21_ACTUAL_BEDROOM_FURNISHING_NATIVE_RECEIPT.json'
PRE=BASE/'existing_removal/native_r13/R13_UNMODIFIED_LIVE_COPY_FURNITURE_BEFORE.json'
APPLIED=BASE/'existing_removal/native_r13/R13_COPY_FURNITURE_HIDE_NAMED_SAVE_RECEIPT.json'
CAT=BASE/'asset_library/R02_REUSABLE_NATIVE_FURNITURE_ASSET_CATALOG.json'
MASTER='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
LEVEL_PREFIX='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
PROTECT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529')
ORIGINALS=[PROTECT/'L_Site_M4.umap', *[PROTECT/('Interiors/Levels/L_W1529_'+u+'.umap') for u in UNITS]]
if OUT.exists():raise RuntimeError('HOLD R19 already recorded')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world.get_path_name().split('.')[0]!=MASTER:raise RuntimeError('HOLD wrong world')
q=unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
if q and q.is_rendering():raise RuntimeError('HOLD editor rendering')
if not PRE.exists() or not APPLIED.exists():raise RuntimeError('HOLD R13 evidence missing')
old=json.loads(PRE.read_text(encoding='utf-8'))
apply=json.loads(APPLIED.read_text(encoding='utf-8'))
if apply['status']!='APPLIED_AND_FOUR_COPIED_LEVELS_NAMED_SAVED' or len(old['entries'])!=195:raise RuntimeError('HOLD R13 not accepted')
lib=json.loads(CAT.read_text(encoding='utf-8'))['source_meshes']
bycat=collections.defaultdict(list)
for x in lib:
 if x['ue_native_saved_asset']:
  bycat[x['category']].append(x['asset_path'])
if len(bycat['bed'])<4 or len(bycat['nightstand'])<2:raise RuntimeError('HOLD incomplete reused asset library')
actors={a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
source=[]
for row in old['entries']:
 label=row['label']
 if label.startswith('Furniture_Bed_simpleBoxFrame_'):
  role='bed'
 elif label.startswith('Furniture_Table-Night_Stand_'):
  role='nightstand'
 else:continue
 orig=actors.get(row['copy_path'])
 if orig is None or orig.get_actor_label()!=label:raise RuntimeError('HOLD original furniture identity mismatch '+row['copy_path'])
 for c in orig.get_components_by_class(unreal.StaticMeshComponent):
  if c.is_visible():raise RuntimeError('HOLD R13 furniture is visible; no replacement yet '+label)
 source.append((row,orig,role))
counts=collections.Counter(role for _,_,role in source)
if counts!={'bed':18,'nightstand':32}:raise RuntimeError('HOLD original bedroom count changed '+str(counts))
original_hash={str(p):sha(p) for p in ORIGINALS}
# Compile every source target before spawning.
commands=[]
for index,(row,old_actor,role) in enumerate(source):
 owner=row['unit']; level=LEVEL_PREFIX+owner+'_P21'
 opts=bycat[role]
 orig_asset=row['components'][0]['mesh'].split('.')[0]
 if role=='bed':
  subset=[x for x in opts if (('King' in x)==('King' in row['label']))]
  if len(subset)<2:raise RuntimeError('HOLD king/queen bed variant unavailable')
 else:subset=opts
 alternate=next((mesh for mesh in subset if mesh!=orig_asset),subset[0])
 if not unreal.EditorAssetLibrary.does_asset_exist(alternate):raise RuntimeError('HOLD saved UE mesh unavailable '+alternate)
 mesh=unreal.load_asset(alternate)
 if not mesh or not isinstance(mesh,unreal.StaticMesh):raise RuntimeError('HOLD imported asset not StaticMesh')
 c,ex=old_actor.get_actor_bounds(False)
 if ex.x<=1 or ex.y<=1 or ex.z<=1:raise RuntimeError('HOLD source bbox unmeasured')
 if old_actor.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=level:raise RuntimeError('HOLD original copy owner mismatch')
 commands.append({'owner':owner,'level':level,'role':role,'old':old_actor,'oldpath':row['copy_path'],
    'source_bbox_center':(c.x,c.y,c.z),'source_bbox_extents':(ex.x,ex.y,ex.z),
    'source_floor_z':c.z-ex.z,'rot':old_actor.get_actor_rotation(),'asset':mesh,'asset_path':alternate,
    'newlabel':('P21_NEW_'+owner+'_'+role.upper()+'_'+row['copy_path'].split(':PersistentLevel.')[-1])})
if len(commands)!=50:raise RuntimeError('HOLD wrong replacement count')
subsystem=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
spawned=[];info=[];saved=[]
status='HOLD_STARTED'
try:
 for cmd in commands:
  if not level_editor.set_current_level_by_name(cmd['level'].split('/')[-1]):raise RuntimeError('HOLD cannot set current copy level')
  c=cmd['source_bbox_center'];e=cmd['source_bbox_extents']
  a=subsystem.spawn_actor_from_object(cmd['asset'],unreal.Vector(c[0],c[1],c[2]),cmd['rot'])
  if a is None:raise RuntimeError('HOLD asset spawn failed')
  spawned.append(a)
  a.set_actor_label(cmd['newlabel'],True)
  a_path=a.get_path_name()
  if a_path.split(':PersistentLevel.')[0].split('.')[0]!=cmd['level']:
   raise RuntimeError('HOLD spawned actor went into wrong owning sublevel '+a_path)
  cc,ee=a.get_actor_bounds(False)
  if min(ee.x,ee.y,ee.z)<0.25:raise RuntimeError('HOLD new furniture has invalid mesh bounds')
  if cmd['role']=='bed':
   # Several source Revit export bed variants have X/Y axes exchanged. A 90-deg
   # alternative is tested only against the known original furniture footprint.
   # This is not a guessed wall/room orientation or a free-placement operation.
   rot=cmd['rot']
   ratio0=min(0.96*e[0]/ee.x,0.96*e[1]/ee.y)
   altrot=unreal.Rotator(rot.pitch,rot.yaw+90.0,rot.roll)
   a.set_actor_rotation(altrot,False)
   _c,alt_ex=a.get_actor_bounds(False)
   ratio90=min(0.96*e[0]/alt_ex.x,0.96*e[1]/alt_ex.y)
   if ratio90>ratio0:
    cc,ee=_c,alt_ex
   else:
    a.set_actor_rotation(rot,False)
    cc,ee=a.get_actor_bounds(False)
  factor=min(1.0,0.96*e[0]/ee.x,0.96*e[1]/ee.y)
  if factor<0.75:raise RuntimeError('HOLD new furniture too different in size; source bbox inadequate '+a_path)
  a.set_actor_scale3d(unreal.Vector(factor,factor,factor))
  cc,ee=a.get_actor_bounds(False)
  target=unreal.Vector(c[0],c[1],cmd['source_floor_z']+ee.z)
  pos=a.get_actor_location()
  a.set_actor_location(pos+unreal.Vector(target.x-cc.x,target.y-cc.y,target.z-cc.z),False,False)
  cc,ee=a.get_actor_bounds(False)
  if ee.x>e[0]+1 or ee.y>e[1]+1 or abs((cc.z-ee.z)-cmd['source_floor_z'])>2:
   raise RuntimeError('HOLD new furniture exceeds source XY bbox or floor datum')
  info.append({'owner':cmd['owner'],'role':cmd['role'],'actor':a.get_path_name(),
    'label':a.get_actor_label(),'mesh':cmd['asset_path'],
    'source_hidden_actor':cmd['oldpath'],'source_floor_z_cm':cmd['source_floor_z'],
    'fit_uniform_scale':round(factor,6),'new_bounds_center_cm':[round(cc.x,2),round(cc.y,2),round(cc.z,2)],
    'new_bounds_extent_cm':[round(ee.x,2),round(ee.y,2),round(ee.z,2)]})
 # Do NOT write to any source map or unrelated dirty assets.
 for unit in UNITS:
  path=LEVEL_PREFIX+unit+'_P21'
  if not unreal.EditorAssetLibrary.save_asset(path,only_if_is_dirty=False):raise RuntimeError('HOLD named save failed '+path)
  saved.append(path)
 status='APPLIED_50_NEW_BEDROOM_FURNITURE_ACTORS_NAMED_SAVED'
except Exception as exc:
 error=traceback.format_exc()
 for a in reversed(spawned):
  try:subsystem.destroy_actor(a)
  except Exception:pass
 status='HOLD_SPAWN_ROLLED_BACK_IN_MEMORY_CHECK_SAVED_COPIES'
finally:
 clean_originals=all(Path(p).exists() and sha(Path(p))==h for p,h in original_hash.items())
 if not clean_originals:status='HOLD_ORIGINAL_MAP_SHA_CHANGED'
 receipt={'schema':'phase21.r19.native_bedroom_replacement','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'pid':os.getpid(),'status':status,'actor_records':info,'placed_actor_count':len(info) if status.startswith('APPLIED') else 0,
  'attempted_actor_count':len(spawned),'source_category_count':dict(counts),'saved_copied_levels':saved,
  'original_maps_unchanged':clean_originals,'protected_materials_saved':False,'save_all_called':False,
  'error':locals().get('error'),'root_map_saved':False}
 OUT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('R19_ACTUAL_SCENE_RESULT '+json.dumps({'status':status,'placed':receipt['placed_actor_count'],
    'attempted':len(spawned),'source_unchanged':clean_originals,'saved_copies':len(saved),'receipt':str(OUT)}))
if not status.startswith('APPLIED'):raise RuntimeError('Phase21 R19 failed: see '+str(OUT))


