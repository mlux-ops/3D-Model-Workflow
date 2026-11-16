r"""Prime only: UE5.9 R17P2, two stills and exact sink LOD0 triangle rays.

NO Unreal calls are made by the worker preparing this script. Run ONLY from
prime's idle existing L_Site_M4 editor, using the async run() entrypoint below.

    import runpy
    scope = runpy.run_path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase20\atlas_integration\bath_camera_geometry_r17\R17P2_PRIME_NATIVE_BATH_SINK_TRIANGLE_AND_TWO_STILLS.py')
    result = await scope['run']()

World and model assets are never edited, actors are never spawned, and R14/R15
paths are never changed. Only editor VIEWPORT location/rotation/FOV are set,
then restored in finally. No exposure/color/postprocess/cvar settings are changed.
The 1920x1080 PNGs and a receipt are the ONLY intended new files.

Source exposure must be verified against the existing R16 source native
screenshots by prime; viewport exposure is not necessarily equivalent to a
piloted camera's manual EV100. Unverified exposure ALWAYS remains HOLD.
"""
from __future__ import annotations

import asyncio
import datetime
import hashlib
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import unreal

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
RECEIPT = HERE / 'R17P2_NATIVE_TWO_STILLS_SINK_TRIANGLES_RECEIPT.json'
WORLD = '/Game/Wieland1529/L_Site_M4'
R16 = HERE.parent / 'bath_camera_geometry_r16' / 'R16_BATH_NATIVE_STATION_FLOOR_LOS_CAPSULE_RECEIPT.json'
R16_SHA256 = '0ecf6aec3cbdc5a43e405b0693c9c174d3db51ae81ea8cb2d18b56c90b18eb4b'
FRAME_SIZE = (1920, 1080)
FOV = 84.0
SOURCE_TARGET_EPS_CM = 2.0
MAX_TRIANGLES = 40000
MAX_WAIT_ITERATIONS = 120  # 120 x 0.25 s; never spin or sleep without editor ticks
TRACE = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1

CASES = (
    {
        'name': 'NORTH_R14_POINT168',
        'point': 168,
        'source': DOCS / 'owner_review/paths/North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json',
        'sha': '8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d',
        'eye': [-1271.0, -2438.0, 688.0],
        'source_actor': '/Game/Wieland1529/Interiors/Levels/L_W1529_NorthTriplex.L_W1529_NorthTriplex:PersistentLevel.StaticMeshActor_110',
        'aabb_top_aim': [-1353.51, -2450.76, 612.19],
        'previous_native_floor_clear': True,
        'previous_native_static_capsule_clear': True,
        'known_access_hold': 'Original owner 166 -> 167 body sweep hits an existing closed door',
    },
    {
        'name': 'SOUTH_R14_POINT18',
        'point': 18,
        'source': DOCS / 'owner_review/paths/South Penthouse R14 Third Fourth Roof Focus Corrected.json',
        'sha': '19058e66512a1bd11992ac7d85ff3075e34aa420bf65f3392d33f5961e50e85c',
        'eye': [-263.0, -2335.0, 1013.0],
        'source_actor': '/Game/Wieland1529/Interiors/Levels/L_W1529_SouthPenthouse.L_W1529_SouthPenthouse:PersistentLevel.StaticMeshActor_1758',
        'aabb_top_aim': [-155.27, -2450.45, 920.44],
        'previous_native_floor_clear': True,
        'previous_native_static_capsule_clear': True,
        'known_access_hold': 'South room containment unverified',
    },
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def v(x):
    return unreal.Vector(float(x[0]), float(x[1]), float(x[2]))


def tup(x):
    return [float(x.x), float(x.y), float(x.z)]


def dot3(a,b):
    return sum(a[i]*b[i] for i in range(3))


def cross3(a,b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2],
            a[0]*b[1]-a[1]*b[0]]


def sub3(a,b):
    return [a[i]-b[i] for i in range(3)]


def unit3(a):
    length=math.sqrt(dot3(a,a))
    if length<1e-6:
        raise RuntimeError('HOLD_DEGENERATE_SINK_AIM_VECTOR')
    return [z/length for z in a]


def position_after_transform(transform, point):
    if hasattr(unreal.MathLibrary, 'transform_location'):
        return unreal.MathLibrary.transform_location(transform, point)
    if hasattr(transform, 'transform_location'):
        return transform.transform_location(point)
    raise RuntimeError('HOLD_TRANSFORM_LOCATION_API_UNAVAILABLE')


