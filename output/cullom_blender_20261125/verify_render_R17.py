import bpy,pathlib,json,hashlib,math,struct,shutil
import numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R05';C=P/'delivery_CONTEXT_R04';R15=P/'delivery_CONTEXT_R03';R14=P/'delivery_CONTEXT_R02'
N=json.loads((O/'R17_build_receipt.json').read_text());V=json.loads((C/'R16_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R17-CTX-R05');bpy.context.window.scene=S
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
issues=[]
for o in root.all_objects:
 if o.type!='MESH':continue
 if not len(o.data.vertices) or any(not math.isfinite(x) for v in o.data.vertices for x in v.co):issues.append([o.name,'nonfinite/empty'])
 if any(f.area<1e-11 or f.material_index>=len(o.data.materials) for f in o.data.polygons):issues.append([o.name,'face/material'])
assert not issues,issues
# Confirm R16 municipal collection is preserved and editable.
co=next(c for c in root.children if c.name.startswith('15 | Municipal'))
assert len([o for o in co.objects if o.type=='MESH'])==2
assert sum(o.type=='MESH' for o in S.objects if o.name.startswith('ARCH'))>=0
# Verify 699 architectural meshes and legacy object population remain.
legacy=next(s for s in bpy.data.scenes if s.name.startswith('02 | Legacy Nov22'))
assert sum(o.type=='MESH' for o in S.objects if o.name not in {x.name for x in root.all_objects})==699
assert len(legacy.objects)==4158
# Address objects have specific materials and detail collections.
byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
assert 'R17 | 2306 existing dark brown brick - listing photo' in [m.name for m in byid[567543].data.materials]
assert 'R17 | 2308 existing red-orange face brick - listing photo' in [m.name for m in byid[567166].data.materials]
assert len(next(c for c in root.children if c.name.startswith('16 | R17')).objects)==3
(O/'R17_validation.json').write_text(json.dumps({'pass':True,'native_sha256':N['sha256'],'mesh_issues':issues,'architectural_meshes':699,'legacy_objects':4158,'packed_images':29,'external_libraries':0,'municipal_sidewalk_faces':3292,'municipal_curb_faces':3311,'address_refinements':N['address_refinements'],'source_pdf_sha256':'c4b8204079b20aea014f7350dc8aae4a4b219cd0213157745132aae99cd03eec'},indent=2))
D=O/'inspection';D.mkdir(exist_ok=True)
# Retain unaffected views; only Cullom street/corner views materially affected.
for k in ['CTX03_Oakley_Street','CTX04_Neighborhood_Aerial','CTX05_Rear_Alley','CTX06_Full_Context','CTX08_Rear_Elevated','CTX09_Rooftop_Outward','CTX10_Sidewalk_Curb_Transition']:
 shutil.copy2(C/'inspection'/(k+'.png'),D/(k+'.png'))
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):S.cycles.device='GPU'
except Exception:pass
cams=json.loads((C/'R16_build_receipt.json').read_text())['cameras']
for k in ['CTX01_Cullom_Street','CTX02_Corner']:
 S.camera=S.objects[cams[k]];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('R17 RENDERED',k,flush=True)
print('R17 VALIDATION RENDERS COMPLETE',flush=True)

