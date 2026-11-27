import pathlib
P=pathlib.Path(__file__).resolve().parent
p=(P/'verify_render_R10.py').read_text()
p=p.replace("O=P/'delivery_R10'","O=P/'delivery_R11'").replace('R10_refinement_receipt.json','R11_refinement_receipt.json').replace('R10_reopen_validation.json','R11_reopen_validation.json').replace("('21_PrimaryShower','07_HallBath')","N['render_updates']").replace('ALL R09 RENDERS COMPLETE','ALL R11 UPDATED RENDERS COMPLETE')
needle="report={'file':"
addition="""# Independently verify preserved meshes and exact slab change.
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
baseline=json.loads((O/'R11_mesh_signature_baseline.json').read_text())
q=json.loads((O/'R11_geometry.json').read_text())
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
"""
assert needle in p
p=p.replace(needle,addition+needle)
(P/'verify_render_R11.py').write_text(p,encoding='utf8')

