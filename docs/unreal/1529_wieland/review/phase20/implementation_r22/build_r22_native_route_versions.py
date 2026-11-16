"""Create R22 corrected cinematic camera paths, preserving source R14 route XYZ,
timestamps, pause durations, lighting and geometry. No Unreal/editor execution.

A defensible route version for source-backed bathroom focus and stair gaze. The
R17/R18 North closed-door / physical capsule failure remains explicit release HOLD.
"""
from pathlib import Path
import copy,hashlib,json,math,datetime,sys
ROOT=Path(__file__).resolve().parents[3]
# implementation_r22 -> phase20 -> review -> 1529_wieland
assert ROOT.name=='1529_wieland',(ROOT,str(__file__))
ROUTES=ROOT/'owner_review/paths'
NORTH=ROUTES/'North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json'
SOUTH=ROUTES/'South Penthouse R14 Third Fourth Roof Focus Corrected.json'
OUTPUT_N=ROUTES/'North Triplex R22 Furnished Basement First Second.json'
OUTPUT_S=ROUTES/'South Penthouse R22 Furnished Third Fourth Roof.json'
MANIFEST=Path(__file__).with_name('R22_ACTUAL_OWNER_ROUTE_IMPLEMENTATION_RECEIPT.json')
SOURCES={str(NORTH):'8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d',
         str(SOUTH):'19058e66512a1bd11992ac7d85ff3075e34aa420bf65f3392d33f5961e50e85c'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for f,h in SOURCES.items():
 if not Path(f).is_file() or sha(Path(f))!=h:raise RuntimeError('HOLD R14 source changed '+f)
for f in (OUTPUT_N,OUTPUT_S,MANIFEST):
 if f.exists():raise RuntimeError('R22 version already exists; never overwrite '+str(f))
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
n=copy.deepcopy(load(NORTH));s=copy.deepcopy(load(SOUTH))
orig_n=load(NORTH);orig_s=load(SOUTH)
n['name']='North Triplex R22 Furnished Basement First Second'
s['name']='South Penthouse R22 Furnished Third Fourth Roof'
for p in (n,s):
 p.pop('render_requested_at',None)
 p['phase21_furnished_variant']='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
 p['r22_correction_type']='SOURCE_GEOMETRY_RETAINED_STAIR_CAMERA_DIRECTION_AND_EXISTING_BATH_FOCUS'
 p['r22_production_release']='HOLD_UNTIL_PHYSICAL_STAIRS_AND_DOORS_CONFIRMED'
pchanges={'North':[],'South':[]}
def change_point(route,label,i,field,value,why):
 old=route['points'][i].get(field)
 if old==value:return
 route['points'][i][field]=value
 pchanges[label].append({'index':i,'field':field,'old':copy.deepcopy(old),'new':copy.deepcopy(value),'why':why})
def tangent(route,i,last=None):
 p=route['points']; start=p[i]
 j=next((k for k in range(i+1,min(len(p),i+5)) if math.hypot(p[k]['x_cm']-start['x_cm'],p[k]['y_cm']-start['y_cm'])>=12),min(i+1,len(p)-1))
 target=p[j]
 dx=target['x_cm']-start['x_cm'];dy=target['y_cm']-start['y_cm']
 if i==136 and route is n:
  # The owner's original 136->137 route reverses direction on first-to-second
  # landing, which cannot be physically changed absent native step support.
  target=p[138];dx=target['x_cm']-start['x_cm'];dy=target['y_cm']-start['y_cm']
 if math.hypot(dx,dy)<1 and i>0:
  dx=start['x_cm']-p[i-1]['x_cm'];dy=start['y_cm']-p[i-1]['y_cm']
 yaw=math.degrees(math.atan2(dy,dx))
 return {'mode':'yaw','yaw_deg':round((yaw+90)%360,4),'pitch_deg':-16.0}
# North physical body route is not independently certified, so no speculative
# XY/Z/door changes. The gaze follows ORIGINAL modeled waypoint transitions.
for i in list(range(31,46))+list(range(133,146)):
 val=tangent(n,i)
 if i in (36,40,41,46,136,137,141,143):
  val['pitch_deg']=-11.0
 change_point(n,'North',i,'look',val,'original-stair-tangent camera gaze; no XYZ changes')
# North original basement rec / laundry cabinet choreography untouched.
# The true Kohler sink has z595.05–612.19; R14 aimed 82.55cm above it.
sequence=copy.deepcopy(n['points'][166]['look_sequence'])
if len(sequence)!=6:raise RuntimeError('Unexpected North R14 bath look sequence')
sequence[0].update({'x_cm':-1353.51,'y_cm':-2450.76,'z_cm':612.19,
                    'r22_source':'R17P2 true Kohler lavatory native triangle from original point168'})
# Sconce and shower references remain source-backed; no invented mirror.
change_point(n,'North',166,'look_sequence',sequence,'aim at native lavatory mesh rather than blank wall above it')
seq2=copy.deepcopy(n['points'][254]['look_sequence'])
if len(seq2)!=2:raise RuntimeError('Unexpected North secondary look sequence')
seq2[0]['z_cm']=619.76
seq2[0]['r22_source']='R15 native second bathroom basin real mesh-z; mirror and shower source held'
change_point(n,'North',254,'look_sequence',seq2,'lower secondary vanity focus to modeled basin')
n['r22_source_holds']={
 'north_basement_first':'R17/R18 Wall114 and low tread capsule/support failures; no global pedestrian clearance release',
 'north_first_second':'Original reverse 136->137 stair XYZ retained pending true tread source geometry',
 'north_rear_bath':'Combined door/jamb source actor blocks 165->166->167 body route; no physically hinged open leaf confirmed',
 'mirror_and_secondary_shower':'Not source-proven. Do not invent or claim their presence.'
}
# South stairs have source-authored 20cm/21cm riser landing points. Keep them
# at identical XYZ and durations; ease orientation to true walking direction.
for i in list(range(198,221))+list(range(354,377)):
 val=tangent(s,i)
 if i in (198,199,200,204,209,214,217,219,220,354,355,369,370,376):
  val['pitch_deg']=-9.5 if i in (198,199,200,217,219,220,354,355,370,376) else -12.0
 change_point(s,'South',i,'look',val,'source-stair tread direction and eye-level pitch; unchanged body path')
# South native R17P2 real lavatory AABB top=920.44; R14 aimed to 912 cm.
# Point18 source supported, so gaze begins aligning with real vanity while
# approaching the original R14 stationary beat at point20, no new pause.
change_point(s,'South',18,'look',
 {'mode':'target','x_cm':-177.729,'y_cm':-2426.381,'z_cm':939.737,
  'r22_source':'R17P2 physical countertop first-hit on line to Kohler basin'},
 'camera recognizes true vanity countertop before guest bathroom focus')
change_point(s,'South',19,'look',
 {'mode':'target','x_cm':-155.27,'y_cm':-2450.45,'z_cm':920.44,
  'r22_source':'R17P2 real Kohler lavatory LOD0 triangle world AABB top'},
 'track source sink as camera approaches original point20')
guest=copy.deepcopy(s['points'][20]['look_sequence'])
if len(guest)!=3:raise RuntimeError('Unexpected South guest look sequence')
guest[0].update({'x_cm':-155.27,'y_cm':-2450.45,'z_cm':920.44,
  'r22_source':'R17P2 actual native sink mesh, not 912cm below AABB'})
change_point(s,'South',20,'look_sequence',guest,'hold true Kohler basin aim, original durations retained')
s['r22_source_holds']={
 'south_rear_guest_bath':'Native sink target may be partially occluded by modeled countertop; no invented mirror/shower',
 'south_third_floor_rear_lighting':'Issued E1.1 gap cannot be registered to scene; lighting additions still HOLD',
 'south_full_body':'Source foot route unchanged, physical viewer clearance remains release gate',
 'south_stair_look':'Only gaze changed along source-tread locations; never claim revised tread geometry.'
}
# Hard invariant: user-owned geometry, timing and camera metadata remain fixed;
# only local source-target look changes and renamed route+release metadata.
for older,newer,which in ((orig_n,n,'North'),(orig_s,s,'South')):
 if len(older['points'])!=len(newer['points']):raise RuntimeError('R22 changed waypoint count')
 for i,(a,b) in enumerate(zip(older['points'],newer['points'])):
  for k in ('plan','x_cm','y_cm','z_cm','pause_s','segment','source_hint'):
   if a.get(k)!=b.get(k):raise RuntimeError(f'{which} R22 illegally changed point{i} {k}')
  for stagekey in ('look_sequence',):
   if stagekey in a or stagekey in b:
    oldstage=a.get(stagekey,[]);newstage=b.get(stagekey,[])
    if round(sum(x.get('duration_s',0) for x in oldstage),3)!=round(sum(x.get('duration_s',0) for x in newstage),3):
     raise RuntimeError(f'{which} R22 changed stationary look durations at {i}')
 # Do not change original exposure overrides or route speed/fps.
 for k in ('speed_m_per_s','fps','resolution','look_ahead_cm','look_tau_s',
            'exposure_ev_by_plan','exposure_ev_by_point_range'):
  if older.get(k)!=newer.get(k):raise RuntimeError(f'{which} R22 modified {k}')
# Build the user-visible executable owner path JSONs.
for path,p in ((OUTPUT_N,n),(OUTPUT_S,s)):
 path.write_text(json.dumps(p,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
# One narrow planner integration check is essential: 23fps conversion must
# preserve source 30fps walking frames and elapsed duration (no render yet).
sys.path.insert(0,str(ROOT/'tools'))
import wieland_paths as wp
plan_info={}
for old_file,new_file,name in ((NORTH,OUTPUT_N,'North'),(SOUTH,OUTPUT_S,'South')):
 original=wp.load(str(old_file));updated=wp.load(str(new_file))
 original_frames,osum=wp.plan(original);new_frames,nsum=wp.plan(updated)
 # Native camera corrections must not change walking XYZ, total frame count or duration.
 if len(original_frames)!=len(new_frames):raise RuntimeError(f'{name} R22 changed original walk-frame count')
 if any(a['loc']!=b['loc'] or a['segment']!=b['segment'] for a,b in zip(original_frames,new_frames)):
  raise RuntimeError(f'{name} R22 camera edit changed original walking XYZ or owner segment')
 plan_info[name]={'old_source':str(old_file),'r22_source':str(new_file),
   'old_sha256':sha(old_file),'new_sha256':sha(new_file),
   'points':len(updated['points']),'frames':len(new_frames),'fps':updated['fps'],
   'duration_s':nsum['seconds'],'original_duration_s':osum['seconds'],
   'camera_rotation_frames_changed':sum(a['rot']!=b['rot'] for a,b in zip(original_frames,new_frames)),
   'path_geometry_frames_changed':0,
   'owner_point_changes':len(pchanges[name]),'changes':pchanges[name]}
manifest={'schema':'phase20.r22.actually_generated_versioned_camera_route.v1',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'R22_TWO_EXECUTABLE_OWNER_ROUTE_JSONS_WRITTEN_SOURCE_BODY_PATHS_PRESERVED',
 'original_routes_modified':False,'natively_rendered':False,'level_sequences_installed':False,
 'physical_stair_and_door_release':'HOLD',
 'scene_world_hint':'/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished',
 'variants':plan_info}
MANIFEST.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
for name,row in plan_info.items():
 print('PHASE20_R22_ROUTE_IMPLEMENTED',name,'points',row['points'],'frames',row['frames'],'duration',row['duration_s'],'changes',row['owner_point_changes'],'rotation_frames',row['camera_rotation_frames_changed'],'path_xyz_changes',row['path_geometry_frames_changed'],'source',row['r22_source'])
print('MANIFEST',str(MANIFEST))
