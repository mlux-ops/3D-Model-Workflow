"""Small bounded read-only UE5.9 bath vanity soap footprint support for one loaded Phase21 unit.
Requires caller CONFIG={unit,id}; no actor edits, no Unreal save, no UI operations.
"""
import unreal,json,os,datetime,math,re
from pathlib import Path
CFG=CONFIG
UNIT=CFG['unit'];RUN=CFG['id']
if UNIT not in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse'):raise RuntimeError('invalid unit')
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
OUT=BASE/('placement/'+RUN+'_'+UNIT+'_NATIVE_BATH_SUPPORT.json')
PKG='/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+UNIT+'_P21'
if OUT.exists():raise RuntimeError('R106 result exists')
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w or w.get_path_name().split('.')[0]!=PKG:raise RuntimeError('HOLD wrong copied unit')
if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('HOLD dirty copied level')
actorlist=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
sinks=[];ignored=[]
for a in actorlist:
 c=a.get_components_by_class(unreal.PrimitiveComponent)
 if c and not any(z.is_visible() for z in c):ignored.append(a)
 label=a.get_actor_label()
 if 'Lavatory' in label or 'Sink-Drop_In-Under_Mount' in label:
  cen,ext=a.get_actor_bounds(False)
  if ext.x<80 and ext.y<80 and ext.z<50:
   sinks.append({'actor':a.get_path_name(),'label':label,'cx':cen.x,'cy':cen.y,'top':cen.z+ext.z,'ex':ext.x,'ey':ext.y})
if not sinks:raise RuntimeError('HOLD no source sink anchors')
allactors={a.get_path_name():a for a in actorlist}
def hit_at(x,y,zstart,zend):
 hit=unreal.SystemLibrary.line_trace_single(w,unreal.Vector(x,y,zstart),unreal.Vector(x,y,zend),unreal.TraceTypeQuery.ECC_VISIBILITY,True,ignored,unreal.DrawDebugTrace.NONE,True)
 if not hit:return None
 item=hit.to_tuple()
 actor=next((v for v in item if isinstance(v,unreal.Actor)),None)
 vectors=[v for v in item if isinstance(v,unreal.Vector)]
 if not actor:return None
 # Impact and hit point are both in to_tuple; their z should agree for horizontal planes.
 zval=next((v.z for v in vectors if zend-.5<=v.z<=zstart+.5),None)
 return {'path':actor.get_path_name(),'label':actor.get_actor_label(),'z':zval}
offsets=[(0,30),(0,-30),(30,0),(-30,0),(0,35),(0,-35),(35,0),(-35,0),(0,40),(0,-40),(40,0),(-40,0),(30,15),(-30,15),(30,-15),(-30,-15),(15,30),(-15,30),(15,-30),(-15,-30)]
points=[(0,0),(-1.6,0),(1.6,0),(0,-1.6),(0,1.6),(-1.1,-1.1),(1.1,1.1),(1.1,-1.1),(-1.1,1.1)]
checks=[];good=[]
for i,s in enumerate(sinks):
 scored=[]
 for dx,dy in offsets:
  x=s['cx']+dx;y=s['cy']+dy
  # Bottle is a small 3.6-cm cylinder, must be completely clear of any sink bounding box.
  if any(abs(x-other['cx'])<=other['ex']+2.2 and abs(y-other['cy'])<=other['ey']+2.2 for other in sinks):continue
  central=hit_at(x,y,s['top']+55,s['top']-20)
  if central is None or 'Casework_Countertop' not in central['label'] or central['z'] is None:continue
  actor=allactors.get(central['path']);cc,ex=actor.get_actor_bounds(False)
  if ex.x>300 or ex.y>300 or ex.z>100 or ex.x<5 or ex.y<5:continue
  if abs(x-cc.x)+2.2>ex.x or abs(y-cc.y)+2.2>ex.y:continue
  if not (s['top']-4 <=central['z']<=s['top']+60):continue
  samples=[]
  for px,py in points:
   h=hit_at(x+px,y+py,central['z']+14,central['z']-10)
   samples.append({'offset_xy':[px,py],'source_actor':h['path'] if h else None,'hit_z':h['z'] if h else None,'supported':bool(h and h['path']==central['path'] and h['z'] is not None and abs(h['z']-central['z'])<.7)})
  if not all(t['supported'] for t in samples):continue
  scored.append({'sink_actor':s['actor'],'sink_label':s['label'],'counter_actor':central['path'],'counter_label':central['label'],'x_cm':round(x,3),'y_cm':round(y,3),'support_z_cm':round(central['z'],3),'support_samples':samples,'sink_horizontal_offset_cm':round(math.hypot(dx,dy),3),'counter_size_cm':[round(2*ex.x,2),round(2*ex.y,2)],'candidate_offsets_cm':[dx,dy]})
 scored.sort(key=lambda c:(c['sink_horizontal_offset_cm'],c['counter_actor']))
 if scored:good.append(scored[0])
 checks.append({'sink_actor':s['actor'],'sink_label':s['label'],'supported_candidate_count':len(scored),'best_candidate':scored[0] if scored else None})
report={'schema':'phase21.r106.unit_bath_native_countertop_source.support.v1','pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'world':w.get_path_name(),'unit':UNIT,'source_sink_count':len(sinks),'supported_countertop_count':len(good),'selected':good,'per_sink':checks,'read_only':True,'source_saves':0,'focus_actions':0}
OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('P21_R106_BATH_SUPPORT '+json.dumps({'unit':UNIT,'source_sinks':len(sinks),'supported':len(good),'coords':[[x['x_cm'],x['y_cm'],x['support_z_cm']] for x in good],'receipt':str(OUT)}))
