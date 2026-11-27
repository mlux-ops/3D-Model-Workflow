import bpy,pathlib,json,hashlib,struct,math
import numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R03';C=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01'
N=json.loads((O/'R15_build_receipt.json').read_text());V=json.loads((O/'R15_preservation.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());G=json.loads((O/'R15_IMPLEMENTATION_GEOMETRY.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
code=(P/'verify_render_R14.py').read_text();exec(code[code.index('def sig(o):'):code.index('issues=[]')])
issues=[]
for lab,s,rec in [('architecture',S,V['architecture_and_noncontext']),('legacy',bpy.data.scenes[N['legacy']],V['legacy'])]:
 for n,h in rec.items():
  if not s.objects.get(n) or sig(s.objects[n])!=h:issues.append([lab,n])
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
ms=[o for o in root.all_objects if o.type=='MESH'];byid={o['source_id']:o for o in ms if o.get('source_id') is not None}
for i,h in V['accepted_roofs'].items():
 if sig(byid[int(i)])!=h:issues.append(['accepted roof',i])
ter=next(o for o in ms if o.name.startswith('CTX terrain'))
if sig(ter)!=V['terrain']:issues.append(['terrain changed'])
for o in ms:
 m=o.data
 if not len(m.vertices) or any(not math.isfinite(a) for v in m.vertices for a in v.co):issues.append(['vertex invalid',o.name])
 if any(p.area<1e-11 or p.material_index>=len(m.materials) for p in m.polygons):issues.append(['face invalid',o.name,sum(p.area<1e-11 for p in m.polygons)])
 if len(m.polygons) and not len(m.materials):issues.append(['no material',o.name])
base={r['id']:r for r in Q['buildings']}
if set(base)!=set(byid):issues.append(['source IDs'])
for i,p in [(r['id'],r) for r in G['porches']]:
 o=byid[i];v=np.array([v.co[:] for v in o.data.vertices])/.3048;src=np.array([v for f in base[i]['footprint'] for v in f['outer']])
 if np.max(abs(np.r_[v[:,:2].min(0)-src.min(0),v[:,:2].max(0)-src.max(0)]))>.003:issues.append(['porch bounds',i])
 if abs(v[:,2].max()-p['max_preserved_ft'])>.003:issues.append(['porch max',i])
for i,rec in V['tree_evidence'].items():
 o=next(o for o in ms if o.name.startswith('CTX tree canopy %02d |'%int(i)))
 if o.get('R14_height_ft')!=rec[0] or o.get('R14_ground_ft')!=rec[1]:issues.append(['tree evidence',i])
imgs=[i for i in bpy.data.images if i.source=='FILE']
if len(imgs)!=29 or any(not i.packed_file for i in imgs) or bpy.data.libraries:issues.append(['portability'])
r={'pass':not issues,'issues':issues,'native_sha256':N['sha256'],'preserved_noncontext':len(V['architecture_and_noncontext']),'legacy':len(V['legacy']),'accepted_roofs_preserved':len(V['accepted_roofs']),'terrain_preserved':sig(ter)==V['terrain'],'building_count':len(byid),'context_meshes':len(ms),'context_collections':len(root.children),'packed_images':len(imgs),'external_libraries':len(bpy.data.libraries)}
(O/'R15_reopen_validation.json').write_text(json.dumps(r,indent=2));print('REOPEN',r,flush=True)
assert not issues
print('ARCH CAMERA POSITIONS',[(o.name,tuple(round(v/.3048,2) for v in o.location),tuple(round(v,3) for v in o.rotation_euler)) for o in S.objects if o.type=='CAMERA' and o.name not in N['cameras'].values()],flush=True)
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
D=O/'inspection';D.mkdir(exist_ok=True)
for k,n in N['cameras'].items():
 if (D/(k+'.png')).exists() and (D/(k+'.png')).stat().st_size>100000:continue
 S.camera=S.objects[n];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('R15 ALL EIGHT COMPLETE',flush=True)

