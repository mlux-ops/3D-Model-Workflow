import pathlib,json
P=pathlib.Path(__file__).resolve().parent
p=(P/'verify_render_R11.py').read_text(encoding='utf8')
p=p[:p.index('# Do not block diagnostic rendering')]
p=p.replace("O=P/'delivery_R11'","O=P/'delivery_R12'; B=P/'delivery_R11'").replace('R11_refinement_receipt.json','R12_refinement_receipt.json').replace("(O/'R11_mesh_signature_baseline.json')","(B/'R11_mesh_signature_baseline.json')").replace("(O/'R11_geometry.json')","(B/'R11_geometry.json')").replace('R11_reopen_validation.json','R12_reopen_validation.json')
needle="report={'file':"
addition="""# R12 exact preservation and option checks.
q12=json.loads((O/'BATH2_OPTION_GEOMETRY_R12.json').read_text())
b12=json.loads((O/'R12_preservation_signatures.json').read_text())
for name,digest in b12['R11_meshes'].items():
    ob=S.objects.get(name)
    if ob is None or mesh_signature(ob)!=digest:issues.append(['changed_R11_mesh',name])
for name,digest in b12['new_meshes'].items():
    ob=S.objects.get(name)
    if ob is None or mesh_signature(ob)!=digest:issues.append(['changed_R12_option_mesh',name])
oc=bpy.data.collections[N['alternative_collection']]
if not(oc.hide_render and oc.hide_viewport):issues.append(['R12_option_visible'])
ob=S.objects[N['original_right_bowl']]; alt=S.objects[N['alternative_right_bowl']]
t=S.objects[N['original_top']]; at=S.objects[N['alternative_top']]
d=(np.array(alt.matrix_world)[:3,3]-np.array(ob.matrix_world)[:3,3])/.0254
if ob.data!=alt.data or max(abs(d-np.array([q12['right_shift_x_in'],0,0])))>.0002 or max(abs(np.array(alt.matrix_world)[:3,:3]-np.array(ob.matrix_world)[:3,:3]).flatten())>1e-7:issues.append(['rigid_basin_translation',d.tolist()])
def top_area(o):
    z=max(v.co.z for v in o.data.vertices)
    return sum(p.area for p in o.data.polygons if all(abs(o.data.vertices[i].co.z-z)<2e-5 for i in p.vertices))/.0254**2
areas=[top_area(t),top_area(at)]
if max(abs(areas[0]-q12['old_top_area_sq_in']),abs(areas[1]-q12['new_top_area_sq_in']))>.02:issues.append(['worktop_area',areas])
if np.max(np.abs(bounds(t)-bounds(at)))>.0002:issues.append(['worktop_outer_bounds'])
if list(t.data.materials)!=list(at.data.materials):issues.append(['worktop_materials'])
def ray(o,x,y):return bool(o.ray_cast(Vector((x*.0254,y*.0254,230*.0254)),Vector((0,0,-1)))[0])
for center in (q12['left']['center'],q12['right_option']['center']):
    if ray(at,*center):issues.append(['candidate_cutout_obstructed',center])
# Nominal W206 opening, actual right mirror and trim wire dimensions; not sash or rough-in clearance.
w=q12['window_x']; mirror=S.objects['R12 | right MR01 mirror envelope - unapproved'];trim=S.objects['R12 | Vettis 14in trim span and 8.5in reach PLAN witness']
m=bounds(mirror); f=bounds(trim)
if abs(m[0,0]-w[1]-.88)>.0002 or abs(m[1,0]-m[0,0]-24)>.0002 or abs(m[1,2]-m[0,2]-36)>.0002:issues.append(['mirror_span',m.tolist()])
if abs(f[0,0]-w[1]-5.88)>.0002 or abs(f[1,0]-f[0,0]-14)>.0002 or abs(f[1,1]-f[0,1]-8.5)>.0002:issues.append(['trim_span',f.tolist()])
wc=bpy.data.collections['Bath2 WC | 1.375in nominal shift - unapproved']
if not(wc.hide_render and wc.hide_viewport):issues.append(['WC_option_visibility'])
wb=np.array([bounds(o) for o in wc.objects if o.type=='MESH']); wb=np.array([wb[:,0,:].min(0),wb[:,1,:].max(0)])
vb=bounds(at); ab=bounds(alt)
gaps=np.maximum(np.maximum(wb[0,:2]-vb[1,:2],vb[0,:2]-wb[1,:2]),0)
gap=float(np.linalg.norm(gaps))
if gap<=0:issues.append(['vanity_WC_nominal_bbox_overlap',wb.tolist(),vb.tolist()])
if np.any(ab[0,:2]<vb[0,:2]-.001) or np.any(ab[1,:2]>vb[1,:2]+.001):issues.append(['basin_outside_vanity'])
geom_checks['R12']={'R11_meshes_preserved':len(b12['R11_meshes']),'hidden_option_objects':len(b12['new_meshes']),'right_bowl_translation_in':d.tolist(),'exact_shared_mesh':ob.data==alt.data,'top_area_sq_in':areas,'mirror_bounds_in':m.tolist(),'trim_bounds_in':f.tolist(),'nominal_wc_proxy_bounds_in':wb.tolist(),'vanity_bounds_in':vb.tolist(),'nominal_vanity_WC_bbox_plan_separation_in':gap,'scope':'Bounding-box separation only; actual fixture clearance, flange, door swing, sash operation, plumbing, substrate and mounting unproved.'}
"""
assert needle in p
p=p.replace(needle,addition+needle)
p+="""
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
wc.hide_render=False;wc.hide_viewport=False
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
"""
(P/'verify_render_R12.py').write_text(p,encoding='utf8')

