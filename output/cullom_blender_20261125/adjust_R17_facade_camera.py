import bpy,pathlib,json,hashlib
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R05';N=json.loads((O/'R17_build_receipt.json').read_text());dest=O/N['file']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R17-CTX-R05');root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
ids=[567374,567543,567166];bb=[]
for i in ids:
 o=next(o for o in root.all_objects if o.get('source_id')==i);bb.extend([o.matrix_world@Vector(c) for c in o.bound_box])
FT=.3048;mn=np.min(np.array([v[:] for v in bb]),axis=0)/FT;mx=np.max(np.array([v[:] for v in bb]),axis=0)/FT;cc=(mn+mx)/2
cam=S.objects['R17 CTX | 11 Cullom neighboring photo elevations'];cam.location=Vector((mn[0]-42,cc[1],cc[2]-8))*FT;target=Vector((cc[0],cc[1],cc[2]-2))*FT;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=24
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.camera=cam;S.render.filepath=str(O/'inspection'/'CTX11_Adjacent_House_Photos.png')
try:
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type='OPTIX';pref.get_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in pref.devices):S.cycles.device='GPU'
except Exception:pass
try:bpy.ops.render.render(write_still=True)
except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
h=hashlib.sha256(dest.read_bytes()).hexdigest();N['sha256']=h;N['bytes']=dest.stat().st_size;N['camera_adjustment']='Lower and widen R17 dedicated address-photo facade inspection camera; geometry unchanged.'
(O/'R17_build_receipt.json').write_text(json.dumps(N,indent=2))
print('CAMERA FIX',N['bytes'],h,flush=True)

