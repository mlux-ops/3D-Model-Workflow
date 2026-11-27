import bpy,pathlib,json,hashlib
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R01'
N=json.loads((O/'R13_build_receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
# Camera-only refinement. Position close to the property-side sidewalks or elevated above canopy.
changes={
'CTX01_Cullom_Street':((-31,13,7),(22,16,16),24,None),
'CTX03_Oakley_Street':((40,-10,6),(37,16,15),18,None),
'CTX05_Rear_Alley':((120,-26,61),(55,16,14),29,None),
'CTX06_Full_Context':((43,16,950),(43,16,0),35,1090)}
for k,(pos,target,lens,ortho) in changes.items():
 o=S.objects[N['cameras'][k]];o.location=Vector(pos)*.3048;o.rotation_euler=(Vector(target)*.3048-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
 if ortho:o.data.ortho_scale=ortho*.3048
dest=O/'Cullom_Phase1_R13_Context_Final.blend'
assert not dest.exists()
S.camera=S.objects[N['cameras']['CTX02_Corner']]
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
N['initial_native_sha256']=N['sha256'];N['file']=dest.name;N['sha256']=sha(dest);N['camera_refinements']=changes
(O/'R13_final_receipt.json').write_text(json.dumps(N,indent=2))
# Render only changed views. Original renders remain preserved.
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
D=O/'final_context_renders';D.mkdir(exist_ok=True)
import shutil
for k in N['cameras']:
 if k not in changes:shutil.copy2(O/'context_renders'/(k+'.png'),D/(k+'.png'))
for k in changes:
 S.camera=S.objects[N['cameras'][k]];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('FINAL CAMERA REFINEMENT COMPLETE',N['sha256'],flush=True)

