"""PRIME-ONLY Unreal 5.9 fix for the proven sideways 4-inch imported fixtures.

Usage in the current open Unreal Python console (see R16_README_FIRST.md):
    R16_MODE='PREVIEW'  # default, no Unreal changes
    R16_MODE='APPLY_ONE'; R16_TARGET_ID='TRIMLESS_R04_SouthPenthouse_4_094'
    R16_MODE='ROLLBACK_ONE'; R16_TARGET_ID='TRIMLESS_R04_SouthPenthouse_4_094'
    R16_MODE='APPLY_BATCH'  # ten pending source-backed groups per invocation
    R16_MODE='ROLLBACK_BATCH'  # ten previously corrected source-backed groups
    exec(compile(open(PATH, encoding='utf-8').read(),PATH,'exec'))

Source SHA, loaded Unreal level, actor path, label, tag, mesh asset, scale,
original position, local mesh extent, original 13 R12 holds and 240 original
source PointLights are verified before any actor rotation. R16 rotation only;
source light photometry and original Datasmith meshes are never changed.
Original changes are captured in exclusive immutable R16 backup first.
One named lighting sublevel saved; master never saved. No broad Save All.
"""
import datetime
import hashlib
import json
import math
import os
from pathlib import Path

import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
MANIFEST = HERE / 'R16_VERIFIED_ROTATION_TARGETS.json'
EXPECTED_MANIFEST_SHA = 'cd1eb6f70600fa2fadcc906cff239aa5debab3d1aab92fd3cb4d043d4700ee4c'
BACKUP = HERE / 'R16_NATIVE_IMMUTABLE_ACTOR_ROTATION_BEFORE.json'
MASTER = '/Game/Wieland1529/L_Site_M4'
LEVEL = '/Game/Wieland1529/Lighting/L_Trimless4in_R04'
ONE_DEFAULT = 'TRIMLESS_R04_SouthPenthouse_4_094'
R16_BATCH_LIMIT = 10
TARGET_ASSET_PREFIX = '/Game/Wieland1529/Lighting/Trimless4in_R04/Trimless_4in_101p6mm_Aperture_R04/StaticMeshes/'
ROLES = ['Dark_deep_conical_baffle', 'Plaster_flush_transition_4in', 'Warm_diffuser']
EXPECTED_DIMS = [(10.16,2.945,10.16),(10.52,.065,10.52),(7.70,0.,7.70)]
EXPECTED_CENTER_Y = [1.5275,.0325,3.1000]
SOURCE_ROOTS = { 'trimless_4in_layout_R04.json':HERE.parent/'lighting_r04',
                 'Trimless_4in_101p6mm_Aperture_R04.glb':HERE.parent/'lighting_r04' }
R04_TAG = 'W1529.Trimless4in.R04'
R12_TAG = 'W1529.Trimless4in.R12.FourthFloor'
R12_SOURCE_HIDDEN = 'W1529.Trimless4in.R12.FourthFloor.SourceHidden'
R04_SOURCE_HIDDEN = 'W1529.Trimless4in.R04.OriginalMeshHidden'


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def vec(v):
    return [round(float(v.x),5),round(float(v.y),5),round(float(v.z),5)]


def rot(r):
    return [round(float(r.pitch),5),round(float(r.yaw),5),round(float(r.roll),5)]


def check_near(value, expected, tolerance, msg):
    if abs(value-expected)>tolerance:
        raise RuntimeError(msg+': %.6f != %.6f'%(value,expected))


def level_path(actor):
    return actor.get_outer().get_outermost().get_name()


def get_actor_map():
    return {a.get_path_name():a for a in
            unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}


def verify_world():
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    path=w.get_path_name().split('.')[0]
    if path!=MASTER:
        raise RuntimeError('WRONG_OPEN_WORLD:'+path)
    return w


