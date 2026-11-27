import bpy,pathlib,json,hashlib
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';N=json.loads((O/'R18_build_receipt.json').read_text());f=O/N['file'];S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06')
for name,loc,target in [('R18 CTX | 12A 2301-2303 W Cullom street facade',(-112,31,9),(-73,31,9)),('R18 CTX | 12B 2312-2318 W Cullom street facade',(50,167,9),(11,167,9))]:
 o=S.objects[name];o.location=Vector(loc)*.3048;o.rotation_euler=(Vector(target)*.3048-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=30
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
for nm,name in [('CTX12A_2301_2303_Frontage', 'R18 CTX | 12A 2301-2303 W Cullom street facade'),('CTX12B_2312_2318_Frontage','R18 CTX | 12B 2312-2318 W Cullom street facade')]:
 S.camera=S.objects[name];S.render.filepath=str(O/'inspection'/(nm+'.png'));bpy.ops.render.render(write_still=True);print('RENDER',nm,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True);N['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();N['bytes']=f.stat().st_size;N['camera_adjustment']='Cameras targeted at actual GIS front facade planes, not footprint centroids.';(O/'R18_build_receipt.json').write_text(json.dumps(N,indent=2));print('SAVED',N['bytes'],N['sha256'],flush=True)

