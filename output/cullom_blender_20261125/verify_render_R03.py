import bpy,json,pathlib,hashlib,math,collections,numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R03'
s=bpy.context.scene;v=bpy.context.view_layer
R=json.loads((P/'delivery_R01'/'conversion_receipt.json').read_text(encoding='utf8'))
Q=json.loads((O/'refinement_receipt.json').read_text(encoding='utf8'))
assert hashlib.sha256((O/Q['model']).read_bytes()).hexdigest()==Q['sha256']
issues=[];tot=collections.Counter();mx=0.;mb=0.
# Evaluate excluded source geometry too; restore exactly after checks.
old=[(lc,lc.exclude) for lc in v.layer_collection.children]
for lc,_ in old:lc.exclude=False
v.update()
for r in R['mesh_instances']:
 ob=bpy.data.objects.get(r['object'])
 if not ob:issues.append(['missing',r['object']]);continue
 me=ob.data;t=np.array(ob.matrix_world,dtype=float)
 err=float(np.max(np.abs(t-np.array(r['matrix']))));mx=max(mx,err)
 if err>2e-5:issues.append(['transform',ob.name,err])
 co=np.empty(len(me.vertices)*3,dtype=np.float64);me.vertices.foreach_get('co',co);q=co.reshape(-1,3)@t[:3,:3].T+t[:3,3]
 err=float(np.max(np.abs(np.array([q.min(0),q.max(0)])-np.array(r['bounds_m']))));mb=max(mb,err)
 if err>2e-5:issues.append(['bounds',ob.name,err])
 if len(me.polygons)!=r['triangles']:issues.append(['triangle count',ob.name])
 if len(me.uv_layers)!=2:issues.append(['uv count',ob.name])
 if any(p.material_index>=len(me.materials) or me.materials[p.material_index] is None for p in me.polygons):issues.append(['material index',ob.name])
 if not all(a in me.attributes for a in ['SU_Face_PID','SU_Front_Mat_ID','SU_Back_Mat_ID','SU_Tag_Index']):issues.append(['source face metadata',ob.name])
 tot['mesh_records']+=1;tot['triangles']+=len(me.polygons);tot[r['disposition']+'_triangles']+=len(me.polygons)
tot['instances']=sum(o.type=='EMPTY' and 'source_pid' in o for o in bpy.data.objects)
tot['shared_meshes']=sum(m.users>1 for m in bpy.data.meshes)
packed=[]
for im in bpy.data.images:
 if im.source!='FILE':continue
 if not im.packed_file or not im.size[0] or not im.size[1]:issues.append(['image unpacked/empty',im.name]);continue
 sha=hashlib.sha256(bytes(im.packed_file.data)).hexdigest()
 # Compare directly to recovered source texture, not path.
 prefix=im.name.split(' | ')[0].split()[-1]
 f=P/'recovered_assets'/'textures'/('MAT_%04d.png'%int(prefix))
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=sha:issues.append(['texture hash',im.name])
 packed.append({'name':im.name,'width':im.size[0],'height':im.size[1],'sha256':sha})
# Exact shader wiring checks: front/original, back/PT02; unchanged source UV and IDs.
for rec in Q['changes']:
 ob=bpy.data.objects[rec['object']]
 if rec['type']=='ceiling underside material':
  for fc in rec['faces']:
   f=ob.data.polygons[fc['face']];ma=ob.data.materials[f.material_index]
   if not ma.name.startswith('PT-02 underside') or ob.data.attributes['SU_Face_PID'].data[f.index].value!=fc['source_pid']:issues.append(['ceiling source binding',ob.name,f.index]);continue
   nt=ma.node_tree;o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);mix=o.inputs['Surface'].links[0].from_node
   paint=next(n for n in nt.nodes if n.label=='PT-02 flat white, provisional')
   if mix.type!='MIX_SHADER' or mix.inputs[0].links[0].from_socket.name!='Backfacing' or mix.inputs[1 if fc['paint_front'] else 2].links[0].from_node!=paint or mix.inputs[2 if fc['paint_front'] else 1].links[0].from_node==paint:issues.append(['ceiling shader branch',ob.name,f.index])
   tot['ceiling_triangles']+=1
 if rec['type']=='mirror optical material':
  for fidx,_ in rec['faces']:
   if not ob.data.materials[ob.data.polygons[fidx].material_index].name.startswith('MR | Mirror glass'):issues.append(['mirror',ob.name,fidx])
   tot['mirror_triangles']+=1
for lc,ex in old:lc.exclude=ex
v.update()
vis={lc.collection.name:lc.exclude for lc in v.layer_collection.children}
if not any(n.startswith('02 |') and ex for n,ex in vis.items()) or not any(n.startswith('03 |') and ex for n,ex in vis.items()):issues.append(['visibility'])
if s.unit_settings.system!='IMPERIAL' or abs(s.unit_settings.scale_length-1)>1e-8:issues.append(['unit scale'])
if tot['mesh_records']!=2038 or tot['instances']!=2092 or tot['triangles']!=173083 or len(packed)!=28:issues.append(['counts',dict(tot),len(packed)])
if len(bpy.data.libraries)!=0:issues.append(['linked libraries',len(bpy.data.libraries)])
receipt={'model':Q['model'],'sha256':Q['sha256'],'validation_process':'Independent background Blender reopen of saved file, no source regeneration','checks':dict(tot),'max_world_transform_delta':mx,'max_bound_delta_m':mb,'packed_images':packed,'units':s.unit_settings.system,'unit_scale':s.unit_settings.scale_length,'default_visibility':vis,'external_libraries':len(bpy.data.libraries),'issues':issues,'pass':not issues}
(O/'reopen_validation.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
print('VALIDATION',dict(tot),mx,mb,'ISSUES',issues[:10],flush=True)
assert not issues,issues[:10]
s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.resolution_x=1600;s.render.resolution_y=1080;s.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=(d.type=='OPTIX')
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except Exception:pass
rd=O/'inspection';rd.mkdir(exist_ok=True)
cams=json.loads(s['inspection_camera_names'])
order=['06_Lower_Level','03_Kitchen','13_Primary_Vanity','07_Primary_Bath','10_Bath_C03','11_Bath_C04','12_Powder']+[k for k in cams if k not in ['06_Lower_Level','03_Kitchen','13_Primary_Vanity','07_Primary_Bath','10_Bath_C03','11_Bath_C04','12_Powder']]
for k in order:
 path=rd/(k+'.png')
 if path.exists():continue
 s.camera=bpy.data.objects[cams[k]];s.render.filepath=str(path);print('RENDER',k,flush=True)
 try:bpy.ops.render.render(write_still=True)
 except Exception:
  s.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,path.stat().st_size,flush=True)
print('ALL RENDERS COMPLETE',flush=True)

