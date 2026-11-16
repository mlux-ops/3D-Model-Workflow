"""Source-anchored South R23 path implementation: remove TWO unnecessary
small backtracks at identical-height modeled stair/roof landings without
inventing any new XYZ; retain the owner's original time using existing
fourth-floor bathroom look focus. Does not claim new collision clearance.
"""
from pathlib import Path
import copy,json,hashlib,datetime,math,sys
ROOT=Path(__file__).resolve().parents[3]
assert ROOT.name=='1529_wieland'
SOURCE=ROOT/'owner_review/paths/South Penthouse R22 Furnished Third Fourth Roof.json'
TARGET=ROOT/'owner_review/paths/South Penthouse R23 Furnished Smooth Landings.json'
RECEIPT=Path(__file__).with_name('R23_SOUTH_SOURCE_ANCHORED_LANDING_SMOOTH_IMPLEMENTATION.json')
if TARGET.exists() or RECEIPT.exists():raise RuntimeError('Do not overwrite existing R23 outputs')
original=json.loads(SOURCE.read_text(encoding='utf-8'))
assert len(original['points'])==412
route=copy.deepcopy(original)
name='South Penthouse R23 Furnished Smooth Landings'
route['name']=name
route['r23_implementation']={
 'intent':'remove adjacent source-supported same-level backtrack waypoints at 4F and roof, keep route through original endpoints',
 'stair_body_clearance':'HOLD_NATIVE_CONNECTED_CAPSULE_CLEARANCE_NOT_DECLARED',
 'north_route':'UNCHANGED_R22',
 'original_source_route_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest()
}
indices=(220,377)
records=[]
for i in sorted(indices,reverse=True):
 a,b,c=[original['points'][j] for j in (i-1,i,i+1)]
 d=math.dist((a['x_cm'],a['y_cm'],a['z_cm']),(c['x_cm'],c['y_cm'],c['z_cm']))
 h=abs(a['z_cm']-c['z_cm'])
 if d>15 or h>1.2:
  raise RuntimeError(f'R23 spur {i} cannot be source-spliced safely based on endpoint proximity d={d} dz={h}')
 removed=route['points'].pop(i)
 records.append({'old_index':i,'removed_xyz':[removed['x_cm'],removed['y_cm'],removed['z_cm']],
                 'retained_from_source_index':i-1,'retained_to_source_index':i+1,
                 'new_direct_gap_cm':round(d,4),'retained_endpoint_z_difference_cm':round(h,4),
                 'new_interpolated_xyz':0,'body_clearance_certification':'HOLD'})
# Convert source only indices > removed indices, metadata source-index ranges
# R22 explicit exposure override ranges precede 220, so unchanged by deletion.
for r in route.get('exposure_ev_by_point_range',[]):
 for k in ('from_index','through_index'):
  r[k]-=sum(r[k]>=i for i in indices)
sys.path.insert(0,str(ROOT/'tools'))
import wieland_paths as wp
old_frames,old_summary=wp.plan(wp.load(str(SOURCE)))
if len(old_frames)!=5215:raise RuntimeError('R22 South original planned frames changed')
bath_index=353-1 # after removing point220; point377 later has no impact
bath=route['points'][bath_index]
if len(bath.get('look_sequence',[]))!=3:raise RuntimeError('R23 original fourth-floor bathroom look missing')
base=float(bath['look_sequence'][0]['duration_s'])
# Reduce walking distance while allowing a slower actual bathroom feature hold,
# preserving the original total duration and 30 fps native film exactly.
for k in range(5):
 new_frames,summary=wp.plan(route)
 diff=len(old_frames)-len(new_frames)
 if diff==0:break
 bath['look_sequence'][0]['duration_s']=round(bath['look_sequence'][0]['duration_s']+diff/30,6)
else:raise RuntimeError('R23 failed to preserve total walking film frames')
if abs(bath['look_sequence'][0]['duration_s']-base)>8 or len(route['points'])!=410:
 raise RuntimeError('R23 bathroom duration compensation unreasonable')
# Every kept original waypoint location must be identical and in the same order.
orig_pts=[p for i,p in enumerate(original['points']) if i not in indices]
assert len(orig_pts)==len(route['points'])
for j,(a,b) in enumerate(zip(orig_pts,route['points'])):
 for key in ('x_cm','y_cm','z_cm','plan'):
  if a.get(key)!=b.get(key):raise RuntimeError('R23 moved an original model point '+str(j))
 if j!=bath_index and a.get('look_sequence')!=b.get('look_sequence'):
  raise RuntimeError('R23 modified existing station look outside duration compensation '+str(j))
# Entry, exit, both floor bounds and source lighting are preserved.
for key in ('speed_m_per_s','fps','resolution','exposure_ev_by_plan','look_ahead_cm','look_tau_s'):
 if route.get(key)!=original.get(key):raise RuntimeError('R23 modified source '+key)
if not (len(new_frames)==5215 and summary['seconds']==old_summary['seconds']):
 raise RuntimeError('R23 walking duration changed')
TARGET.write_text(json.dumps(route,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
out={
 'schema':'phase20.r23.south.camera_path_source_landing_de_loop.v1',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'R23_NEW_SOUTH_PATH_WRITTEN_TWO_SHORT_BACKTRACKS_REMOVED_TIMING_PRESERVED',
 'original_R22_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
 'new_R23_sha256':hashlib.sha256(TARGET.read_bytes()).hexdigest(),
 'new_route_path':str(TARGET),'original_waypoint_count':412,'new_waypoint_count':410,
 'original_frames':len(old_frames),'new_frames':len(new_frames),'seconds':summary['seconds'],
 'unchanged_xyz_for_retained_waypoints':True,'new_interpolated_coordinates':0,
 'removed_source_backtracks':list(reversed(records)),
 'fourth_floor_bathroom_source_index_after_removal':bath_index,
 'fourth_floor_bathroom_focus_duration_old_s':base,
 'fourth_floor_bathroom_focus_duration_new_s':bath['look_sequence'][0]['duration_s'],
 'new_scene_changes':0,'route_original_modified':False,
 'physical_body_clearance':'HOLD_UNPROVEN_SOURCE_DOOR_AND_STAIR_ENVELOPE',
 'release_status':'HOLD'}
RECEIPT.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('SOUTH_R23_LANDING_DELOOP_IMPLEMENTED',json.dumps({'status':out['status'],'points':410,'frames':5215,'seconds':out['seconds'],'spurs':[x['old_index'] for x in out['removed_source_backtracks']],'look_duration':out['fourth_floor_bathroom_focus_duration_new_s'],'route':str(TARGET)}))
