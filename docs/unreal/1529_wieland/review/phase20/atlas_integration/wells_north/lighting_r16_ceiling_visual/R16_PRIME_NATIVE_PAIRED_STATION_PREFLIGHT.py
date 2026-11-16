"""PRIME ONLY: read-only Unreal source-station preflight for 093 vs 094.

Run in the existing L_Site_M4 editor after the successful R16 batch_004.
Creates ONE R16_NATIVE_PAIRED_SOURCE_STATION_PREFLIGHT.json in this folder.
No camera, exposure, viewport, actor or level changes; no Unreal save calls.
The actual two fixed-exposure screenshots are taken by prime separately,
using the exact emitted camera stations and identical exposure settings.
"""
import hashlib
import json
import math
from pathlib import Path

import unreal

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/'R16_VERIFIED_ROTATION_TARGETS.json'
PILOT=HERE/'R16_NATIVE_ROTATION_BATCH_004.json'
PLAN=HERE/'R16_PAIRED_SOURCE_STATIONS_FIXED_EXPOSURE.json'
R12=HERE.parent/'lighting_r12_fourth_floor'/'fourth_floor_source_aperture_schedule_R12.json'
OUT=HERE/'R16_NATIVE_PAIRED_SOURCE_STATION_PREFLIGHT.json'
EXPECTED_HASHES={
    MANIFEST:'cd1eb6f70600fa2fadcc906cff239aa5debab3d1aab92fd3cb4d043d4700ee4c',
    PILOT:'b365f4c14a9f6b648b6f1abb2a17b73d1a6c2a70efb853ff0d0482344d39aa97',
    R12:'32fbac1efc452499558abbb7d4209860ecbe8f04f8a61bb98a9fd4210a579ba2',
}
WORLD='/Game/Wieland1529/L_Site_M4'
LIGHT_LEVEL='/Game/Wieland1529/Lighting/L_Trimless4in_R04'
ASSET_PREFIX='/Game/Wieland1529/Lighting/Trimless4in_R04/Trimless_4in_101p6mm_Aperture_R04/StaticMeshes/'
MESH_ROLE=['Dark_deep_conical_baffle','Plaster_flush_transition_4in','Warm_diffuser']
TARGETS=['TRIMLESS_R04_SouthPenthouse_4_093','TRIMLESS_R04_SouthPenthouse_4_094']
R12_TAG='W1529.Trimless4in.R12.FourthFloor'


