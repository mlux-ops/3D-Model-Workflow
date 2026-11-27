import bpy,pathlib,json,hashlib,struct,math
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_CONTEXT_R01'; B=P/'delivery_R12'
N=json.loads((O/'R13_build_receipt.json').read_text());Q=json.loads((O/'CONTEXT_GEOMETRY_R01.json').read_text());V=json.loads((O/'R13_preservation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
def sig(o):
 m=o.data;h=hashlib.sha256();h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
 for po in m.polygons:
  h.update(struct.pack('<II',len(po.vertices),po.material_index));h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
 for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
 for uv in m.uv_layers:
  h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
 h.update(json.dumps([m.name if m else None for m in o.data.materials]).encode())
 h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
 h.update(str((o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode());return h.hexdigest()
issues=[]
for n,h in V['source_mesh_signatures'].items():
 if not S.objects.get(n) or sig(S.objects[n])!=h:issues.append(['source mesh',n])
for n,v in V['source_root_collection_visibility'].items():
 c=bpy.data.collections[n]
 if [c.hide_viewport,c.hide_render]!=v:issues.append(['visibility',n])
for n,v in V['source_lights'].items():
 o=S.objects[n]
 if o.data.energy!=v['energy'] or [list(r) for r in o.matrix_basis]!=v['matrix_basis']:issues.append(['light',n])
R=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
new=[o for o in R.all_objects if o.type=='MESH']
for o in new:
 m=o.data
 if not len(m.vertices) or any(not math.isfinite(a) for v in m.vertices for a in v.co):issues.append(['mesh invalid',o.name])
 if any(p.area<1e-11 or p.material_index>=len(m.materials) for p in m.polygons):issues.append(['face invalid',o.name])
 if len(m.polygons) and not len(m.materials):issues.append(['materials',o.name])
byid={o.get('source_id'):o for o in new if o.get('source_id') is not None}
assert set(byid)=={r['id'] for r in Q['buildings']}
assert not set(Q['excluded_ids'])&set(byid)
for r in Q['buildings']:
 o=byid[r['id']]; vs=np.array([v.co[:] for v in o.data.vertices])/.3048
 target=r['ground_ft']+r['height_ft']
 if abs(vs[:,2].max()-target)>.002:issues.append(['building height',r['id'],vs[:,2].max(),target])
 src=np.array([v for f in r['footprint'] for v in f['outer']])
 if np.max(abs(np.concatenate([vs[:,:2].min(0)-src.min(0),vs[:,:2].max(0)-src.max(0)])))>.002:issues.append(['building bounds',r['id']])
images=[i for i in bpy.data.images if i.source=='FILE']
if any(not i.packed_file for i in images):issues.append(['unpacked image',[i.name for i in images if not i.packed_file]])
if bpy.data.libraries:issues.append(['external libraries'])
legacy=json.loads((O/'R13_legacy_reconciliation.json').read_text())
if not legacy['pass'] or legacy['successor_sha256']!=N['sha256'] or len([o for o in bpy.data.scenes[N['legacy']].objects if o.type=='MESH'])!=legacy['source_mesh_count']:issues.append(['legacy preservation'])
reg=Q['registration'];axes=np.array([reg['north_axis'],reg['west_axis']])
assert np.max(abs(axes@axes.T-np.eye(2)))<1e-9
extent=np.array(reg['extent_project_ft'][:4]);lengths=np.linalg.norm(np.roll(extent,-1,axis=0)-extent,axis=1);assert np.max(abs(lengths-660))<.001
# Verify exact projected footprint area and proposed building disjointness from retained GIS neighbors in prepared geometry separately.
report={'pass':not issues,'issues':issues,'native_sha256':N['sha256'],'preserved_R12_meshes':len(V['source_mesh_signatures']),'context_meshes':len(new),'buildings':len(byid),'packed_file_images':len(images),'external_libraries':len(bpy.data.libraries),'extent_edge_ft':lengths.tolist(),'collection_count':len(R.children),'historical_exclusions':Q['excluded_ids'],'grade_and_roof_scope':'Building max elevation from GIS, terrain interpolation and visual details approximate; no civil/survey approval'}
report['legacy_reconciliation']=legacy
(O/'R13_reopen_validation.json').write_text(json.dumps(report,indent=2));print('REOPEN',report,flush=True)
assert not issues
S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
D=O/'context_renders';D.mkdir(exist_ok=True)
for k,n in N['cameras'].items():
 if (D/(k+'.png')).exists():continue
 S.camera=S.objects[n];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('ALL CONTEXT RENDERS COMPLETE',flush=True)

