import bpy,pathlib,json,hashlib,struct,math
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R03';B=P/'delivery_CONTEXT_R01'
N=json.loads((O/'R15_build_receipt.json').read_text());V=json.loads((O/'R15_reopen_validation.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['native_sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
code=(P/'verify_render_R15.py').read_text()
oldcode=(P/'build_context_R14.py').read_text()
exec(oldcode[oldcode.index('def sig(o):'):oldcode.index('ctxnames=')])
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
before={o.name:sig(o) for o in S.objects}
FT=.3048
# Reuse validated geometric helpers and local wall-envelope checks.
exec(oldcode[oldcode.index('def mesh_data('):oldcode.index('terrain=next(')])
r15=(P/'build_context_R15.py').read_text()
exec(r15[r15.index('def facade_groups('):r15.index('mats=[mat[k]')])
from mathutils.bvhtree import BVHTree
terrain=next(o for o in root.all_objects if o.name.startswith('CTX terrain'))
tb=BVHTree.FromPolygons([v.co.copy() for v in terrain.data.vertices],[tuple(p.vertices) for p in terrain.data.polygons],all_triangles=True)
def ground(x,y):
 h=tb.ray_cast(Vector((x*FT,y*FT,120)),Vector((0,0,-1)),240)
 return h[0].z/FT if h[0] is not None else 0
D=bpy.data.collections.new('14 | R15 immediate rear elevation studies - interpreted');root.children.link(D)
def findmat(s):
 return next(m for m in bpy.data.materials if s in m.name)
mats=[findmat('R15 painted trim off white'),findmat('R15 contextual window glass'),findmat('R15 shaded glass'),findmat('R15 limestone lintel'),findmat('R15 dark entry door')]
base={r['id']:r for r in Q['buildings']};byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
ids=[567374,567543,567166,567389,566782]
changed=[];records=[]
for ident in ids:
 o=byid[ident];r=base[ident]
 fd=np.array([1.,0.]) if 'CULLOM' in r['address'] else np.array([0.,1.])
 groups=facade_groups(o,fd)
 if not groups:continue
 frontmax=max(g['front'] for g in groups)
 faces=[];mi=[];count=0
 for g in groups:
  if g['front']<frontmax-2:continue
  lo,hi=g['lo'],g['hi'];w=hi-lo
  if w<6:continue
  gr=ground(*(g['a']+g['u']*(lo+hi)/2))
  for row in range(2):
   za=gr+4+9.2*row;zb=za+4.4
   n=max(1,min(3,int((w-2)/6)))
   for j in range(n):
    c=lo+1+(j+.5)*(w-2)/n;ww=min(2.8,(w-2)/n*.61)
    a,b=c-ww/2,c+ww/2
    if not ok(g,a-.16,b+.16,za-.12,zb+.12):continue
    addbox(faces,mi,g,a-.13,b+.13,za-.1,zb+.1,.025,.15,0)
    addbox(faces,mi,g,a+.04,b-.04,za+.05,zb-.05,.16,.19,1+(ident+j)%2)
    mid=(za+zb)/2
    addbox(faces,mi,g,a+.04,b-.04,mid-.05,mid+.05,.195,.23,0)
    addbox(faces,mi,g,a-.18,b+.18,za-.14,za-.035,.026,.23,3)
    count+=1
 if not faces:continue
 old=next((d for d in root.all_objects if d.name.startswith('CTX facade study %d |'%ident)),None)
 if old:
  keep=[];ks=[]
  for po in old.data.polygons:
   vs=[list(old.data.vertices[i].co/FT) for i in po.vertices];ce=np.mean(vs,axis=0)
   if abs(np.asarray(po.normal[:2])@fd)>.74 and ce[:2]@fd>frontmax-3:continue
   keep.append(vs);ks.append(po.material_index)
  if keep:replace(old,keep,list(old.data.materials),ks)
  else:old.hide_render=True;old.hide_viewport=True
  changed.append(old.name)
 d=add('R15 | '+r['address']+' | rear elevation study',faces,D,mats,mi);d['basis']='Restrained rear facade interpretation within actual mapped wall envelope. No verified opening locations.'
 records.append({'id':ident,'address':r['address'],'windows_interpreted':count})
# Add outward-looking rooftop inspection camera, not an installation or verified sightline.
cams=next(c for c in root.children if 'camera' in c.name.lower())
d=bpy.data.cameras.new('R15 CTX | 09 rooftop outward');o=bpy.data.objects.new(d.name,d);cams.objects.link(o)
o.location=Vector((48,13,34))*FT;o.rotation_euler=(Vector((100,55,23))*FT-o.location).to_track_quat('-Z','Y').to_euler();d.lens=30;d.clip_start=.05;d.clip_end=1000
N['cameras']['CTX09_Rooftop_Outward']=o.name
# Existing architecture and all other original objects remain unchanged except explicitly replaced rear panels.
assert all(sig(S.objects[n])==h for n,h in before.items() if n not in changed)
dest=O/'Cullom_Phase1_R15_Context_Final.blend';assert not dest.exists()
S.camera=S.objects[N['cameras']['CTX02_Corner']]
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
N['initial_native_sha256']=N['sha256'];N['file']=dest.name;N['sha256']=sha(dest);N['rear_studies']=records;N['changed_rear_panel_objects']=changed;N['context_collections']=len(root.children);N['context_meshes']=sum(o.type=='MESH' for o in root.all_objects)
(O/'R15_final_receipt.json').write_text(json.dumps(N,indent=2))
# Verify final file reopen and unchanged objects before rendering.
bpy.ops.wm.open_mainfile(filepath=str(dest));S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
assert all(sig(S.objects[n])==h for n,h in before.items() if n not in changed)
assert len([i for i in bpy.data.images if i.source=='FILE'])==29 and all(i.packed_file for i in bpy.data.images if i.source=='FILE') and not bpy.data.libraries
(O/'R15_final_validation.json').write_text(json.dumps({'pass':True,'sha256':N['sha256'],'base_reopen_validation':V,'unchanged_existing_objects':len(before)-len(changed),'rear_studies':records,'changed_existing_objects':changed,'packed_images':29,'external_libraries':0},indent=2))
print('FINAL REOPEN PASS',N['sha256'],records,flush=True)
import shutil
Dout=O/'release_inspection';Dout.mkdir(exist_ok=True)
for k in ['CTX01_Cullom_Street','CTX02_Corner','CTX03_Oakley_Street']:
 shutil.copy2(O/'inspection'/(k+'.png'),Dout/(k+'.png'))
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception:pass
for k,n in N['cameras'].items():
 if (Dout/(k+'.png')).exists():continue
 S.camera=S.objects[n];S.render.filepath=str(Dout/(k+'.png'))
 try:bpy.ops.render.render(write_still=True)
 except Exception:S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('FINAL ALL NINE RENDERS COMPLETE',flush=True)