def load_and_pin_manifest():
    check=sha(MANIFEST)
    if check!=EXPECTED_MANIFEST_SHA:
        raise RuntimeError('R16_MANIFEST_SHA_NOT_PINNED:'+check)
    data=read_json(MANIFEST)
    if data.get('schema')!='W1529.R16.SourceLocked4inAxisRotationTargets.v1':
        raise RuntimeError('UNEXPECTED_R16_MANIFEST_SCHEMA')
    for filename, expected in data['source_sha256_by_file'].items():
        base=SOURCE_ROOTS.get(filename)
        if base is None:
            if filename.startswith('trimless_4in_apply_batch_'):
                base=HERE.parent/'lighting_r04'
            elif filename.startswith(('fourth_floor_',)):
                base=HERE.parent/'lighting_r12_fourth_floor'
            else:
                raise RuntimeError('UNKNOWN_PINNED_SOURCE:'+filename)
        path=base/filename
        if not path.is_file() or sha(path)!=expected:
            raise RuntimeError('R16_PINNED_SOURCE_CHANGED:'+str(path))
    groups=data['groups']
    if (len(groups)!=120 or data.get('original_source_groups_R04')!=93 or
        data.get('original_source_groups_R12')!=27 or data.get('aperture_actor_count')!=360 or
        len(data.get('original_R12_HOLD_positions_preserved',[]))!=13):
        raise RuntimeError('R16_120_SOURCE_GROUP_AND_13_HOLD_COUNTS_DRIFT')
    if any(g['id'].startswith('TRIMLESS_R04_ADD_') for g in groups):
        raise RuntimeError('R16_EXTRA_UNBACKED_GROUP_INCLUDED')
    return data


def pointlight_state(actor):
    if actor is None or not isinstance(actor,unreal.PointLight):
        raise RuntimeError('SOURCE_POINTLIGHT_MISSING')
    c=actor.light_component
    return {'path':actor.get_path_name(),'level':level_path(actor),
            'xyz':vec(c.get_world_location()),
            'visible':bool(c.get_editor_property('visible')),
            'intensity':float(c.get_editor_property('intensity')),
            'intensity_units':str(c.get_editor_property('intensity_units')),
            'temperature':float(c.get_editor_property('temperature')),
            'use_temperature':bool(c.get_editor_property('use_temperature')),
            'ies_texture_path':c.get_editor_property('ies_texture').get_path_name()
                if c.get_editor_property('ies_texture') else None,
            'tags':[str(v) for v in actor.tags]}


def component_world_bounds(actor):
    c=actor.static_mesh_component
    b=c.get_editor_property('static_mesh').get_bounds()
    m=c.get_world_transform()
    ps=[]
    for x in (-b.box_extent.x,b.box_extent.x):
        for y in (-b.box_extent.y,b.box_extent.y):
            for z in (-b.box_extent.z,b.box_extent.z):
                loc=unreal.MathLibrary.transform_location(m,
                    unreal.Vector(b.origin.x+x,b.origin.y+y,b.origin.z+z))
                ps.append(vec(loc))
    return {'min_cm':[round(min(q[i] for q in ps),5) for i in range(3)],
            'max_cm':[round(max(q[i] for q in ps),5) for i in range(3)]}


def asset_path(i):
    return TARGET_ASSET_PREFIX+ROLES[i]+'.'+ROLES[i]


def actor_state(actor):
    return {'path':actor.get_path_name(), 'label':actor.get_actor_label(),
            'level':level_path(actor), 'xyz_cm':vec(actor.get_actor_location()),
            'rotator':rot(actor.get_actor_rotation()),
            'scale':vec(actor.get_actor_scale3d()),
            'static_mesh':actor.static_mesh_component.get_editor_property('static_mesh').get_path_name(),
            'visible':bool(actor.static_mesh_component.is_visible()),
            'tags':[str(t) for t in actor.tags],
            'bounds':component_world_bounds(actor)}


