import bpy,pathlib,json,hashlib,shutil
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';N=json.loads((O/'R18_build_receipt.json').read_text());f=O/N['file']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'));cc=next(c for c in root.children if c.name=='10 | Context inspection cameras')
# replace one incorrect multi-front camera with two street-level cameras on each actual frontage.
old=S.objects.get('R18 CTX | 12 Cullom remaining address properties')
if old:bpy.data.objects.remove(old,do_unlink=True)
def cam(name,loc,target,lens=26):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);cc.objects.link(o);o.location=Vector(loc)*.3048;o.rotation_euler=(Vector(target)*.3048-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.05;d.clip_end=800;return o
c12=cam('R18 CTX | 12A 2301-2303 W Cullom street facade',(-154,31,8),(-111,31,8),28)
c13=cam('R18 CTX | 12B 2312-2318 W Cullom street facade',(103,167,8),(53,167,8),28)
S['R18_camera_correction']='Separated north and south facing frontage cameras; no property or tree relocation.'
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
for nm,o in [('CTX12A_2301_2303_Frontage',c12),('CTX12B_2312_2318_Frontage',c13)]:
 S.camera=o;S.render.filepath=str(O/'inspection'/(nm+'.png'));bpy.ops.render.render(write_still=True);print('RENDER',nm,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True)
N['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();N['bytes']=f.stat().st_size;N['new_cameras']=[c12.name,c13.name];(O/'R18_build_receipt.json').write_text(json.dumps(N,indent=2));print('SAVED',N['bytes'],N['sha256'],flush=True)

