"""Recover receipt only: R112 named-saved 16 tabletop actors before final-report KeyError.
READ-ONLY; do not spawn, edit, or save any Unreal actor/asset.
"""
import unreal,json,os,hashlib,datetime,collections
from pathlib import Path
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=ROOT/'placement/R113A_ST_SOURCE_TABLETOP_INSTALLED_READBACK.json'
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthTriplex_P21'
COPY=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\InteriorCopies\L_W1529_SouthTriplex_P21.umap')
PREFIX='P21_TABLETOP_R112A_ST_SouthTriplex_'
if OUT.exists():raise RuntimeError('R113 receipt exists')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD wrong world')
rows=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 if not a.get_actor_label().startswith(PREFIX):continue
 c=a.get_components_by_class(unreal.StaticMeshComponent)
 if len(c)!=1 or not c[0].is_visible():raise RuntimeError('HOLD missing visible tabletop component')
 if a.get_path_name().split(':PersistentLevel.')[0].split('.')[0]!=PKG:raise RuntimeError('HOLD wrong actor owner')
 cen,ext=a.get_actor_bounds(False)
 rows.append({'label':a.get_actor_label(),'path':a.get_path_name(),'mesh':c[0].get_editor_property('static_mesh').get_path_name(),'material':c[0].get_material(0).get_path_name(),'center_cm':[round(cen.x,2),round(cen.y,2),round(cen.z,2)],'extents_cm':[round(ext.x,2),round(ext.y,2),round(ext.z,2)]})
types=collections.Counter('DINING' if 'STONE_CENTERPIECE' in x['label'] or 'SCULPTURAL' in x['label'] or 'EARTH_' in x['label'] or 'ACCENT_WARM' in x['label'] else 'COFFEE' for x in rows)
dirty=[str(x.get_path_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
status='PASS_16_ACTUAL_ST_TABLETOP_ACTORS_SAVED' if len(rows)==16 and not dirty else 'HOLD_TABLETOP_RECONCILIATION'
rec={'schema':'phase21.r113.st.saved_dining_coffee_actual_readback','pid':os.getpid(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
  'status':status,'saved_copy_sha256':hashlib.sha256(COPY.read_bytes()).hexdigest(),'world':w.get_path_name(),
  'actual_visible_actor_count':len(rows),'actor_records':rows,'categories':dict(types),'map_dirty':dirty,'read_only':True,'save_all':False}
OUT.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
print('P21_R113_ACTUAL '+json.dumps({'status':status,'new_tabletop_actors':len(rows),'dirty':dirty,'receipt':str(OUT)}))
if not status.startswith('PASS'):raise RuntimeError('R113 not accepted')