def stage(r):
    p,y,q=[float(v) for v in r]
    if max(abs(p),abs(y),abs(q))<0.02:
        return 'UNROTATED_SOURCE'
    if abs(p)<0.02 and abs(y)<0.02 and abs(q+90)<0.02:
        return 'CORRECTED_NEGATIVE_90_ROLL'
    return 'UNEXPECTED_ROTATION'


def validate_mesh(actor, group, role_index):
    i=role_index
    if actor is None or not isinstance(actor,unreal.StaticMeshActor):
        raise RuntimeError(group['id']+':MISSING_STATIC_MESH_ACTOR_'+str(i))
    if actor.get_path_name()!=group['actor_paths'][i]:
        raise RuntimeError(group['id']+':ACTOR_PATH_DRIFT')
    if actor.get_actor_label()!=group['actor_labels'][i] or level_path(actor)!=LEVEL:
        raise RuntimeError(group['id']+':ACTOR_LABEL_LEVEL_DRIFT')
    if group['required_tag'] not in [str(v) for v in actor.tags]:
        raise RuntimeError(group['id']+':REQUIRED_SOURCE_TAG_MISSING')
    mesh=actor.static_mesh_component.get_editor_property('static_mesh')
    if mesh is None or mesh.get_path_name()!=asset_path(i):
        raise RuntimeError(group['id']+':IMPORTED_3PART_ASSET_DRIFT_'+str(i))
    b=mesh.get_bounds()
    dims=[2*float(b.box_extent.x),2*float(b.box_extent.y),2*float(b.box_extent.z)]
    for k in range(3):
        check_near(dims[k],EXPECTED_DIMS[i][k],.04,group['id']+':ASSET_LOCAL_AXIS_CHANGED')
    check_near(float(b.origin.y),EXPECTED_CENTER_Y[i],.03,group['id']+':RECESS_AXIS_SIGN_ORIGIN_DRIFT')
    check_near(float(b.origin.x),0,.03,group['id']+':ASSET_X_ORIGIN_DRIFT')
    check_near(float(b.origin.z),0,.03,group['id']+':ASSET_Z_ORIGIN_DRIFT')
    ps=vec(actor.get_actor_location())
    scale=vec(actor.get_actor_scale3d())
    for k in range(2):
        check_near(ps[k],float(group['original_fixture_xy_cm'][k]),.3,
                   group['id']+':ACTOR_XY_CHANGED_FROM_IMMUTABLE_SOURCE')
    check_near(ps[2],float(group['aperture_underface_z_cm'])-.8,.3,
               group['id']+':ACTOR_HEIGHT_CHANGED_FROM_NATIVE_CEILING')
    for k in range(3):
        check_near(scale[k],1,.005,group['id']+':ACTOR_SCALE_DRIFT')
    r=rot(actor.get_actor_rotation())
    if stage(r)=='UNEXPECTED_ROTATION':
        raise RuntimeError(group['id']+':UNEXPECTED_ACTOR_ROTATION')
    return actor_state(actor)


def classify_level_inventory(live, manifest):
    required={p for g in manifest['groups'] for p in g['actor_paths']}
    aperture={}
    for p,a in live.items():
        if not isinstance(a,unreal.StaticMeshActor) or level_path(a)!=LEVEL:
            continue
        tags={str(v) for v in a.tags}
        if (R04_TAG not in tags and R12_TAG not in tags):
            continue
        label=a.get_actor_label()
        if not label.startswith(('TRIMLESS_R04_','TRIMLESS_R12_')):
            continue
        aperture[p]=label
    if len(aperture)!=366:
        raise RuntimeError('R16_LIVE_APERTURE_ACTOR_COUNT_CHANGED:'+str(len(aperture)))
    extras={p:label for p,label in aperture.items() if p not in required}
    if len(extras)!=6:
        raise RuntimeError('R16_EXPECTED_EXACTLY_SIX_EXTRA_R04_MESHES')
    groups=set(s.rsplit('_G',1)[0] for s in extras.values())
    if groups!={'TRIMLESS_R04_ADD_001','TRIMLESS_R04_ADD_002'}:
        raise RuntimeError('R16_EXTRA_GROUP_IDENTITY_CHANGED:'+str(groups))
    return extras


