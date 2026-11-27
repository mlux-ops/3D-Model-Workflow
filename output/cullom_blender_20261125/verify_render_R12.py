import bpy,json,pathlib,hashlib,collections,math,numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R12'; B=P/'delivery_R11'
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text(encoding='utf8'))
R=json.loads((P/'delivery_R04'/'R04_build_receipt.json').read_text(encoding='utf8'))
N=json.loads((O/'R12_refinement_receipt.json').read_text()); R.update(file=N['file'],sha256=N['sha256'],cameras=N['cameras']); S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']]
assert hashlib.sha256((O/R['file']).read_bytes()).hexdigest()==R['sha256']
assert hashlib.sha256((P/'delivery_R03'/'Cullom_Design_Development_R03.blend').read_bytes()).hexdigest()==R['R03_sha256']
issues=[];notes=[];stats=collections.Counter()
def bounds(ob):
 v=np.empty(len(ob.data.vertices)*3,dtype=np.float64);ob.data.vertices.foreach_get('co',v)
 t=np.array(ob.matrix_world,dtype=float);q=v.reshape(-1,3)@t[:3,:3].T+t[:3,3]
 return np.array([q.min(0),q.max(0)])/0.0254
bpy.context.window.scene=S;bpy.context.view_layer.update()
for ob in S.objects:
 if ob.type!='MESH':continue
 me=ob.data;stats['new_mesh_objects']+=1
 if not len(me.vertices):issues.append(['empty_mesh',ob.name]);continue
 if any(not math.isfinite(x) for v in me.vertices for x in v.co):issues.append(['nonfinite',ob.name])
 if len(me.polygons):
  stats['new_faces']+=len(me.polygons)
  bad=[p.index for p in me.polygons if p.area<1e-13 or len(set(p.vertices))<3]
  if bad:issues.append(['degenerate_polygon',ob.name,len(bad)])
  if any(p.material_index>=len(me.materials) or me.materials[p.material_index] is None for p in me.polygons):issues.append(['invalid_material',ob.name])
  if not (me.uv_layers or ob.get('product_code') or ob.name.startswith(('R06 |','R08 | Dining '))):issues.append(['missing_uv',ob.name])
 else:stats['wire_reference_meshes']+=1
 if ob.get('product_code'):
  sku=ob['product_code']
  if sku.startswith('K-'):
   dims=np.ptp(bounds(ob),axis=0)
   target=np.array(R['exact_manufacturer_dimensions_in'][sku])
   if np.max(np.abs(dims-target))>.0002:issues.append(['fixture_scale',ob.name,dims.tolist(),target.tolist()])
   stats['exact_manufacturer_instances']+=1
# CAD-derived wall extents / envelope measurements and floor datum checks.
geom_checks={}
for k,D in G['levels'].items():
 name=k+' | finished slab and underside';ob=S.objects.get(name)
 if not ob:issues.append(['missing_level_slab',name]);continue
 b=bounds(ob);expected=D['elev'][0];geom_checks[k]={'slab_bounds_in':b.tolist(),'expected_finish_elevation_in':expected,'wall_area_sqft':D['wall_area_sqft']}
 if abs(b[1,2]-expected)>.0002:issues.append(['floor_datum',k,b[1,2],expected])
 w=S.objects.get(k+' | wall assemblies - CAD profile')
 if not w:issues.append(['missing_wall',k])
 else:geom_checks[k]['wall_bounds_in']=bounds(w).tolist()
roof=S.objects['A104 | doghouse walls - 198.107SF envelope'];rb=bounds(roof)
expected=np.array(G['roof']['doghouse_bounds_in'])
if np.max(np.abs(rb[:,:2].reshape(-1)-expected))>.001:issues.append(['roof_outline',rb.tolist(),expected.tolist()])
geom_checks['roof']={'doghouse_bounds_in':rb.tolist(),'footprint_area_sqft':G['roof']['doghouse_area_sqft'],'body_dimensions_in':[G['roof_body_depth_in'],G['roof_body_width_in']]}
for rec in R['stairs']:
 flight=rec['flight'];obs=[o for o in S.objects if o.name.startswith(flight+' | tread ')]
 zs=sorted(bounds(o)[1,2] for o in obs)
 if len(zs)!=rec['treads'] or max(abs((b-a)-rec['riser_in']) for a,b in zip(zs,zs[1:]))>.001:issues.append(['stair_count_or_rise',flight,zs])
 geom_checks[flight]={'treads':len(zs),'risers':rec['risers'],'tread_top_elevations_in':zs,'riser_in':rec['riser_in'],'actual_clear_width_in':rec['D_clear_width_in']}
