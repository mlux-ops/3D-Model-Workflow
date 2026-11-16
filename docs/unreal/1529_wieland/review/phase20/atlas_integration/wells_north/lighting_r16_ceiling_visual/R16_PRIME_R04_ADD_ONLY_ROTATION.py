"""PRIME ONLY: independently correct two approved R04 700lm midpoint additions.

Defaults to PREVIEW (read-only); APPLY_ONE / ROLLBACK_ONE for one exact group.
No other R04/R12 actors or source PointLights are touched. Only named save of
the dedicated lighting sublevel. Run in live L_Site_M4 after any renderer idle.
Native mutations are not performed by the offline author of this script.
"""
import hashlib,json,math,os,datetime
from pathlib import Path
import unreal

HERE=Path(__file__).resolve().parent
R04=HERE.parent/'lighting_r04'
OUT=HERE
WORLD='/Game/Wieland1529/L_Site_M4'
LIGHT_LEVEL='/Game/Wieland1529/Lighting/L_Trimless4in_R04'
TAG='W1529.Trimless4in.R04'
ASSET_DIR='/Game/Wieland1529/Lighting/Trimless4in_R04/Trimless_4in_101p6mm_Aperture_R04/StaticMeshes/'
ROLES=['Dark_deep_conical_baffle','Plaster_flush_transition_4in','Warm_diffuser']
EXPECTED_DIMS=[[10.16,2.945,10.16],[10.52,0.065,10.52],[7.70,0.,7.70]]
EXPECTED_Y_CENTER=[1.5275,.0325,3.1000]
SOURCES={
    R04/'trimless_4in_layout_R04.json':'a0995776cd3bd58bf888f98b09575c5a9bac7aaa1926c08f239690f6e88041a5',
    R04/'trimless_4in_apply_batch_001.json':'4f03ec80d95d9ba17380c79808dc812c3c5f7cb6cf4fa961e5ed065101ec56e3',
    HERE/'R16_VERIFIED_ROTATION_TARGETS.json':'cd1eb6f70600fa2fadcc906cff239aa5debab3d1aab92fd3cb4d043d4700ee4c',
}


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_text(encoding='utf-8'))
def v3(v):return [round(float(v.x),5),round(float(v.y),5),round(float(v.z),5)]
def lev(a):return a.get_outer().get_outermost().get_name()
def near(x,y,t,msg):
    if abs(float(x)-float(y))>t:raise RuntimeError(msg+':'+str(x)+' VS '+str(y))
def st(a):
    r=a.get_actor_rotation()
    return {'actor':a.get_path_name(),'xyz_cm':v3(a.get_actor_location()),
            'rotator':[float(r.pitch),float(r.yaw),float(r.roll)],
            'scale':v3(a.get_actor_scale3d()),'tags':[str(t) for t in a.tags]}


def imported_asset_gate(a,role):
    if not isinstance(a,unreal.StaticMeshActor):raise RuntimeError('APERTURE_CLASS_MISMATCH')
    mesh=a.static_mesh_component.get_editor_property('static_mesh')
    if mesh is None or mesh.get_path_name()!=ASSET_DIR+ROLES[role]+'.'+ROLES[role]:
        raise RuntimeError('APERTURE_MESH_ASSET_MISMATCH')
    b=mesh.get_bounds()
    for idx,val in enumerate(v3(b.box_extent)):
        near(val*2,EXPECTED_DIMS[role][idx],.05,'IMPORT_DIMENSION_DRIFT')
    near(b.origin.y,EXPECTED_Y_CENTER[role],.03,'IMPORT_RECESS_SIGN_DRIFT')


def world_bounds(a):
    mesh=a.static_mesh_component.get_editor_property('static_mesh')
    b=mesh.get_bounds();t=a.static_mesh_component.get_world_transform()
    points=[]
    for x in (-b.box_extent.x,b.box_extent.x):
        for y in (-b.box_extent.y,b.box_extent.y):
            for z in (-b.box_extent.z,b.box_extent.z):
                p=unreal.MathLibrary.transform_location(t,unreal.Vector(b.origin.x+x,b.origin.y+y,b.origin.z+z))
                points.append(v3(p))
    return {'lo':[min(q[i] for q in points) for i in range(3)],
            'hi':[max(q[i] for q in points) for i in range(3)]}


