import bpy,pathlib,json,hashlib,math,struct
import numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01'
N=json.loads((O/'R14_build_receipt.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());G=json.loads((O/'R14_GEOMETRY.json').read_text());F=json.loads((O/'R14_CONFORMED.json').read_text());V=json.loads((O/'R14_preservation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
def sig(o):
 h=hashlib.sha256();h.update(str((o.type,o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode());h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
 if o.type=='MESH':
  m=o.data;h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
  for po in m.polygons:h.update(struct.pack('<II',len(po.vertices),po.material_index));h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
  for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
  for uv in m.uv_layers:h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
  h.update(str([m.name if m else None for m in m.materials]).encode())
 elif o.type=='LIGHT':h.update(str((o.data.type,o.data.energy,tuple(o.data.color))).encode())
 elif o.type=='CAMERA':h.update(str((o.data.type,o.data.lens,o.data.ortho_scale)).encode())
 return h.hexdigest()
issues=[]
for label,scene,records in [('architecture',S,V['architecture_and_noncontext']),('legacy',bpy.data.scenes[N['legacy']],V['legacy'])]:
 for n,h in records.items():
  if not scene.objects.get(n) or sig(scene.objects[n])!=h:issues.append([label,n])
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
new=[o for o in root.all_objects if o.type=='MESH']
byid={o['source_id']:o for o in new if o.get('source_id') is not None}
base={r['id']:r for r in Q['buildings']};fits={r['id']:r for r in G['roofs']};acc={r['id'] for r in F['accepted']}
if set(byid)!=set(base):issues.append(['building IDs'])
for o in new:
 m=o.data
 if not len(m.vertices) or any(not math.isfinite(a) for v in m.vertices for a in v.co):issues.append(['invalid vertices',o.name])
 if any(p.area<1e-11 or p.material_index>=len(m.materials) for p in m.polygons):issues.append(['face invalid',o.name])
 if len(m.polygons) and not len(m.materials):issues.append(['no materials',o.name])
for ident,o in byid.items():
 r=base[ident];vs=np.array([v.co[:] for v in o.data.vertices])/.3048;src=np.array([v for f in r['footprint'] for v in f['outer']])
 if np.max(abs(np.concatenate([vs[:,:2].min(0)-src.min(0),vs[:,:2].max(0)-src.max(0)])))>.002:issues.append(['footprint bounds',ident])
 target=fits[ident]['new_max_relative_ft'] if ident in acc else r['ground_ft']+r['height_ft']
 if abs(vs[:,2].max()-target)>.003:issues.append(['roof max',ident,float(vs[:,2].max()),target])
 if r['address'] in ('2304 W CULLOM AVE','2306 W CULLOM AVE','4310 N OAKLEY AVE 2'):
  if 'painted lap siding' not in o.data.materials[0].name:issues.append(['frame material',ident,o.data.materials[0].name])
images=[i for i in bpy.data.images if i.source=='FILE']
if len(images)!=29 or any(not i.packed_file for i in images):issues.append(['packed images',len(images)])
if bpy.data.libraries:issues.append(['external libraries'])
r={'pass':not issues,'issues':issues,'sha256':N['sha256'],'preserved_architecture_objects':len(V['architecture_and_noncontext']),'preserved_legacy_objects':len(V['legacy']),'context_meshes':len(new),'buildings':len(byid),'roof_fit_count':len(acc),'packed_images':len(images),'external_libraries':len(bpy.data.libraries),'context_collections':len(root.children),'terrain_quality':G['quality']}
(O/'R14_reopen_validation.json').write_text(json.dumps(r,indent=2));print('REOPEN',r,flush=True)
assert not issues
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
D=O/'final_context_renders';D.mkdir(exist_ok=True)
for k,n in N['cameras'].items():
 if (D/(k+'.png')).exists() and (D/(k+'.png')).stat().st_size>100000:continue
 S.camera=S.objects[n];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('ALL EIGHT R14 RENDERS COMPLETE',flush=True)

