"""Small true vanity countertop footprint proof near original iron plains lavatory."""
import unreal,json,datetime,os
from pathlib import Path
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=ROOT/'placement/R102_NPH_COUNTERTOP168_SOAP_FOOTPRINT_PROOF.json'
if OUT.exists():raise RuntimeError('R102 proof exists')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21':raise RuntimeError('wrong world')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('copy is dirty')
allactors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
source=[a for a in allactors if a.get_actor_label()=='Casework_Countertop168_Countertop']
if len(source)!=1:raise RuntimeError('countertop source duplicate/missing')
a=source[0];cc,ee=a.get_actor_bounds(False)
if abs(cc.x+1362.08)>1 or abs(cc.y+2449.12)>1 or abs(cc.z+ee.z-939.86)>1:raise RuntimeError('countertop position changed')
coords=(-1361.77,-2423.41);z=939.86
# Keep 1.8cm radius bottle entirely inside projected countertop edge; sink lies 27cm away.
ignore=[]
for obj in allactors:
 pcs=obj.get_components_by_class(unreal.PrimitiveComponent)
 if pcs and not any(c.is_visible() for c in pcs):ignore.append(obj)
rows=[]
for dx,dy in [(0,0),(-1.7,0),(1.7,0),(0,-1.7),(0,1.7),(-1.2,-1.2),(1.2,1.2),(1.2,-1.2),(-1.2,1.2)]:
 x=coords[0]+dx;y=coords[1]+dy
 hit=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(x,y,z+24),unreal.Vector(x,y,z-12),unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignore,unreal.DrawDebugTrace.NONE,True)
 actor=next((v for v in hit.to_tuple() if isinstance(v,unreal.Actor)),None) if hit else None
 label=actor.get_actor_label() if actor else None
 vectors=[v for v in hit.to_tuple() if isinstance(v,unreal.Vector)] if hit else []
 impact=next((v for v in vectors if abs(v.z-z)<1),None)
 rows.append({'offset_cm':[dx,dy],'label':label,'impact_z_cm':impact.z if impact else None,'supported':label==a.get_actor_label() and impact is not None and abs(impact.z-z)<.65})
passall=all(r['supported'] for r in rows)
rec={'schema':'phase21.r102.nph.bathroom_countertop_footprint.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_9_OF_9_STABLE_COUNTERTOP' if passall else 'HOLD_COUNTERTOP_FOOTPRINT','counter_actor':a.get_path_name(),'counter_label':a.get_actor_label(),'soap_xy_cm':list(coords),'surface_z_cm':z,'radius_cm':1.8,'samples':rows,'copy_mutations':0,'asset_saves':0}
OUT.write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')
print('P21_R102_COUNTERTOP '+json.dumps({'status':rec['status'],'supported':sum(r['supported'] for r in rows),'receipt':str(OUT)}))
if not passall:raise RuntimeError('Unproven source countertop')