def intersection(origin, direction, a, b, c):
    """Moller-Trumbore positive ray/triangle distance, in native centimeters."""
    edge1 = sub3(b,a)
    edge2 = sub3(c,a)
    p = cross3(direction,edge2)
    det = dot3(edge1,p)
    if abs(det) < 1e-9:
        return None
    inv = 1.0/det
    displacement = sub3(origin,a)
    u = dot3(displacement,p)*inv
    if u < -1e-8 or u > 1.0+1e-8:
        return None
    q = cross3(displacement,edge1)
    vv = dot3(direction,q)*inv
    if vv < -1e-8 or (u+vv) > 1.0+1e-8:
        return None
    t = dot3(edge2,q)*inv
    if t < 0:
        return None
    return t, u, vv


def native_first_hit(world, eye, aim):
    # Extends 90 cm through the source AABB target for a useful first-hit test.
    delta = v(aim)-v(eye)
    direction=v(unit3(tup(delta)))
    end = v(aim)+direction*90.0
    raw = unreal.SystemLibrary.line_trace_multi(world, v(eye), end, TRACE,
        True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for hit in raw or []:
        t=hit.to_tuple()
        actor=t[9]
        component=t[10]
        impact=t[5]
        out.append({
            'actor_path':actor.get_path_name() if actor else None,
            'actor_label':actor.get_actor_label() if actor else None,
            'component':component.get_name() if component else None,
            'impact_cm':[round(n,3) for n in tup(impact)],
            'distance_cm':round((impact-v(eye)).length(),3),
            'initial_overlap':bool(t[1]),
            'face_index':int(t[15]) if len(t)>15 and t[15] is not None else None,
        })
    out.sort(key=lambda item:item['distance_cm'])
    return out[:10]


def source_mesh_first_triangle(actor, eye, aim):
    """Exact source LOD0 triangle ray in world coords; independent of collision."""
    if not isinstance(actor, unreal.StaticMeshActor):
        raise RuntimeError('HOLD_EXPECTED_SOURCE_IS_NOT_STATIC_MESH_ACTOR')
    component=actor.static_mesh_component
    mesh=component.get_editor_property('static_mesh')
    if mesh is None:
        raise RuntimeError('HOLD_SOURCE_STATIC_MESH_MISSING')
    description=mesh.get_static_mesh_description(0)
    if description is None:
        raise RuntimeError('HOLD_SOURCE_LOD0_MESH_DESCRIPTION_MISSING')
    n=int(description.get_triangle_count())
    if n>MAX_TRIANGLES:
        raise RuntimeError('HOLD_SOURCE_TRIANGLE_CAP_EXCEEDED:'+str(n))
    transform=component.get_world_transform()
    start=v(eye)
    delta=v(aim)-start
    direction=unit3(tup(delta))
    max_length=math.dist(eye,aim)+90.0
    best=None
    tested=0
    for index in range(n):
        tid=unreal.TriangleID(index)
        if not description.is_triangle_valid(tid):
            continue
        vi=description.get_triangle_vertex_instances(tid)
        if len(vi)!=3:
            raise RuntimeError('HOLD_NONTRIANGLE_SOURCE_GEOMETRY')
        vertices=[]
        for x in vi:
            vid=description.get_vertex_instance_vertex(x)
            vertices.append(position_after_transform(
                transform, description.get_vertex_position(vid)))
        tested+=1
        hit=intersection(tup(start),direction,*[tup(q) for q in vertices])
        if hit is None or hit[0]>max_length:
            continue
        if best is None or hit[0]<best['distance_cm']:
            distance,u,w=hit
            where=[eye[i]+direction[i]*distance for i in range(3)]
            cross_normal=cross3(sub3(tup(vertices[1]),tup(vertices[0])),
                                sub3(tup(vertices[2]),tup(vertices[0])))
            if dot3(cross_normal,cross_normal)<1e-12:
                continue
            normal=unit3(cross_normal)
            best={'triangle_id_LOD0':index,
                  'source_mesh_path':mesh.get_path_name(),
                  'component_path':component.get_path_name(),
                  'impact_cm':[round(q,4) for q in where],
                  'normal_world':[round(q,4) for q in normal],
                  'distance_cm':round(distance,4),
                  'barycentric_uv':[round(u,5),round(w,5)],
                  'triangle_vertices_world_cm':[
                      [round(q,4) for q in tup(vertex)] for vertex in vertices]}
    return {'triangles_in_lod0':n,'triangles_tested':tested,
            'first_source_mesh_triangle_on_aim':best,
            'status':'SOURCE_TRIANGLE_HIT' if best else 'HOLD_NO_SOURCE_TRIANGLE_ON_AIM'}


def verify_sources():
    if RECEIPT.exists() or any(HERE.glob('R17P2_*_FOV84_1920x1080.png')):
        raise RuntimeError('HOLD_R17P2_OUTPUT_ALREADY_EXISTS_NO_OVERWRITE')
    for c in CASES:
        if sha(c['source'])!=c['sha']:
            raise RuntimeError('HOLD_SOURCE_R14_HASH_DRIFT_'+c['name'])
        src=json.loads(c['source'].read_text(encoding='utf-8'))
        p=src['points'][c['point']]
        eye=[float(p[k]) for k in ('x_cm','y_cm','z_cm')]
        if eye!=c['eye']:
            raise RuntimeError('HOLD_ORIGINAL_OWNER_XYZ_CHANGED_'+c['name'])
    if not R16.exists():
        raise RuntimeError('HOLD_NATIVE_R16_EVIDENCE_MISSING')
    if sha(R16)!=R16_SHA256:
        raise RuntimeError('HOLD_NATIVE_R16_EVIDENCE_SHA_CHANGED')
    r16=json.loads(R16.read_text(encoding='utf-8'))
    for c,case_key in zip(CASES,('north_second_rear_bath','south_third_guest_bath')):
        rows=r16['cases'][case_key]['source_owner_point_station_candidates']
        row=next((p for p in rows if p['source_index']==c['point']),None)
        if row is None or row['source_R14_exact_xyz_cm']!=c['eye'] or not row['native_floor']['native_support_clear'] or not row['native_station_capsule_clear']:
            raise RuntimeError('HOLD_R16_STATION_GEOMETRY_NO_LONGER_SUPPORTED_'+c['name'])
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if world is None or world.get_path_name().split('.')[0]!=WORLD:
        raise RuntimeError('HOLD_WRONG_LIVE_WORLD')
    return world


async def run():
    """Use await scope['run']() in the prime-owned idle Unreal Python executor."""
    world=verify_sources()
    camera_editor=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    # UE 5.9 requires an explicit viewport_config_key for the LevelEditorSubsystem
    # FOV API. Rather than guess the key or alter another viewport, require the
    # already-established active editor viewport to be FOV84 and leave it alone.
    live_view=await call_tool('SceneCaptureToolset.SceneCaptureToolset.GetActiveEditorView')
    prev_fov=float(live_view['camera']['fOV'])
    if abs(prev_fov-FOV)>0.05:
        raise RuntimeError('HOLD_ACTIVE_VIEWPORT_FOV_NOT_84_NO_VIEWPORT_MODIFICATION')
    previous_camera=camera_editor.get_level_viewport_camera_info()
    if not isinstance(previous_camera,(tuple,list)) or len(previous_camera)<2:
        raise RuntimeError('HOLD_VIEWPORT_CAMERA_SNAPSHOT_UNAVAILABLE')
    prev_loc,prev_rot=previous_camera[:2]
    actor_map={a.get_path_name():a for a in unreal.get_editor_subsystem(
        unreal.EditorActorSubsystem).get_all_level_actors()}
    for c in CASES:
        if c['source_actor'] not in actor_map:
            raise RuntimeError('HOLD_SOURCE_SINK_ACTOR_MISSING_'+c['name'])
    report={
        'schema':'phase20.r17p2.source_sink_native_triangle_and_viewport_stills.v1',
        'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'world':world.get_path_name(),
        'source_sha256':{c['name']:c['sha'] for c in CASES},
        'source_exposure':'UNMODIFIED_EDITOR_EXPOSURE; EXTERNAL_MATCH_TO_R16_SOURCE_EV_REQUIRED',
        'viewport_fov_initial':prev_fov,
        'render_settings':{'resolution':FRAME_SIZE,'fov_deg':FOV},
        'model_or_level_actor_changed':False,
        'source_routes_changed':False,
        'native_stills':[],
        'status':'HOLD_PENDING_VISUAL_SOURCE_EXPOSURE_AND_ROOM_APPROVAL',
        'room_containment_or_connected_capsule_probes_executed':False,
    }
    error=None
    restored=False
    try:
        for c in CASES:
            eye,aim=c['eye'],c['aabb_top_aim']
            direction=v(aim)-v(eye)
            rotation=direction.rotator()
            exact=source_mesh_first_triangle(actor_map[c['source_actor']],eye,aim)
            world_hits=native_first_hit(world,eye,aim)
            first=world_hits[0] if world_hits else None
            triangle=exact['first_source_mesh_triangle_on_aim']
            occluded=bool(first and first['actor_path']!=c['source_actor']
                          and (triangle is None or first['distance_cm']<triangle['distance_cm']-SOURCE_TARGET_EPS_CM))
            row={
                'name':c['name'],'owner_R14_point':c['point'],'eye_cm':eye,
                'sink_source_actor':c['source_actor'],'aabb_top_aim_cm':aim,
                'native_aim_pitch_yaw':[round(float(rotation.pitch),3),round(float(rotation.yaw),3)],
                'source_L0_mesh_intersection':exact,
                'world_collision_first_hit':first,
                'world_collision_hits':world_hits,
                'source_mesh_triangle_occluded_by_other_world_hit':occluded,
                'known_access_hold':c['known_access_hold'],
                'visible_sink_face_certified':False,
                'source_exposure_match_certified':False,
                'viewpoint_release':'HOLD',
            }
            report['native_stills'].append(row)
            if triangle is None:
                row['diagnostic_hold']='HOLD_NO_SINK_TRIANGLE_HIT'
            if occluded:
                row['diagnostic_hold']='HOLD_OCCLUDED_BY_FIRST_WORLD_HIT'
            camera_editor.set_level_viewport_camera_info(v(eye),rotation)
            await asyncio.sleep(0.5)
            current_view=await call_tool('SceneCaptureToolset.SceneCaptureToolset.GetActiveEditorView')
            current_fov=float(current_view['camera']['fOV'])
            current_loc,current_rot=camera_editor.get_level_viewport_camera_info()[:2]
            if (abs(current_fov-FOV)>0.05 or (current_loc-v(eye)).length()>0.5 or
                abs(float(current_rot.pitch)-float(rotation.pitch))>0.2 or
                abs(((float(current_rot.yaw)-float(rotation.yaw)+180.0)%360)-180.0)>0.2):
                row['capture_status']='HOLD_VIEWPORT_CAMERA_OR_FOV_READBACK_MISMATCH'
                continue
            png=HERE/('R17P2_'+c['name']+'_FOV84_1920x1080.png')
            if png.exists():
                raise RuntimeError('HOLD_CAPTURE_OUTPUT_ALREADY_EXISTS_'+c['name'])
            unreal.AutomationLibrary.take_high_res_screenshot(FRAME_SIZE[0],FRAME_SIZE[1],str(png))
            for attempt in range(MAX_WAIT_ITERATIONS):
                if png.is_file() and png.stat().st_size>100000:
                    break
                await asyncio.sleep(0.25)
            row['capture_file']=str(png)
            row['capture_exists']=png.is_file()
            row['capture_bytes']=png.stat().st_size if png.is_file() else 0
            row['capture_status']='CAPTURED_DIAGNOSTIC_HOLD_VISUAL_EXPOSURE_REVIEW' if row['capture_bytes']>100000 else 'HOLD_SCREENSHOT_NOT_WRITTEN'
    except Exception as exc:
        error=repr(exc)
        report['error']=error
        report['status']='HOLD_SCRIPT_EXCEPTION'
    finally:
        try:
            camera_editor.set_level_viewport_camera_info(prev_loc,prev_rot)
            await asyncio.sleep(0.1)
            chk_loc,chk_rot=camera_editor.get_level_viewport_camera_info()[:2]
            restored_view=await call_tool('SceneCaptureToolset.SceneCaptureToolset.GetActiveEditorView')
            chk_fov=float(restored_view['camera']['fOV'])
            restored=((chk_loc-prev_loc).length()<0.5 and abs(chk_fov-prev_fov)<0.05)
            report['viewport_restored_readback']=restored
        except Exception as restore_error:
            report['viewport_restore_error']=repr(restore_error)
        if not restored:
            report['status']='HOLD_VIEWPORT_RESTORE_NOT_VERIFIED'
        if RECEIPT.exists():
            raise RuntimeError('HOLD_RECEIPT_EXISTED_BEFORE_WRITE')
        RECEIPT.write_text(json.dumps(report,indent=2,default=str)+'\n',encoding='utf-8')
    if error:
        raise RuntimeError('R17P2_NATIVE_PROBE_HOLD: '+error+' ; receipt='+str(RECEIPT))
    print(json.dumps({'receipt':str(RECEIPT),'status':report['status'],
                      'viewport_restored':restored,'stills':[
                          {'name':x['name'],'capture_status':x.get('capture_status'),
                           'triangle_hit':bool(x['source_L0_mesh_intersection']['first_source_mesh_triangle_on_aim'])}
                          for x in report['native_stills']]},indent=2))
    return report
