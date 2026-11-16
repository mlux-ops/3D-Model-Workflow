"""Small read-only source-supported bathroom vanity countertop/rim traces for NPH.
No map edits, no save, no screen capture, no UI input. Existing sink locations only.
"""
import unreal,json,datetime,os,hashlib
from pathlib import Path
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
SRC=BASE/'placement/R100_NPH_BATHROOM_NATIVE_SOURCE_SURFACES.json'
OUT=BASE/'placement/R101_NPH_BATH_VANITY_TOP_TRACE_READONLY.json'
if OUT.exists():raise RuntimeError('R101 receipt exists')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21':raise RuntimeError('wrong world')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('dirty world')
src=json.loads(SRC.read_text(encoding='utf-8'))
sinks=[a for a in src['matches'] if 'Lavatory' in a['label'] or 'Sink-Drop_In-Under_Mount' in a['label']]
if len(sinks)!=3:raise RuntimeError('expected 3 exact lavatory sinks, found '+str(len(sinks)))
ignore=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 comps=a.get_components_by_class(unreal.PrimitiveComponent)
 if comps and not any(c.is_visible() for c in comps):ignore.append(a)
rows=[]
for sink in sinks:
 sx,sy,sz=sink['center_cm'];top=sink['top_z_cm']
 for ox,oy in [(0,0),(30,0),(-30,0),(0,30),(0,-30),(35,15),(-35,15),(35,-15),(-35,-15)]:
  start=unreal.Vector(sx+ox,sy+oy,top+25)
  end=unreal.Vector(sx+ox,sy+oy,top-35)
  hit=unreal.SystemLibrary.line_trace_single(w,start,end,unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignore,unreal.DrawDebugTrace.NONE,True)
  label=None;path=None;impact=None
  if hit:
   obj=next((x for x in hit.to_tuple() if isinstance(x,unreal.Actor)),None)
   vectors=[x for x in hit.to_tuple() if isinstance(x,unreal.Vector)]
   label=obj.get_actor_label() if obj else None;path=obj.get_path_name() if obj else None
   impact=[round(v.x,2),round(v.y,2),round(v.z,2)] if (v:=next((x for x in vectors if abs(x.z-top)<35),None)) else None
  rows.append({'sink':sink['label'],'sink_actor':sink['actor'],'sink_top_z':top,'offset_xy_cm':[ox,oy],'trace_xy_cm':[round(sx+ox,2),round(sy+oy,2)],'first_actor':label,'first_path':path,'first_impact_xyz':impact})
r={'schema':'phase21.r101.nph.bath_native_countertop_trace.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_manifest_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'world':w.get_path_name(),'sink_count':len(sinks),'sample_count':len(rows),'samples':rows,'source_map_mutations':0,'save_calls':0}
OUT.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print('P21_R101_BATH_TRACE '+json.dumps({'sink_count':len(sinks),'samples':len(rows),'top_hit_labels':list(dict.fromkeys(row['first_actor'] for row in rows))[:12],'receipt':str(OUT)}))