# Verify existing R03 source mesh instances against R01 conversion manifest.
bpy.context.window.scene=L;V=bpy.context.view_layer
original=[(lc,lc.exclude) for lc in V.layer_collection.children]
for lc,_ in original:lc.exclude=False
V.update()
base=json.loads((P/'delivery_R01'/'conversion_receipt.json').read_text(encoding='utf8'))
mx=0.;mb=0.
for r in base['mesh_instances']:
 ob=L.objects.get(r['object'])
 if not ob:issues.append(['legacy_missing',r['object']]);continue
 t=np.array(ob.matrix_world,dtype=float);e=float(np.max(np.abs(t-np.array(r['matrix']))));mx=max(mx,e)
 b=bounds(ob)*.0254;e2=float(np.max(np.abs(b-np.array(r['bounds_m']))));mb=max(mb,e2)
 if e>2e-5 or e2>2e-5 or len(ob.data.polygons)!=r['triangles']:issues.append(['legacy_source_changed',ob.name,e,e2])
 stats['legacy_mesh_instances']+=1;stats['legacy_triangles']+=len(ob.data.polygons)
for lc,ex in original:lc.exclude=ex
V.update()
packed=[]
for im in bpy.data.images:
 if im.source!='FILE':continue
 if not im.packed_file or not im.size[0] or not im.size[1]:issues.append(['missing_image',im.name]);continue
 sha=hashlib.sha256(bytes(im.packed_file.data)).hexdigest()
 if im.name.startswith('SU '):
  prefix=im.name.split(' | ')[0].split()[-1];f=P/'recovered_assets'/'textures'/('MAT_%04d.png'%int(prefix))
  if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=sha:issues.append(['source_texture_hash',im.name])
 packed.append({'name':im.name,'size':list(im.size),'sha256':sha})
if len(packed)!=28 or len(bpy.data.libraries):issues.append(['dependencies',len(packed),len(bpy.data.libraries)])
if stats['legacy_mesh_instances']!=2038:issues.append(['legacy_count',stats['legacy_mesh_instances']])
if S.unit_settings.system!='IMPERIAL' or S.unit_settings.scale_length!=1:issues.append(['units'])
# Independently verify preserved meshes and exact slab change.
import struct
def mesh_signature(ob):
    m=ob.data; h=hashlib.sha256()
    h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
    for po in m.polygons:
        h.update(struct.pack('<II',len(po.vertices),po.material_index))
        h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
    for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
    for uv in m.uv_layers:
        h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
    h.update(json.dumps([x.name if x else None for x in m.materials]).encode())
    h.update(np.asarray(ob.matrix_world,dtype='<f8').tobytes())
    h.update(str((ob.hide_render,ob.hide_viewport,ob.hide_get(),sorted(c.name for c in ob.users_collection))).encode())
    return h.hexdigest()
bpy.context.window.scene=S;bpy.context.view_layer.update()
baseline=json.loads((B/'R11_mesh_signature_baseline.json').read_text())
q=json.loads((B/'R11_geometry.json').read_text())
for name,digest in baseline['unchanged_R10_mesh_signatures'].items():
    ob=S.objects.get(name)
    if ob is None or mesh_signature(ob)!=digest:issues.append(['changed_preserved_mesh',name])
slab=S.objects['P1_1F | finished slab and underside']
if mesh_signature(slab)!=baseline['R11_slab_signature']:issues.append(['slab_signature'])
area=sum(po.area for po in slab.data.polygons if all(abs(slab.data.vertices[i].co.z-64*.0254)<2e-5 for i in po.vertices))/.0254**2
if abs(area-q['rear']['new_slab_area_sq_in'])>.2:issues.append(['slab_top_area',area])
# Raycast across source void, avoiding exact boundary; existing landing and remaining wall-side slab must be present.
def hits(x,y):
    return slab.ray_cast(Vector((x*.0254,y*.0254,70*.0254)),Vector((0,0,-1)))[0]
for x in (631,650,700,719,725,732.6):
    for y in (300,320,339):
        if hits(x,y):issues.append(['slab_obstructs_void',x,y])
for x,y in [(620,320),(733,320),(739,320)]:
    if not hits(x,y):issues.append(['slab_support_missing',x,y])
