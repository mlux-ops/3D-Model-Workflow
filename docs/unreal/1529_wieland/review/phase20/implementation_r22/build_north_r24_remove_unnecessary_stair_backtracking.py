"""R24 North furnished stair motion implementation, exact source-controlled
station removal of two unnecessary return legs before/during 1F->2F stairs.
No new/unproven XYZ. Keeps all original room/cabinets/laundry/bath beats,
full 6714 native frames and unchanged 223.8 seconds via rec focus duration.
Physical full-body clearance remains release HOLD from R17/R18.
"""
from pathlib import Path
import hashlib,json,math,datetime,copy,sys
BASE=Path(__file__).resolve().parents[3]
assert BASE.name=='1529_wieland'
SOURCE=BASE/'owner_review/paths/North Triplex R22 Furnished Basement First Second.json'
DEST=BASE/'owner_review/paths/North Triplex R24 Furnished Smooth Stair Landings.json'
OUT=Path(__file__).with_name('R24_NORTH_STAIR_BACKTRACK_REMOVAL_IMPLEMENTATION.json')
if any(p.exists() for p in (DEST,OUT)):raise RuntimeError('R24 outputs already exist, no overwrite')
old=json.loads(SOURCE.read_text(encoding='utf-8'))
if len(old['points'])!=279 or old['name']!='North Triplex R22 Furnished Basement First Second':
 raise RuntimeError('R24 source not exact R22')
route=copy.deepcopy(old)
route['name']='North Triplex R24 Furnished Smooth Stair Landings'
route['r24_implementation']={
 'why':'Remove source-backed 1F stair entrance false forward/backtrack and same-height upper-landing reverse spur',
 'source_r22_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
 'full_body_clearance':'HOLD_EXTERNAL_WALL114_AND_TREAD_SUPPORT_FROM_R17_R18',
 'owner_previous_route_modified':False,
 'new_path_coordinate_guess_count':0
}
removed=(131,132,137)
operations=[]
# Candidate splice endpoints are exact original R22 waypoint coordinates.
for index in removed:
 current=old['points'][index]
 operations.append({'removed_old_index':index,'source_xyz_cm':[current[k] for k in ('x_cm','y_cm','z_cm')],
  'owner_source_label':current['plan'],'reason':'remove local U-turn originally crossing same stair landing'})
a,b=old['points'][130],old['points'][133]
first_gap=math.dist([a[k] for k in ('x_cm','y_cm','z_cm')],[b[k] for k in ('x_cm','y_cm','z_cm')])
if not 19<first_gap<22 or abs(a['z_cm']-b['z_cm']-(-18))>.2:
 raise RuntimeError('HOLD first source-supported endpoint chord changed')
a,b=old['points'][136],old['points'][138]
second_gap=math.dist([a[k] for k in ('x_cm','y_cm','z_cm')],[b[k] for k in ('x_cm','y_cm','z_cm')])
if not 63<second_gap<65 or abs(a['z_cm']-b['z_cm']-(-40))>.2:
 raise RuntimeError('HOLD second source-supported rise changed')
# Remove backward detours in reverse order, retaining original approach/exit
# endpoints exactly. The source stop before two risers remains intact.
for index in sorted(removed,reverse=True):
 route['points'].pop(index)
if len(route['points'])!=276:raise RuntimeError('R24 wrong point count')
# Source exposure ranges are defined by stable waypoint indices and must shift
# with station removal, without changing their intended original source stops.
for v in route.get('exposure_ev_by_point_range',[]):
 for key in ('from_index','through_index'):
  v[key]-=sum(v[key]>=i for i in removed)
# Replace camera view of stair splices with new own path tangent. Need not
# invent any new architectural geometry or source target object.
for old_index in (129,130,133,134,135,136,138,139):
 index=old_index-sum(old_index>k for k in removed)
 a=route['points'][index]; b=route['points'][index+1]
 dx=b['x_cm']-a['x_cm'];dy=b['y_cm']-a['y_cm']
 if math.hypot(dx,dy)<1.0:raise RuntimeError('degenerate tangent')
 yaw=math.degrees(math.atan2(dy,dx))+90
 route['points'][index]['look']={'mode':'yaw','yaw_deg':round(yaw%360,5),'pitch_deg':-13.5}
