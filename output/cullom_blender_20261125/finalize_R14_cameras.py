import bpy,pathlib,json,hashlib,shutil
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R02'
N=json.loads((O/'R14_build_receipt.json').read_text());V=json.loads((O/'R14_reopen_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/N['file'])==N['sha256']==V['sha256'] and V['pass']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
# Above the now much taller LiDAR-supported tree crowns; no vegetation relocation.
changes={
'CTX03_Oakley_Street':((42,-36,7),(39,13,14),24),
'CTX05_Rear_Alley':((144,24,83),(59,16,12),31),
'CTX07_Rooftop_Relationship':((80,-34,85),(40,19,18),32)}
for k,(pos,target,lens) in changes.items():
 o=S.objects[N['cameras'][k]];o.location=Vector(pos)*.3048;o.rotation_euler=(Vector(target)*.3048-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens
dest=O/'Cullom_Phase1_R14_Context_Release.blend';assert not dest.exists()
S.camera=S.objects[N['cameras']['CTX02_Corner']]
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
N['initial_native_sha256']=N['sha256'];N['file']=dest.name;N['sha256']=sha(dest);N['camera_refinements']=changes
(O/'R14_final_receipt.json').write_text(json.dumps(N,indent=2))
D=O/'release_context_renders';D.mkdir(exist_ok=True)
for k in N['cameras']:
 if k not in changes:shutil.copy2(O/'final_context_renders'/(k+'.png'),D/(k+'.png'))
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
for k in changes:
 S.camera=S.objects[N['cameras'][k]];S.render.filepath=str(D/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('FINAL CAMERA REFINEMENT COMPLETE',N['sha256'],flush=True)