c=bpy.data.collections['R11 | Coordination witnesses - NOT installation']
if not(c.hide_render and c.hide_viewport):issues.append(['witness_visibility'])
if sorted(o.name for o in c.objects)!=baseline['witness_names']:issues.append(['witness_identity'])
geom_checks['R11']={'preserved_meshes':len(baseline['unchanged_R10_mesh_signatures']),'slab_top_area_sq_in':area,'expected_area_sq_in':q['rear']['new_slab_area_sq_in'],'removed_area_sqft':q['rear']['removed_area_sqft'],'void_raycast_samples':18,'retained_support_samples':3,'hidden_witnesses':baseline['witness_names']}
# R12 exact preservation and option checks.
q12=json.loads((O/'BATH2_OPTION_GEOMETRY_R12.json').read_text())
b12=json.loads((O/'R12_preservation_signatures.json').read_text())
for name,digest in b12['R11_meshes'].items():
    ob=S.objects.get(name)
    if ob is None or mesh_signature(ob)!=digest:issues.append(['changed_R11_mesh',name])
oc=bpy.data.collections[N['alternative_collection']]
if not(oc.hide_render and oc.hide_viewport):issues.append(['R12_option_visible'])
ob=S.objects[N['original_right_bowl']]; alt=S.objects[N['alternative_right_bowl']]
t=S.objects[N['original_top']]; at=S.objects[N['alternative_top']]
# Hidden collection transforms are not evaluated after reopen. Temporarily enable
# the relevant ancestors in memory, never save this diagnostic state.
hold=next(c for c in S.collection.children if c.name.startswith('09 |'))
wc=bpy.data.collections['Bath2 WC | 1.375in nominal shift - unapproved']
wroot=next(c for c in S.collection.children if wc in list(c.children_recursive))
if not(wroot.hide_render and wroot.hide_viewport and all(o.hide_render for o in wc.objects)):issues.append(['WC_option_visibility'])
saved=[(c,c.hide_viewport) for c in (hold,oc,wroot,wc)]
for c,_ in saved:c.hide_viewport=False
bpy.context.view_layer.update()
for name,digest in b12['new_meshes'].items():
    o=S.objects.get(name)
    # Hidden copied basin's build-time world matrix was not evaluated before
    # signature capture. Validate its shared exact mesh and actual rigid transform below.
    if name==N['alternative_right_bowl']:continue
    if o is None or mesh_signature(o)!=digest:issues.append(['changed_R12_option_mesh',name])
d=(np.array(alt.matrix_world)[:3,3]-np.array(ob.matrix_world)[:3,3])/.0254
if ob.data!=alt.data or max(abs(d-np.array([q12['right_shift_x_in'],0,0])))>.0002 or max(abs(np.array(alt.matrix_world)[:3,:3]-np.array(ob.matrix_world)[:3,:3]).flatten())>1e-7:issues.append(['rigid_basin_translation',d.tolist()])
def top_area(o):
    z=max(v.co.z for v in o.data.vertices)
    return sum(p.area for p in o.data.polygons if all(abs(o.data.vertices[i].co.z-z)<2e-5 for i in p.vertices))/.0254**2
areas=[top_area(t),top_area(at)]
if max(abs(areas[0]-q12['old_top_area_sq_in']),abs(areas[1]-q12['new_top_area_sq_in']))>.02:issues.append(['worktop_area',areas])
if np.max(np.abs(bounds(t)-bounds(at)))>.0002:issues.append(['worktop_outer_bounds'])
if list(t.data.materials)!=list(at.data.materials):issues.append(['worktop_materials'])
from mathutils.bvhtree import BVHTree
def ray(o,x,y):
    tree=BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
    return tree.ray_cast(Vector((x*.0254,y*.0254,230*.0254)),Vector((0,0,-1)))[0] is not None
for center in (q12['left']['center'],q12['right_option']['center']):
    if ray(at,*center):issues.append(['candidate_cutout_obstructed',center])
