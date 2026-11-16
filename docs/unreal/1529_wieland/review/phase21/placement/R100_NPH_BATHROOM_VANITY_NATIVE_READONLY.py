"""Read-only candidate bathroom vanity source surfaces in the saved NPH copied unit."""
import json,unreal,os,datetime,re
from pathlib import Path
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=ROOT/'placement/R100_NPH_BATHROOM_NATIVE_SOURCE_SURFACES.json'
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21'
if OUT.exists():raise RuntimeError('R100 file exists')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('wrong world')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('dirty world')
rows=[]
rx=re.compile('vanity|lavatory|sink|counter|bath|shower|casework|mirror|toilet|cabinet',re.I)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 label=a.get_actor_label()
 if not rx.search(label):continue
 meshes=a.get_components_by_class(unreal.StaticMeshComponent)
 if not meshes:continue
 c,e=a.get_actor_bounds(False)
 rows.append({'actor':a.get_path_name(),'label':label,'center_cm':[round(c.x,2),round(c.y,2),round(c.z,2)],'extent_cm':[round(e.x,2),round(e.y,2),round(e.z,2)],'top_z_cm':round(c.z+e.z,2),'bottom_z_cm':round(c.z-e.z,2),'mesh':meshes[0].get_editor_property('static_mesh').get_path_name() if meshes[0].get_editor_property('static_mesh') else None,'components_visible':sum(cmp.is_visible() for cmp in meshes)})
report={'schema':'phase21.r100.nph.bathroom_source_surface_readonly.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'world':w.get_path_name(),'total_matches':len(rows),'matches':rows,'mutations':0,'saves':0}
OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('P21_R100_BATHROOM_SOURCE '+json.dumps({'world':report['world'],'count':len(rows),'receipt':str(OUT)}))