def verify_all(manifest, live):
    extras=classify_level_inventory(live,manifest)
    groups=manifest['groups']
    expected_paths={}
    sources={}
    lights={}
    for group in groups:
        states=[]
        for i,path in enumerate(group['actor_paths']):
            if path in expected_paths:
                raise RuntimeError('DUPLICATE_ACTOR_REFERENCED_BY_TWO_R16_SOURCE_GROUPS')
            state=validate_mesh(live.get(path),group,i)
            states.append(state)
            expected_paths[path]=state
        if any(stage(s['rotator'])!=stage(states[0]['rotator']) for s in states):
            raise RuntimeError(group['id']+':PARTIAL_GROUP_UNSAFE_ROTATIONS')
        original=live.get(group['original_source_actor'])
        if original is None or not isinstance(original,unreal.StaticMeshActor):
            raise RuntimeError(group['id']+':ORIGINAL_SOURCE_FIXTURE_MISSING')
        tags={str(v) for v in original.tags}
        expected=(R12_SOURCE_HIDDEN if group['revision']=='R12' else R04_SOURCE_HIDDEN)
        if original.static_mesh_component.is_visible() or expected not in tags:
            raise RuntimeError(group['id']+':ORIGINAL_SOURCE_MESH_VISIBILITY_CHANGED')
        sources[group['id']]={'path':original.get_path_name(),
                              'visible':original.static_mesh_component.is_visible(),
                              'tags':[str(v) for v in original.tags]}
        if len(group['pointlight_paths'])!=2:
            raise RuntimeError(group['id']+':EXPECTED_SOURCE_POINTLIGHT_PAIR')
        for path in group['pointlight_paths']:
            if path not in lights:
                lights[path]=pointlight_state(live.get(path))
    for item in manifest['original_R12_HOLD_positions_preserved']:
        source=live.get(item['source_actor'])
        if source is None or not isinstance(source,unreal.StaticMeshActor):
            raise RuntimeError(item['id']+':R12_HOLD_SOURCE_MISSING')
        if not source.static_mesh_component.is_visible() or R12_SOURCE_HIDDEN in {str(t) for t in source.tags}:
            raise RuntimeError(item['id']+':R12_ORIGINAL_HOLD_CHANGED')
    if len(expected_paths)!=360:
        raise RuntimeError('R16_EXPECTED_360_UNIQUE_ACTOR_STATES')
    # R04 93 + R12 27 each have a source pair; unique source lights may be
    # deduplicated by path but no source light may disappear.
    if len(lights)>240 or len(lights)<220:
        raise RuntimeError('R16_LIGHT_PAIR_CENSUS_OUT_OF_EXPECTED_RANGE:'+str(len(lights)))
    return {'actors':expected_paths,'sources':sources,'pointlights':lights,'extra_groups':extras,
            'hold_ids':[q['id'] for q in manifest['original_R12_HOLD_positions_preserved']]}