# Nominal W206 opening, actual right mirror and trim wire dimensions; not sash or rough-in clearance.
w=q12['window_x']; mirror=S.objects['R12 | right MR01 mirror envelope - unapproved'];trim=S.objects['R12 | Vettis 14in trim span and 8.5in reach PLAN witness']
m=bounds(mirror); f=bounds(trim)
if abs(m[0,0]-w[1]-.88)>.0002 or abs(m[1,0]-m[0,0]-24)>.0002 or abs(m[1,2]-m[0,2]-36)>.0002:issues.append(['mirror_span',m.tolist()])
if abs(f[0,0]-w[1]-5.88)>.0002 or abs(f[1,0]-f[0,0]-14)>.0002 or abs(f[1,1]-f[0,1]-8.5)>.0002:issues.append(['trim_span',f.tolist()])
wb=np.array([bounds(o) for o in wc.objects if o.type=='MESH']); wb=np.array([wb[:,0,:].min(0),wb[:,1,:].max(0)])
vb=bounds(at); ab=bounds(alt)
gaps=np.maximum(np.maximum(wb[0,:2]-vb[1,:2],vb[0,:2]-wb[1,:2]),0)
gap=float(np.linalg.norm(gaps))
if gap<=0:issues.append(['vanity_WC_nominal_bbox_overlap',wb.tolist(),vb.tolist()])
if np.any(ab[0,:2]<vb[0,:2]-.001) or np.any(ab[1,:2]>vb[1,:2]+.001):issues.append(['basin_outside_vanity'])
for c,hidden in reversed(saved):c.hide_viewport=hidden
bpy.context.view_layer.update()
geom_checks['R12']={'R11_meshes_preserved':len(b12['R11_meshes']),'hidden_option_objects':len(b12['new_meshes']),'right_bowl_translation_in':d.tolist(),'exact_shared_mesh':ob.data==alt.data,'top_area_sq_in':areas,'mirror_bounds_in':m.tolist(),'trim_bounds_in':f.tolist(),'nominal_wc_proxy_bounds_in':wb.tolist(),'vanity_bounds_in':vb.tolist(),'nominal_vanity_WC_bbox_plan_separation_in':gap,'scope':'Bounding-box separation only; actual fixture clearance, flange, door swing, sash operation, plumbing, substrate and mounting unproved.'}
report={'file':R['file'],'sha256':R['sha256'],'stats':dict(stats),'geometry_checks':geom_checks,'legacy_max_matrix_delta':mx,'legacy_max_bounds_delta_m':mb,'packed_images':packed,'external_libraries':len(bpy.data.libraries),'issues':issues,'pass':not issues,'scope':'Technical model/geometry validation only, not construction or code/fit certification.'}
(O/'R12_reopen_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('REOPEN CHECKS',dict(stats),'geometry',geom_checks['roof'],'ISSUES',issues[:12],flush=True)

assert not issues, issues
# Supplemental actual-model plan diagnostic. No save after visibility changes.
S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=True
S.render.resolution_x=1400;S.render.resolution_y=1100;S.render.resolution_percentage=100
try:
    pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
    for dev in pref.devices:dev.use=(dev.type=='OPTIX')
    if any(dev.use for dev in pref.devices):S.cycles.device='GPU'
except Exception:pass
for coll in S.collection.children:
    if coll.name.startswith(('01 |','02 |','04 |','05 |','06 |','08 |')):coll.hide_render=True
hold=next(c for c in S.collection.children if c.name.startswith('09 |'))
hold.hide_render=False;hold.hide_viewport=False
def isolate(c):
    keep=c==oc or c==wc or any(x==oc or x==wc for x in c.children_recursive)
    c.hide_render=not keep
    c.hide_viewport=not keep
    for child in c.children:isolate(child)
for c in hold.children:isolate(c)
for c in wroot.children:isolate(c)
wroot.hide_render=False;wroot.hide_viewport=False
wc.hide_render=False;wc.hide_viewport=False
for o in wc.objects:o.hide_render=False;o.hide_viewport=False
# Show original top and exact bowl in A, then swap just those two for B.
camdata=bpy.data.cameras.new('R12 diagnostic only');camdata.type='ORTHO';camdata.ortho_scale=156*.0254;camdata.clip_start=.001;camdata.clip_end=100
cam=bpy.data.objects.new('R12 diagnostic only',camdata);S.collection.objects.link(cam)
cam.location=Vector((511,99,450))*.0254;cam.rotation_euler=(0,0,0);S.camera=cam
# Make a neutral top-view fill to avoid insufficient lighting from clipping. No saved model light change.
ld=bpy.data.lights.new('R12 diagnostic fill','AREA');ld.energy=180;ld.shape='DISK';ld.size=110*.0254
lo=bpy.data.objects.new('R12 diagnostic fill',ld);S.collection.objects.link(lo);lo.location=Vector((510,100,365))*.0254
# Existing 2F walls can occlude objects; plan view retains their outlines and actual assembly.
D=O/'diagnostics';D.mkdir(exist_ok=True)
for key,use in [('A_R11_vanity_with_held_WC',False),('B_R12_option_with_held_WC',True)]:
    oc.hide_render=not use;oc.hide_viewport=not use;t.hide_render=use;ob.hide_render=use
    bpy.context.view_layer.update();S.render.filepath=str(D/(key+'.png'))
    try:bpy.ops.render.render(write_still=True)
    except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
    print('DIAGNOSTIC',key,flush=True)
print('R12 VALIDATED AND DIAGNOSTICS COMPLETE',flush=True)
