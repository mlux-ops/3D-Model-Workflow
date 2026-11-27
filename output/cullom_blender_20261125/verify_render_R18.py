import bpy,pathlib,json,hashlib,math,shutil
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';R17=P/'delivery_CONTEXT_R05';R16=P/'delivery_CONTEXT_R04';N=json.loads((O/'R18_build_receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=O/N['file'];assert sha(f)==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
ctx={o.name for o in root.all_objects};arch=[o for o in S.objects if o.name not in ctx];legacy=next(s for s in bpy.data.scenes if s.name.startswith('02 | Legacy Nov22'))
assert sum(o.type=='MESH' for o in arch)==699 and len(legacy.objects)==4158
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
assert len(next(c for c in root.children if c.name.startswith('17 | R18')).objects)==5
issues=[]
for o in root.all_objects:
 if o.type!='MESH':continue
 if not len(o.data.vertices) or any(not math.isfinite(x) for v in o.data.vertices for x in v.co):issues.append([o.name,'empty/nonfinite'])
 if any(p.area<1e-11 or p.material_index>=len(o.data.materials) for p in o.data.polygons):issues.append([o.name,'face/material'])
assert not issues,issues
bpy.ops.wm.open_mainfile(filepath=str(f));S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
assert sum(o.type=='MESH' for o in S.objects if o.name not in {x.name for x in root.all_objects})==699
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
(O/'R18_validation.json').write_text(json.dumps({'pass':True,'native_sha256':N['sha256'],'architectural_meshes':699,'legacy_objects':4158,'context_meshes':sum(o.type=='MESH' for o in root.all_objects),'context_collections':len(root.children),'packed_images':29,'external_libraries':0,'new_features':N['new_features'],'geometry_issues':issues},indent=2))
D=O/'inspection';D.mkdir(exist_ok=True)
for k in ['CTX03_Oakley_Street','CTX04_Neighborhood_Aerial','CTX06_Full_Context','CTX08_Rear_Elevated','CTX10_Sidewalk_Curb_Transition']:
 shutil.copy2(R17/'inspection'/(k+'.png'),D/(k+'.png'))
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):S.cycles.device='GPU'
except Exception:pass
cams=json.loads((R16/'R16_build_receipt.json').read_text())['cameras']
for k,cam in [('CTX01_Cullom_Street',cams['CTX01_Cullom_Street']),('CTX02_Corner',cams['CTX02_Corner']),('CTX05_Rear_Alley',cams['CTX05_Rear_Alley']),('CTX09_Rooftop_Outward',cams['CTX09_Rooftop_Outward']),('CTX12_Cullom_Remaining_Properties','R18 CTX | 12 Cullom remaining address properties')]:
 S.camera=S.objects[cam];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('R18 RENDERED',k,flush=True)
print('R18 VALIDATION AND RENDERS PASS',flush=True)