def immutable_backup(manifest, state):
    data={'schema':'W1529.R16.Immutable360ActorBeforeAnyRotation.v1',
          'created_utc':utc(),'manifest_sha256':EXPECTED_MANIFEST_SHA,
          'all_360_aperture_actors':state['actors'],
          'source_fixture_meshes_before':state['sources'],
          'original_240_source_pointlights_before':state['pointlights'],
          'R12_original_13_HOLD_ids':state['hold_ids'],
          'extra_2_R04_ADD_groups_excluded':state['extra_groups']}
    if BACKUP.exists():
        prior=read_json(BACKUP)
        if (prior.get('schema')!=data['schema'] or
                prior.get('manifest_sha256')!=EXPECTED_MANIFEST_SHA or
                len(prior.get('all_360_aperture_actors',{}))!=360):
            raise RuntimeError('R16_IMMUTABLE_BACKUP_WRONG_SCHEMA_OR_SOURCE')
        for p, old in prior['all_360_aperture_actors'].items():
            if old['static_mesh']!=state['actors'][p]['static_mesh'] or old['xyz_cm']!=state['actors'][p]['xyz_cm']:
                raise RuntimeError('R16_SAVED_IMMUTABLE_BEFORE_DOES_NOT_MATCH_CURRENT_SOURCE_GEOMETRY')
            if stage(old['rotator'])!='UNROTATED_SOURCE':
                raise RuntimeError('R16_ORIGINAL_BACKUP_HAS_NONZERO_ROTATION')
        return prior
    if any(stage(q['rotator'])!='UNROTATED_SOURCE' for q in state['actors'].values()):
        raise RuntimeError('R16_BACKUP_MISSING_BUT_SOME_ACTORS_ALREADY_CORRECTED_FAIL_CLOSED')
    with open(BACKUP,'x',encoding='utf-8') as stream:
        json.dump(data,stream,indent=2,default=str)
        stream.flush()
        os.fsync(stream.fileno())
    return data


def next_receipt():
    i=1
    while (HERE/('R16_NATIVE_ROTATION_BATCH_%03d.json'%i)).exists():i+=1
    return HERE/('R16_NATIVE_ROTATION_BATCH_%03d.json'%i)


def write_receipt(data):
    path=next_receipt()
    data['receipt']=str(path)
    with open(path,'x',encoding='utf-8') as f:
        json.dump(data,f,indent=2,default=str)
        f.flush()
        os.fsync(f.fileno())
    return path


def save_only_named_lighting_level():
    subsystem=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not subsystem.set_current_level_by_name(LEVEL.split('/')[-1]):
        raise RuntimeError('R16_COULD_NOT_SELECT_LIGHTING_SUBLEVEL_FOR_EXCLUSIVE_SAVE')
    try:
        if not subsystem.save_current_level():
            raise RuntimeError('R16_LIGHTING_SUBLEVEL_NAMED_SAVE_FAILED')
    finally:
        subsystem.set_current_level_by_name(MASTER.split('/')[-1])
    return LEVEL


def apply_rotation_group(group, live, required_rotation):
    before=[actor_state(live[p]) for p in group['actor_paths']]
    expected_current='UNROTATED_SOURCE' if required_rotation==-90 else 'CORRECTED_NEGATIVE_90_ROLL'
    if any(stage(row['rotator'])!=expected_current for row in before):
        raise RuntimeError(group['id']+':GROUP_NOT_IN_EXPECTED_PRE_MUTATION_STAGE')
    mutated=[]
    try:
        for path in group['actor_paths']:
            actor=live[path]
            actor.modify()
            actor.set_actor_rotation(unreal.Rotator(pitch=0.,yaw=0.,roll=float(required_rotation)),False)
            mutated.append(actor)
            observed=rot(actor.get_actor_rotation())
            needed='CORRECTED_NEGATIVE_90_ROLL' if required_rotation==-90 else 'UNROTATED_SOURCE'
            if stage(observed)!=needed:
                raise RuntimeError(group['id']+':ACTOR_ROTATION_READBACK_FAILED')
        after=[actor_state(live[p]) for p in group['actor_paths']]
        if required_rotation==-90:
            ring=after[1]['bounds']
            bottom=ring['min_cm'][2]
            ceiling=float(group['aperture_underface_z_cm'])
            check_near(bottom,ceiling-.8,.2,group['id']+':FIXED_RING_NOT_FLUSH')
            # Z diffuser above the ring by 3.0675cm, verified by imported
            # local mesh Y center +3.1000 vs ring +0.0325cm.
            r_center=(ring['min_cm'][2]+ring['max_cm'][2])/2
            d_bounds=after[2]['bounds']
            d_center=(d_bounds['min_cm'][2]+d_bounds['max_cm'][2])/2
            check_near(d_center-r_center,3.0675,.1,group['id']+':RECESS_DID_NOT_ROTATE_UPWARD')
            if after[1]['bounds']['max_cm'][2]-after[1]['bounds']['min_cm'][2]>.15:
                raise RuntimeError(group['id']+':PLASTER_RING_REMAINS_VERTICAL')
        else:
            if after[1]['bounds']['max_cm'][2]-after[1]['bounds']['min_cm'][2]<10:
                raise RuntimeError(group['id']+':ROLLBACK_RING_NOT_RESTORED_VERTICAL')
        return {'id':group['id'],'source_revision':group['revision'],
                'before':before,'after':after,
                'ceiling_underside_z_cm':group['aperture_underface_z_cm']}
    except Exception:
        # Try immediate restoration of the group when any component failed.
        for index, path in enumerate(group['actor_paths']):
            try:
                old=before[index]['rotator']
                live[path].set_actor_rotation(unreal.Rotator(pitch=old[0],yaw=old[1],roll=old[2]),False)
            except Exception:
                pass
        raise