def light_state(a):
    if not isinstance(a,unreal.SpotLight):raise RuntimeError('OWNED_SPOTLIGHT_MISSING')
    c=a.light_component
    return {'path':a.get_path_name(),'label':a.get_actor_label(),
            'xyz_cm':v3(a.get_actor_location()),'tags':[str(t) for t in a.tags],
            'visible':bool(c.get_editor_property('visible')),
            'intensity':float(c.get_editor_property('intensity')),
            'units':str(c.get_editor_property('intensity_units')),
            'temperature':float(c.get_editor_property('temperature')),
            'use_temperature':bool(c.get_editor_property('use_temperature')),
            'inner_angle':float(c.get_editor_property('inner_cone_angle')),
            'outer_angle':float(c.get_editor_property('outer_cone_angle'))}


def named_save():
    editor=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not editor.set_current_level_by_name('L_Trimless4in_R04'):
        raise RuntimeError('CANNOT_SELECT_NAMED_LIGHTING_LEVEL')
    try:
        if not editor.save_current_level():raise RuntimeError('LIGHTING_LEVEL_SAVE_FAILED')
    finally:
        editor.set_current_level_by_name('L_Site_M4')


def run():
    for p,s in SOURCES.items():
        if not p.exists() or digest(p)!=s:raise RuntimeError('SOURCE_SHA_MISMATCH:'+str(p))
    layout=j(R04/'trimless_4in_layout_R04.json');batch=j(R04/'trimless_4in_apply_batch_001.json')
    if batch.get('new_light_actors')!=2 or len(batch.get('added_spacing_apertures',[]))!=6 or len(batch.get('added_spacing_lights',[]))!=2:
        raise RuntimeError('R04_ADD_001_RECEIPT_PROVENANCE_MISMATCH')
    additions=layout.get('additions',[])
    if [a['id'] for a in additions]!=['TRIMLESS_R04_ADD_001','TRIMLESS_R04_ADD_002']:
        raise RuntimeError('ADDITION_LAYOUT_SCOPE_CHANGED')
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split('.')[0]!=WORLD:raise RuntimeError('WRONG_LIVE_WORLD')
    actors={a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    groups=[]
    for index,info in enumerate(additions):
        aid=info['id']
        if info['unit'] not in ('NorthTriplex','SouthTriplex') or info['floor']!='2' or info.get('phase11_segmented_room_component')!=5:
            raise RuntimeError('ADDITION_ROOM_PROVENANCE_CHANGED')
        if (info['photometry']['lumens']!=700 or info['photometry']['color_temperature_k']!=3000 or
            info['photometry']['outer_cone_full_angle_degrees']!=70):
            raise RuntimeError('ADDITION_LIGHT_DESIGN_DRIFT')
        paths=batch['added_spacing_apertures'][index*3:(index+1)*3]
        mesh_actors=[]
        for k,path in enumerate(paths):
            a=actors.get(path)
            if (a is None or a.get_actor_label()!=aid+'_G%02d'%k or lev(a)!=LIGHT_LEVEL or
                {TAG,aid}.difference({str(v) for v in a.tags})):
                raise RuntimeError('ADDITION_ACTOR_TAG_OR_LABEL_CHANGED:'+path)
            imported_asset_gate(a,k)
            pos=v3(a.get_actor_location())
            for axis in (0,1):near(pos[axis],info['location_cm'][axis],.25,'ADDITION_XY_CHANGED')
            for scale in v3(a.get_actor_scale3d()):near(scale,1,.005,'ADDITION_SCALE_CHANGED')
            rot=a.get_actor_rotation()
            near(rot.pitch,0,.02,'PITCH_CHANGED');near(rot.yaw,0,.02,'YAW_CHANGED')
            if not(abs(rot.roll)<.02 or abs(rot.roll+90)<.02):
                raise RuntimeError('ADDITION_UNEXPECTED_ROLL')
            mesh_actors.append(a)
        if len(set(round(v3(a.get_actor_location())[2],3) for a in mesh_actors))!=1:
            raise RuntimeError('ADDITION_THREE_MESH_ORIGINS_DISAGREE')
        spot=actors.get(batch['added_spacing_lights'][index])
        if spot is None or spot.get_actor_label()!=aid+'_700lm_Spot' or lev(spot)!=LIGHT_LEVEL or {TAG,aid}.difference({str(t) for t in spot.tags}):
            raise RuntimeError('ADDITION_SPOT_IDENTITY_CHANGED')
        light=light_state(spot)
        for axis in (0,1):near(light['xyz_cm'][axis],info['location_cm'][axis],.25,'SPOT_XY_DRIFT')
        near(light['xyz_cm'][2]+3.2,v3(mesh_actors[0].get_actor_location())[2],.25,'SPOT_AND_APERTURE_CEILING_PLANE_DRIFT')
        near(light['temperature'],3000,1,'OWNED_SPOT_COLOR_DRIFT')
        near(light['intensity'],700,1,'OWNED_SPOT_LUMENS_DRIFT')
        near(light['outer_angle'],35,1,'OWNED_SPOT_CONE_DRIFT')
        if 'LUMENS' not in light['units'].upper():raise RuntimeError('OWNED_SPOT_NOT_LUMENS')
        rolls=[a.get_actor_rotation().roll for a in mesh_actors]
        if max(rolls)-min(rolls)>.02:raise RuntimeError('PARTIAL_ADDITION_ROTATION')
        groups.append({'id':aid,'mesh_actors':mesh_actors,'spotlight':light,
                       'aperture_origin_cm':v3(mesh_actors[0].get_actor_location()),
                       'before':[st(a) for a in mesh_actors],
                       'roll':float(rolls[0])})
    mode=str(globals().get('R16_ADD_MODE','PREVIEW')).upper()
    if mode not in ('PREVIEW','APPLY_ONE','ROLLBACK_ONE'):
        raise RuntimeError('ONLY_ONE_ADDITION_AT_A_TIME_AUTHORIZED')
    target=str(globals().get('R16_ADD_TARGET','TRIMLESS_R04_ADD_001'))
    byid={g['id']:g for g in groups}
    if target not in byid:raise RuntimeError('UNAUTHORIZED_ADDITION_TARGET')
    before={'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'schema':'W1529.R16.SeparateTwoR04InfillRotation.v1','mode':mode,
            'source_shas':{p.name:s for p,s in SOURCES.items()},
            'original_add_groups':[{k:v for k,v in g.items() if k!='mesh_actors'} for g in groups],
            'source_backed_120_target_count_untouched':True,'r12_holds_untouched':True,
            'target':target,'status':'PREVIEW_READ_ONLY'}
    if mode!='PREVIEW':
        g=byid[target]
        expected=0 if mode=='APPLY_ONE' else -90
        desired=-90 if mode=='APPLY_ONE' else 0
        near(g['roll'],expected,.02,'ADDITION_NOT_IN_EXPECTED_BEFORE_STATE')
        receipt=HERE/('R16_ADD_%s_BEFORE.json'%target)
        if not receipt.exists():
            with receipt.open('x',encoding='utf-8') as f:
                json.dump(before,f,indent=2,default=str)
                f.flush();os.fsync(f.fileno())
        old=[st(a)['rotator'] for a in g['mesh_actors']]
        try:
            for a in g['mesh_actors']:
                a.modify()
                a.set_actor_rotation(unreal.Rotator(pitch=0.,yaw=0.,roll=float(desired)),False)
                near(a.get_actor_rotation().roll,desired,.02,'UNREAL_ROLL_READBACK_FAILED')
            b=world_bounds(g['mesh_actors'][1]); d=world_bounds(g['mesh_actors'][2])
            if desired==-90:
                near(b['hi'][2]-b['lo'][2],.065,.05,'CORRECTED_PLASTER_STILL_VERTICAL')
                near((d['lo'][2]+d['hi'][2]-b['lo'][2]-b['hi'][2])/2,3.0675,.07,'CORRECTED_DIFFUSER_NOT_UPWARD')
            else:
                near(b['hi'][2]-b['lo'][2],10.52,.06,'ROLLBACK_NOT_VERTICAL')
            if light_state(actors[batch['added_spacing_lights'][additions.index(next(i for i in additions if i['id']==target))]])!=g['spotlight']:
                raise RuntimeError('OWNED_SPOTLIGHT_MODIFIED')
            named_save()
            before['status']='APPLIED_AND_NAMED_SAVED' if desired==-90 else 'ROLLED_BACK_AND_NAMED_SAVED'
            before['after']=[st(a) for a in g['mesh_actors']]
        except Exception:
            for a,r in zip(g['mesh_actors'],old):
                try:a.set_actor_rotation(unreal.Rotator(pitch=r[0],yaw=r[1],roll=r[2]),False)
                except Exception:pass
            raise
    report=HERE/('R16_ADD_%s_%s_REPORT.json'%(mode,target))
    if report.exists():raise RuntimeError('REFUSE_OVERWRITE_PRIOR_NATIVE_REPORT')
    report.write_text(json.dumps(before,indent=2,default=str)+'\n',encoding='utf-8')
    print(json.dumps({'status':before['status'],'mode':mode,'target':target,'receipt':str(report),
                      'saved_only_lighting_sublevel':mode!='PREVIEW'}))


R16_ADD_LAST_RESULT=run()
