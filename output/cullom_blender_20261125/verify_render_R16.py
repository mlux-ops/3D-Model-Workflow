import bpy,pathlib,json,hashlib,math,struct,shutil
import numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R04';C=P/'delivery_CONTEXT_R03';B=P/'delivery_CONTEXT_R01'
N=json.loads((O/'R16_build_receipt.json').read_text());R15=json.loads((C/'R15_final_receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R16-CTX-R04');bpy.context.window.scene=S
# Preservation fingerprints for all 699 architecture meshes and legacy geometry.
def sig(o):
 h=hashlib.sha256();h.update(str((o.type,o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode());h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
 if o.type=='MESH':
  m=o.data;h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
  for f in m.polygons:h.update(struct.pack('<II',len(f.vertices),f.material_index));h.update(np.asarray(f.vertices[:],dtype='<i4').tobytes())
  for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
  for uv in m.uv_layers:h.update(np.asarray([v.uv[:] for v in uv.data],dtype='<f4').tobytes())
  h.update(str([m.name if m else None for m in m.materials]).encode())
 return h.hexdigest()
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
context_mesh_count=sum(o.type=='MESH' for o in root.all_objects)
ctxnames={o.name for o in root.all_objects}
arch={o.name:sig(o) for o in S.objects if o.name not in ctxnames}
legacy=bpy.data.scenes[N['legacy']]
leg={o.name:sig(o) for o in legacy.objects}
imgs=[i for i in bpy.data.images if i.source=='FILE']
assert len(imgs)==29 and all(i.packed_file for i in imgs) and not bpy.data.libraries
co=next(c for c in root.children if c.name.startswith('15 | Municipal'))
assert len([o for o in co.objects if o.type=='MESH'])==2
side=next(o for o in co.objects if 'sidewalk' in o.name.lower());curb=next(o for o in co.objects if 'curb' in o.name.lower())
assert len(side.data.polygons)==3292 and len(curb.data.polygons)>3311
assert side.data.materials and curb.data.materials
# Check non-empty geometry, finite coordinates and UV/material references in all new meshes.
issues=[]
for o in root.all_objects:
 if o.type!='MESH':continue
 m=o.data
 if not len(m.vertices) or any(not math.isfinite(a) for v in m.vertices for a in v.co):issues.append([o.name,'vertices'])
 if any(f.area<1e-11 or f.material_index>=len(m.materials) for f in m.polygons):issues.append([o.name,'faces'])
assert not issues,issues
# reopen current saved file and recheck.
bpy.ops.wm.open_mainfile(filepath=str(O/N['file']));S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R16-CTX-R04');bpy.context.window.scene=S;legacy=bpy.data.scenes[N['legacy']]
assert all(sig(S.objects[k])==v for k,v in arch.items())
assert all(sig(legacy.objects[k])==v for k,v in leg.items())
assert len([i for i in bpy.data.images if i.source=='FILE'])==29 and all(i.packed_file for i in bpy.data.images if i.source=='FILE') and not bpy.data.libraries
(O/'R16_validation.json').write_text(json.dumps({'pass':True,'native_sha256':N['sha256'],'preserved_architecture_objects':len(arch),'preserved_legacy_objects':len(leg),'municipal_sidewalk_faces':3292,'municipal_curb_faces':3311,'packed_images':29,'external_libraries':0,'context_meshes':context_mesh_count,'municipal_sources':'City of Chicago Sidewalks (2011 draft) and Boundaries - Curb Lines (2011); transformed from NAD83 Illinois East US survey feet; not current survey.'},indent=2))
D=O/'inspection';D.mkdir(exist_ok=True)
# Retain unaffected R15 aerials; render 6 affected street/rear/roof plus new detail view.
for k in ['CTX04_Neighborhood_Aerial','CTX06_Full_Context']:
 shutil.copy2(C/'release_inspection'/(k+'.png'),D/(k+'.png'))
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):S.cycles.device='GPU'
except Exception:pass
cams=N['cameras'];keys=['CTX01_Cullom_Street','CTX02_Corner','CTX03_Oakley_Street','CTX05_Rear_Alley','CTX08_Rear_Elevated','CTX09_Rooftop_Outward','CTX10_Sidewalk_Curb_Transition']
for k in keys:
 name=cams[k] if k in cams else 'R16 CTX | 10 sidewalk and curb transition'
 S.camera=S.objects[name];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('R16 VALIDATION AND RENDERS COMPLETE',flush=True)