# Speed remains exactly 1m/s, all original 6714 frames preserve walking
# runtime with more deliberate basement rec cabinetry/laundry viewing instead
# of extending the historically obstructed second-floor bathroom.
sys.path.insert(0,str(BASE/'tools'))
import wieland_paths as wp
orig_frames,orig_summary=wp.plan(wp.load(str(SOURCE)))
if len(orig_frames)!=6714:raise RuntimeError('R22 North planned source frames unexpectedly changed')
idx=16
reclook=route['points'][idx].get('look_sequence',[])
if len(reclook)!=2:raise RuntimeError('original rec cabinet focus structure changed')
old_duration=float(reclook[0]['duration_s'])
for attempt in range(6):
 frames,summary=wp.plan(route)
 delta=len(orig_frames)-len(frames)
 if delta==0:break
 reclook[0]['duration_s']=round(float(reclook[0]['duration_s'])+delta/30,6)
else:raise RuntimeError('could not preserve original 30fps frame count')
if len(frames)!=6714 or abs(summary['seconds']-orig_summary['seconds'])>1e-7:
 raise RuntimeError('R24 would change original walking duration')
if reclook[0]['duration_s']-old_duration>4.5:
 raise RuntimeError('stair detour removal required excessive rec duration')
# Exact source position preservation for all retained owner waypoints.
kept=[x for i,x in enumerate(old['points']) if i not in removed]
for ix,(a,b) in enumerate(zip(kept,route['points'])):
 for k in ('x_cm','y_cm','z_cm','plan'):
  if a.get(k)!=b.get(k):raise RuntimeError('R24 changed retained original station '+str(ix)+': '+k)
for key in ('resolution','fps','speed_m_per_s','quality','look_tau_s','look_ahead_cm'):
 if old.get(key)!=route.get(key):raise RuntimeError('R24 changed output '+key)
DEST.write_text(json.dumps(route,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
receipt={'schema':'phase20.r24.north.source_backtrack_actual_route_edit.v1',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'R24_COPY_ONLY_NORTH_SOURCE_STAIR_DELOOP_ROUTE_IMPLEMENTED',
 'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
 'new_sha256':hashlib.sha256(DEST.read_bytes()).hexdigest(),
 'route':str(DEST),'old_owner_points':279,'new_owner_points':276,
 'unchanged_retained_original_xyz':True,'removed_stations':operations,
 'first_stair_entrance_direct_gap_cm':round(first_gap,4),
 'second_stair_u_turn_direct_gap_cm':round(second_gap,4),
 'no_new_unsupported_explicit_coordinates':True,
 'original_frames':len(orig_frames),'corrected_frames':len(frames),
 'original_seconds':orig_summary['seconds'],'corrected_seconds':summary['seconds'],
 'baseline_recreation_focus_duration_s':old_duration,
 'updated_recreation_focus_duration_s':reclook[0]['duration_s'],
 'external_north_body_stairs_hold':'R17_R18_WALL114_AND_TREAD_LOW_BODY_SUPPORT_UNRESOLVED',
 'original_combined_bathroom_door_hold':'KEEP_CLOSED_REAL_GEOMETRY_NO_ROTATION',
 'new_unreal_levelsequence_installed':False,'native_rendered':False,
 'previous_source_path_modified':False,'release_status':'HOLD'}
OUT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R24_NORTH_STAIR_REFINEMENT '+json.dumps({'status':receipt['status'],'points':276,'frames':len(frames),'seconds':summary['seconds'],'removed':list(removed),'entry_chord_cm':round(first_gap,2),'mid_chord_cm':round(second_gap,2),'new_rec_view_seconds':reclook[0]['duration_s'],'route':str(DEST)}))
