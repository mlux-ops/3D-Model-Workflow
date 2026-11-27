import bpy, pathlib,json, gzip, numpy as np, collections, hashlib, math
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent
O=P/'delivery_R01'; R=json.loads((O/'conversion_receipt.json').read_text(encoding='utf8'))
s=bpy.context.scene; bpy.context.view_layer.update()
issues=[]; checks=collections.Counter(); stats=collections.Counter()
for rec in R['mesh_instances']:
 ob=bpy.data.objects.get(rec['object'])
 if ob is None:issues.append(['missing',rec['object']]);continue
 if len(ob.data.polygons)!=rec['triangles']:issues.append(['triangles',ob.name])
 delta=float(np.max(np.abs(np.array(ob.matrix_world)-np.array(rec['matrix']))))
 if delta>2e-5:issues.append(['transform',ob.name,delta])
 coords=np.empty(len(ob.data.vertices)*3);ob.data.vertices.foreach_get('co',coords); t=np.array(ob.matrix_world);q=coords.reshape(-1,3)@t[:3,:3].T+t[:3,3]
 b=np.array([q.min(0),q.max(0)])
 err=float(np.max(np.abs(b-np.array(rec['bounds_m']))))
 if err>2e-5:issues.append(['bounds',ob.name,err])
 if len(ob.data.uv_layers)!=2:issues.append(['uvs',ob.name])
 if any(p.material_index>=len(ob.data.materials) for p in ob.data.polygons):issues.append(['material_index',ob.name])
 if not all(x in ob.data.attributes for x in ['SU_Face_PID','SU_Front_Mat_ID','SU_Back_Mat_ID','SU_Tag_Index']):issues.append(['metadata',ob.name])
 stats[rec['disposition']]+=len(ob.data.polygons)
 checks['mesh_instances']+=1
# Validate all transforms, including hidden objects; depsgraph can omit excluded objects; matrix_world saved as independent comparison.
for im in bpy.data.images:
 if im.source=='FILE':
  checks['file_images']+=1
  if not im.packed_file or im.size[0]==0:issues.append(['unpacked',im.name])
checks['empties']=sum(o.type=='EMPTY' and 'source_pid' in o for o in bpy.data.objects)
checks['shared_mesh_data']=sum(m.users>1 for m in bpy.data.meshes)
checks['scene_units']=s.unit_settings.system
checks['scene_scale']=s.unit_settings.scale_length
print('CHECKS',dict(checks),'STATS',dict(stats),'ISSUES',len(issues),issues[:10],flush=True)
(O/'initial_reopen_validation.json').write_text(json.dumps({'checks':dict(checks),'stats':dict(stats),'issue_count':len(issues),'issues':issues},indent=2),encoding='utf8')
# render at modest inspection resolution; use GPU if detected and working, CPU otherwise
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True
s.render.resolution_x=1000;s.render.resolution_y=700;s.render.resolution_percentage=100
s.render.threads_mode='AUTO'
try:
 p=bpy.context.preferences.addons['cycles'].preferences
 for backend in ('OPTIX','CUDA','HIP','ONEAPI'):
  try:
   p.compute_device_type=backend;p.get_devices()
   gpus=[d for d in p.devices if d.type!='CPU']
   if gpus:
    for d in p.devices:d.use=d.type!='CPU'
    s.cycles.device='GPU'; print('DEVICE',backend,[(d.name,d.use) for d in p.devices],flush=True);break
  except Exception:pass
except Exception as e:print('CPU',e,flush=True)
rd=O/'inspection_initial';rd.mkdir(exist_ok=True)
for k,name in R['camera_names'].items():
 s.camera=bpy.data.objects[name]
 s.render.filepath=str(rd/(k+'.png'))
 print('RENDER',k,flush=True)
 try:bpy.ops.render.render(write_still=True)
 except Exception as e:
  if s.cycles.device=='GPU':
   print('GPU failure',str(e),flush=True);s.cycles.device='CPU';bpy.ops.render.render(write_still=True)
  else:raise
 print('RENDERED',k,flush=True)

