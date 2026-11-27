import bpy,json, pathlib, math, collections, numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R02';s=bpy.context.scene
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get();ft=.3048
def ray(p,v):
 hit,loc,n,idx,obj,mat=s.ray_cast(deps,Vector(p)*ft,Vector(v),distance=100*ft)
 if not hit:return None
 me=obj.data
 poly=me.polygons[idx] if idx>=0 and idx<len(me.polygons) else None
 ma=me.materials[poly.material_index] if poly else None
 return {'object':obj.name,'pid':obj.get('source_instance_pid'),'point_ft':[round(q/ft,4) for q in loc],'normal':list(n),'face':idx,'material':ma.name if ma else None,'front_id':ma.get('source_front_material_id') if ma else None,'back_id':ma.get('source_back_material_id') if ma else None}
hits=collections.Counter();detail=[]
for x in range(13,60,2):
 for y in range(5,28,2):
  r=ray((x,y,-.2),(0,0,1))
  if r and 2.8<r['point_ft'][2]<6.1:
   hits[(r['object'],r['material'],r['front_id'],r['back_id'])]+=1;detail.append(r)
print('LL UPWARD HITS',hits,flush=True)
(O/'ceiling_ray_probes.json').write_text(json.dumps(detail,indent=2),encoding='utf8')
a=json.loads((P/'section_diagnostics.json').read_text(encoding='utf8'))
print('ROOM GEOMETRY:')
for x in a['objects']:
 n=x['source'].lower()
 if any(k in n for k in ['vanity','toilet','wc ','wc-','shower','tub','powder','steam','sauna','bath 1','bath 2','lavatory','doghouse','skylight','roof hatch','roof door','rec room','bar cabinet']):
  print(x['source'],[[round(v,2) for v in q] for q in x['bounds_ft']],x['material'],flush=True)
# Preview render all current cameras, with temporary roof view and alternative stair / bath candidates.
camcol=next(c for c in s.collection.children if c.name.startswith('05 |'))
def cam(name,pos,target,lens):
 data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);camcol.objects.link(o);o.location=Vector(pos)*ft;o.rotation_euler=(Vector(target)*ft-o.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;data.clip_start=.025;data.clip_end=250;return o
cams={k:bpy.data.objects[n] for k,n in json.loads(s['inspection_camera_names']).items()}
cams['09_Roof']=cam('09 Roof',(70,-10,48),(36,18,26.8),34)
cams['10_Stair_alt']=cam('10 Stair alt',(37.5,16.5,10.9),(41.5,24.2,11.6),20)
cams['11_Primary_alt']=cam('11 Primary alt',(19.8,18.8,21.1),(13.4,21.4,18.6),23)
cams['12_LL_alt']=cam('12 LL alt',(28,7,-.1),(40.5,13,-.7),22)
cams['13_Bath_C03']=cam('13 C03 source',(43.4,11.8,21.1),(37.8,9.0,19.2),18)
cams['14_Bath_C04']=cam('14 C04 source',(50.5,21.5,21.2),(48.5,25.3,19.2),18)
cams['15_Powder']=cam('15 Powder source',(48.3,22,10.5),(47.4,25.3,9.2),18)
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1000;s.render.resolution_y=680;s.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=(d.type=='OPTIX')
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except Exception:pass
rd=O/'preview';rd.mkdir(exist_ok=True)
for k,cam in cams.items():
 path=rd/(k+'.png')
 if path.exists():continue
 s.camera=cam;s.render.filepath=str(path);print('RENDER',k,flush=True)
 try:bpy.ops.render.render(write_still=True)
 except Exception:
  s.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,flush=True)
print('PREVIEWS COMPLETE',flush=True)