def j(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xyz(a):
    return [round(float(a.x),5),round(float(a.y),5),round(float(a.z),5)]


def v(a):
    return unreal.Vector(float(a[0]),float(a[1]),float(a[2]))


def level(actor):
    return actor.get_outer().get_outermost().get_name()


def check(got,expected,tol,why):
    if abs(float(got)-float(expected))>tol:
        raise RuntimeError('%s:%s differs from %s'%(why,got,expected))


def bounds_world(actor):
    comp=actor.static_mesh_component
    mesh=comp.get_editor_property('static_mesh')
    b=mesh.get_bounds()
    t=comp.get_world_transform()
    corners=[]
    for x in (-b.box_extent.x,b.box_extent.x):
        for y in (-b.box_extent.y,b.box_extent.y):
            for z in (-b.box_extent.z,b.box_extent.z):
                w=unreal.MathLibrary.transform_location(t,unreal.Vector(
                    b.origin.x+x,b.origin.y+y,b.origin.z+z))
                corners.append(xyz(w))
    mn=[min(p[i] for p in corners) for i in range(3)]
    mx=[max(p[i] for p in corners) for i in range(3)]
    return {'minimum_xyz_cm':mn,'maximum_xyz_cm':mx,
            'dimensions_xyz_cm':[round(mx[i]-mn[i],5) for i in range(3)],
            'center_xyz_cm':[round((mx[i]+mn[i])/2,5) for i in range(3)],
            'source_asset':mesh.get_path_name()}


def trace(world,eye,target,ignored):
    hit=unreal.SystemLibrary.line_trace_single(
        world,v(eye),v(target),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True,ignored,unreal.DrawDebugTrace.NONE,False)
    if hit is None:
        return {'blocked':False,'initial_overlap':False,'actor_path':None}
    vals=hit.to_tuple()
    if len(vals)!=18:
        raise RuntimeError('HIT_RESULT_UNEXPECTED_TUPLE_LENGTH')
    actor=vals[9]
    return {'blocked':bool(vals[0]),'initial_overlap':bool(vals[1]),
            'actor_path':actor.get_path_name() if isinstance(actor,unreal.Actor) else None,
            'impact_point_cm':xyz(vals[5]),'impact_normal':xyz(vals[7])}


def snapshot_light(actor):
    if actor is None or not isinstance(actor,unreal.PointLight):
        raise RuntimeError('SOURCE_POINTLIGHT_MISSING')
    c=actor.light_component
    ies=c.get_editor_property('ies_texture')
    return {'path':actor.get_path_name(), 'xyz_cm':xyz(c.get_world_location()),
            'visible':bool(c.get_editor_property('visible')),
            'intensity':float(c.get_editor_property('intensity')),
            'temperature_k':float(c.get_editor_property('temperature')),
            'ies_path':ies.get_path_name() if ies else None}


def run():
    hashes={}
    for path,expected in EXPECTED_HASHES.items():
        if not path.exists() or sha(path)!=expected:
            raise RuntimeError('SOURCE_SHA_GATE_FAILED:'+str(path))
        hashes[path.name]=expected
    if not PLAN.exists():
        raise RuntimeError('PAIR_STATION_PLAN_MISSING')
    plan=j(PLAN)
    if plan.get('schema')!='W1529.R16.CorrectedVsOriginalNativeCeilingComparisonPlan.v1':
        raise RuntimeError('STATION_PLAN_SCHEMA_CHANGED')
    if [s['group_id'] for s in plan['stations']]!=TARGETS:
        raise RuntimeError('STATION_TARGET_IDENTITY_CHANGED')
    if (plan['capture']['fixed_ev100']!=10 or plan['capture']['fov_degrees']!=45 or
        plan['capture']['auto_exposure'] is not False or
        plan['same_native_room_component']!=2):
        raise RuntimeError('STATION_CAPTURE_SETTINGS_CHANGED')
    pilot=j(PILOT)
    if (pilot['status']!='APPLIED_VERIFIED_NAMED_SAVE' or
        pilot['mode']!='APPLY_ONE' or pilot['selected']!=[TARGETS[1]] or
        pilot['counts_after']!={'UNROTATED_SOURCE':119,'CORRECTED_NEGATIVE_90_ROLL':1}):
        raise RuntimeError('PILOT_RECEIPT_NOT_THE_ACCEPTED_ONE_SOURCE_REVISION')
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split('.')[0]!=WORLD:
        raise RuntimeError('OPEN_WORLD_MISMATCH')
    actor_map={a.get_path_name():a for a in
               unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    manifest=j(MANIFEST)
    byid={g['id']:g for g in manifest['groups']}
    source={g['id']:g for g in j(R12)['placements']}
    out={'schema':'W1529.R16.TwoMatchedCeilingStationNativeReadOnlyReceipt.v1',
         'world':WORLD,'source_hashes':hashes,'station_plan_sha256':sha(PLAN),
         'pilot_saved':True, 'no_native_mutations':True,
         'capture_settings':plan['capture'],'stations':[],
         'image_capture_complete':False,'visual_acceptance':'HOLD_PENDING_REAL_NATIVE_STILLS'}
    for spec in plan['stations']:
        ident=spec['group_id']
        group=byid[ident]
        original=source[ident]
        if (group['revision']!='R12' or group['unit']!='SouthPenthouse' or
            group['floor']!='4' or original['room_component']!=2):
            raise RuntimeError('SOURCE_ROOM_OR_LEVEL_MISMATCH:'+ident)
        if original['source_fixture_actor']!=group['original_source_actor']:
            raise RuntimeError('RECEIPT_FIXTURE_SOURCE_LINK_MISMATCH:'+ident)
        if len(group['actor_paths'])!=3 or group['actor_paths']!=spec['roles']:
            raise RuntimeError('EXPECTED_THREE_APERTURE_ACTORS_CHANGED:'+ident)
        actors=[]
        meshes=[]
        expected_roll=spec['expected_roll_degrees']
        expected_xyz=[group['original_fixture_xy_cm'][0],
                      group['original_fixture_xy_cm'][1],
                      float(group['aperture_underface_z_cm'])-.8]
        for i,path in enumerate(group['actor_paths']):
            a=actor_map.get(path)
            if a is None or not isinstance(a,unreal.StaticMeshActor):
                raise RuntimeError('INSTALLED_APERTURE_ACTOR_MISSING:'+ident)
            if (a.get_actor_label()!=spec['mesh_labels_prefix']+'_G%02d'%i or
                level(a)!=LIGHT_LEVEL or
                {R12_TAG,ident}.difference({str(t) for t in a.tags})):
                raise RuntimeError('APERTURE_ACTOR_IDENTITY_CHANGED:'+path)
            loc=xyz(a.get_actor_location())
            scale=xyz(a.get_actor_scale3d())
            rr=a.get_actor_rotation()
            for axis in range(3):
                check(loc[axis],expected_xyz[axis],.3,'SOURCE_LOC_DRIFT')
                check(scale[axis],1,.005,'SOURCE_SCALE_DRIFT')
            check(rr.pitch,0,.02,'SOURCE_PITCH_DRIFT')
            check(rr.yaw,0,.02,'SOURCE_YAW_DRIFT')
            check(rr.roll,expected_roll,.02,'MIXED_ROTATION_STATE')
            measured=bounds_world(a)
            needed=ASSET_PREFIX+MESH_ROLE[i]+'.'+MESH_ROLE[i]
            if measured['source_asset']!=needed:
                raise RuntimeError('ASSET_IDENTITY_CHANGED:'+ident)
            actors.append(a)
            meshes.append({'actor_path':path,'label':a.get_actor_label(),
                           'roll_deg':round(float(rr.roll),4),**measured})
        ring=meshes[1]
        diffuser=meshes[2]
        for i in range(3):
            check(ring['dimensions_xyz_cm'][i],spec['expected_ring_world_dimensions_cm'][i],.05,'RING_WORLD_GEOMETRY')
        check(ring['minimum_xyz_cm'][2],spec['expected_ring_low_z_cm'],.05,'RING_WORLD_BOTTOM')
        if expected_roll==-90:
            check(diffuser['center_xyz_cm'][2]-ring['center_xyz_cm'][2],3.0675,.05,'CORRECTED_RECESS_DIRECTION')
        else:
            check(diffuser['center_xyz_cm'][1]-ring['center_xyz_cm'][1],3.0675,.05,'ORIGINAL_RECESS_DIRECTION')
        fixture=actor_map.get(original['source_fixture_actor'])
        if fixture is None or not isinstance(fixture,unreal.StaticMeshActor) or fixture.static_mesh_component.is_visible():
            raise RuntimeError('ORIGINAL_SOURCE_FIXTURE_VISIBILITY_MISMATCH:'+ident)
        main=snapshot_light(actor_map.get(original['main_source']['actor_path']))
        dummy=snapshot_light(actor_map.get(original['dummy_source']['actor_path']))
        if not main['visible'] or dummy['visible']:
            raise RuntimeError('ORIGINAL_MAIN_DUMMY_VISIBILITY_CHANGED:'+ident)
        check(main['temperature_k'],3000,1,'ORIGINAL_MAIN_SOURCE_3000K')
        check(main['intensity'],1665.4,1,'ORIGINAL_MAIN_SOURCE_CANDLES')
        if not main['ies_path'] or 'IES_GENERIC_downlight_60deg' not in main['ies_path']:
            raise RuntimeError('ORIGINAL_MAIN_SOURCE_IES_CHANGED:'+ident)
        aim=spec['look_target_world_xyz_cm']
        eye=spec['camera_world_xyz_cm']
        offset=[eye[i]-expected_xyz[i] for i in range(3)]
        for i,desired in enumerate([35.,0.,float(group['aperture_underface_z_cm'])-35.-expected_xyz[2]]):
            check(offset[i],desired,.05,'PAIRED_CAMERA_RELATIVE_POSITION')
        look=unreal.MathLibrary.find_look_at_rotation(v(eye),v(aim))
        check(look.pitch,spec['expected_camera_pitch_yaw_roll_deg'][0],.1,'NATIVE_CAMERA_PITCH')
        check(abs(look.yaw),180,.1,'NATIVE_CAMERA_YAW')
        ray=trace(w,eye,aim,[a for a in actors+[fixture] if a is not None])
        if ray['blocked'] or ray['initial_overlap']:
            raise RuntimeError('MATCHED_NATIVE_STATION_OCCLUDED:'+ident+':'+str(ray))
        out['stations'].append({
            'station_id':spec['station_id'],'group_id':ident,
            'corrected':expected_roll==-90.,'room_component':2,
            'ceiling_underside_z_cm':group['aperture_underface_z_cm'],
            'source_fixture_actor':original['source_fixture_actor'],
            'light_main':main,'light_dummy':dummy,'apertures':meshes,
            'camera_world_xyz_cm':eye,'look_target_world_xyz_cm':aim,
            'camera_pitch_yaw_roll_deg':[float(look.pitch),float(look.yaw),float(look.roll)],
            'line_of_sight':ray,'recommended_native_image_filename':spec['required_native_image'],
            'camera_capture_required':True})
    out['status']='READY_FOR_TWO_NATIVE_FIXED_EXPOSURE_STILLS'
    OUT.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':out['status'],'path':str(OUT),
                      'stations':[(s['station_id'],s['camera_world_xyz_cm']) for s in out['stations']],
                      'exposure':out['capture_settings']['fixed_ev100'],
                      'fov':out['capture_settings']['fov_degrees'],
                      'native_screenshots_still_required':True},indent=2))
    return out


# One invocation through the native console's exec(compile(...)) performs the
# read-only preflight without depending on the calling console's __name__.
R16_PAIRED_STATION_LAST_RESULT=run()