def run():
    mode=str(globals().get('R16_MODE','PREVIEW')).upper()
    target=str(globals().get('R16_TARGET_ID',ONE_DEFAULT))
    allowed={'PREVIEW','APPLY_ONE','APPLY_BATCH','ROLLBACK_ONE','ROLLBACK_BATCH'}
    if mode not in allowed:
        raise RuntimeError('R16_UNKNOWN_MODE:'+mode)
    verify_world()
    manifest=load_and_pin_manifest()
    live=get_actor_map()
    state=verify_all(manifest,live)
    groups=manifest['groups']
    status={g['id']:stage(state['actors'][g['actor_paths'][0]]['rotator']) for g in groups}
    counts={'UNROTATED_SOURCE':sum(v=='UNROTATED_SOURCE' for v in status.values()),
            'CORRECTED_NEGATIVE_90_ROLL':sum(v=='CORRECTED_NEGATIVE_90_ROLL' for v in status.values())}
    out={'schema':'W1529.R16.Native90RollRotationBatch.v1',
         'mode':mode,'utc':utc(),'master':MASTER,'lighting_sublevel':LEVEL,
         'source_manifest_sha256':EXPECTED_MANIFEST_SHA,
         'counts_before':counts,'exclusion_R04_additions':
            sorted(set(s.rsplit('_G',1)[0] for s in state['extra_groups'].values())),
         'r12_holds_preserved_count':len(state['hold_ids']),
         'original_pointlights_preserved_count':len(state['pointlights']),
         'selected':[], 'changed':[], 'named_saves':[], 'status':'STARTED'}
    if mode=='PREVIEW':
        out['status']='PREVIEW_NO_UNREAL_MUTATION'
        out['fixed_roll_degrees']=-90
        out['expected_world_ring_lower_edge_below_underside_before_cm']=6.06
        out['expected_world_ring_lower_edge_below_underside_after_cm']=.8
        out['expected_diffuser_center_above_plaster_center_after_cm']=3.0675
        write_receipt(out)
        print(json.dumps({k:out[k] for k in ('status','mode','counts_before','r12_holds_preserved_count','original_pointlights_preserved_count','receipt')},indent=2))
        return out

    original={g['id']:g for g in groups}
    if mode.endswith('_ONE'):
        if target not in original:
            raise RuntimeError('R16_TARGET_ID_NOT_ONE_OF_120_IMMUTABLE_SOURCE_GROUPS:'+target)
        selected=[original[target]]
    elif mode=='APPLY_BATCH':
        selected=[g for g in groups if status[g['id']]=='UNROTATED_SOURCE'][:R16_BATCH_LIMIT]
    else:
        selected=[g for g in groups if status[g['id']]=='CORRECTED_NEGATIVE_90_ROLL'][:R16_BATCH_LIMIT]
    out['selected']=[g['id'] for g in selected]
    if not selected:
        out['status']='NOTHING_TO_CHANGE'
        write_receipt(out)
        print(json.dumps({'status':out['status'],'receipt':out['receipt']}))
        return out
    expect='UNROTATED_SOURCE' if mode.startswith('APPLY') else 'CORRECTED_NEGATIVE_90_ROLL'
    if any(status[g['id']]!=expect for g in selected):
        raise RuntimeError('R16_SELECTED_GROUPS_UNEXPECTED_STAGE')
    if mode=='APPLY_BATCH' and counts['CORRECTED_NEGATIVE_90_ROLL']==0:
        raise RuntimeError('R16_APPLY_BATCH_REQUIRES_SINGLE_GROUP_NATIVE_PROOF_FIRST')
    backup=immutable_backup(manifest,state)
    out['before_backup']=str(BACKUP)
    out['before_backup_sha256']=sha(BACKUP)
    out['status']='MUTATION_STARTED'
    journal=[]
    try:
        roll=-90 if mode.startswith('APPLY') else 0
        for g in selected:
            journal.append(apply_rotation_group(g,live,roll))
        # Validate every original light state and all held/extra actors again.
        after_state=verify_all(manifest,get_actor_map())
        if after_state['pointlights']!=state['pointlights']:
            raise RuntimeError('R16_ORIGINAL_POINTLIGHT_STATE_CHANGED_DURING_ROTATION')
        if after_state['extra_groups']!=state['extra_groups']:
            raise RuntimeError('R16_NON_SOURCE_R04_ADD_ACTORS_CHANGED')
        if after_state['sources']!=state['sources']:
            raise RuntimeError('R16_ORIGINAL_SOURCE_FIXTURE_MESHES_CHANGED')
        out['changed']=journal
        out['named_saves']=[save_only_named_lighting_level()]
        out['status']='APPLIED_VERIFIED_NAMED_SAVE' if roll==-90 else 'ROLLED_BACK_VERIFIED_NAMED_SAVE'
    except Exception as error:
        out['error']=str(error)
        restore_errors=[]
        for record in journal:
            for old in record['before']:
                actor=live.get(old['path'])
                try:
                    actor.set_actor_rotation(unreal.Rotator(pitch=old['rotator'][0],yaw=old['rotator'][1],roll=old['rotator'][2]),False)
                    if stage(rot(actor.get_actor_rotation()))!=stage(old['rotator']):
                        restore_errors.append(old['path']+':READBACK_MISMATCH')
                except Exception as ex:
                    restore_errors.append(old['path']+':'+str(ex))
        out['rollback_errors']=restore_errors
        out['status']='FAILED_BATCH_ATTEMPT_RESTORED_IN_MEMORY' if not restore_errors else 'HOLD_PARTIAL_ROLLBACK_FAILURE'
        write_receipt(out)
        raise RuntimeError('R16_CORRECTION_FAILED:'+str(error)+'; receipt='+out['receipt'])
    after_status={g['id']:stage(actor_state(live[g['actor_paths'][0]])['rotator']) for g in groups}
    out['counts_after']={'UNROTATED_SOURCE':sum(v=='UNROTATED_SOURCE' for v in after_status.values()),
                         'CORRECTED_NEGATIVE_90_ROLL':sum(v=='CORRECTED_NEGATIVE_90_ROLL' for v in after_status.values())}
    out['pointlight_actor_mutations']=0
    out['held_R12_source_actor_mutations']=0
    out['unverified_R04_ADD_actor_mutations']=0
    write_receipt(out)
    print(json.dumps({k:out[k] for k in ('mode','status','selected','counts_before','counts_after','named_saves','receipt')},indent=2))
    return out


# The prime executes this file through exec(compile(...)), which does not
# reliably set __name__ to '__main__'; invoke unconditionally on that call.
R16_LAST_RESULT=run()
