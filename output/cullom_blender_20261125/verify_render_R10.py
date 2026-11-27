import bpy,json,pathlib,hashlib,collections,math,numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R10'
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text(encoding='utf8'))
R=json.loads((P/'delivery_R04'/'R04_build_receipt.json').read_text(encoding='utf8'))
N=json.loads((O/'R10_refinement_receipt.json').read_text()); R.update(file=N['file'],sha256=N['sha256'],cameras=N['cameras']); S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']]
assert hashlib.sha256((O/R['file']).read_bytes()).hexdigest()==R['sha256']
assert hashlib.sha256((P/'delivery_R03'/'Cullom_Design_Development_R03.blend').read_bytes()).hexdigest()==R['R03_sha256']
issues=[];notes=[];stats=collections.Counter()
def bounds(ob):
 v=np.empty(len(ob.data.vertices)*3,dtype=np.float64);ob.data.vertices.foreach_get('co',v)
 t=np.array(ob.matrix_world,dtype=float);q=v.reshape(-1,3)@t[:3,:3].T+t[:3,3]
 return np.array([q.min(0),q.max(0)])/0.0254
bpy.context.window.scene=S;bpy.context.view_layer.update()
for ob in S.objects:
 if ob.type!='MESH':continue
 me=ob.data;stats['new_mesh_objects']+=1
 if not len(me.vertices):issues.append(['empty_mesh',ob.name]);continue
 if any(not math.isfinite(x) for v in me.vertices for x in v.co):issues.append(['nonfinite',ob.name])
 if len(me.polygons):
  stats['new_faces']+=len(me.polygons)
  bad=[p.index for p in me.polygons if p.area<1e-13 or len(set(p.vertices))<3]
  if bad:issues.append(['degenerate_polygon',ob.name,len(bad)])
  if any(p.material_index>=len(me.materials) or me.materials[p.material_index] is None for p in me.polygons):issues.append(['invalid_material',ob.name])
  if not (me.uv_layers or ob.get('product_code') or ob.name.startswith(('R06 |','R08 | Dining '))):issues.append(['missing_uv',ob.name])
 else:stats['wire_reference_meshes']+=1
 if ob.get('product_code'):
  sku=ob['product_code']
  if sku.startswith('K-'):
   dims=np.ptp(bounds(ob),axis=0)
   target=np.array(R['exact_manufacturer_dimensions_in'][sku])
   if np.max(np.abs(dims-target))>.0002:issues.append(['fixture_scale',ob.name,dims.tolist(),target.tolist()])
   stats['exact_manufacturer_instances']+=1
# CAD-derived wall extents / envelope measurements and floor datum checks.
geom_checks={}
for k,D in G['levels'].items():
 name=k+' | finished slab and underside';ob=S.objects.get(name)
 if not ob:issues.append(['missing_level_slab',name]);continue
 b=bounds(ob);expected=D['elev'][0];geom_checks[k]={'slab_bounds_in':b.tolist(),'expected_finish_elevation_in':expected,'wall_area_sqft':D['wall_area_sqft']}
 if abs(b[1,2]-expected)>.0002:issues.append(['floor_datum',k,b[1,2],expected])
 w=S.objects.get(k+' | wall assemblies - CAD profile')
 if not w:issues.append(['missing_wall',k])
 else:geom_checks[k]['wall_bounds_in']=bounds(w).tolist()
roof=S.objects['A104 | doghouse walls - 198.107SF envelope'];rb=bounds(roof)
expected=np.array(G['roof']['doghouse_bounds_in'])
if np.max(np.abs(rb[:,:2].reshape(-1)-expected))>.001:issues.append(['roof_outline',rb.tolist(),expected.tolist()])
geom_checks['roof']={'doghouse_bounds_in':rb.tolist(),'footprint_area_sqft':G['roof']['doghouse_area_sqft'],'body_dimensions_in':[G['roof_body_depth_in'],G['roof_body_width_in']]}
for rec in R['stairs']:
 flight=rec['flight'];obs=[o for o in S.objects if o.name.startswith(flight+' | tread ')]
 zs=sorted(bounds(o)[1,2] for o in obs)
 if len(zs)!=rec['treads'] or max(abs((b-a)-rec['riser_in']) for a,b in zip(zs,zs[1:]))>.001:issues.append(['stair_count_or_rise',flight,zs])
 geom_checks[flight]={'treads':len(zs),'risers':rec['risers'],'tread_top_elevations_in':zs,'riser_in':rec['riser_in'],'actual_clear_width_in':rec['D_clear_width_in']}
# Verify existing R03 source mesh instances against R01 conversion manifest.
bpy.context.window.scene=L;V=bpy.context.view_layer
original=[(lc,lc.exclude) for lc in V.layer_collection.children]
for lc,_ in original:lc.exclude=False
V.update()
base=json.loads((P/'delivery_R01'/'conversion_receipt.json').read_text(encoding='utf8'))
mx=0.;mb=0.
for r in base['mesh_instances']:
 ob=L.objects.get(r['object'])
 if not ob:issues.append(['legacy_missing',r['object']]);continue
 t=np.array(ob.matrix_world,dtype=float);e=float(np.max(np.abs(t-np.array(r['matrix']))));mx=max(mx,e)
 b=bounds(ob)*.0254;e2=float(np.max(np.abs(b-np.array(r['bounds_m']))));mb=max(mb,e2)
 if e>2e-5 or e2>2e-5 or len(ob.data.polygons)!=r['triangles']:issues.append(['legacy_source_changed',ob.name,e,e2])
 stats['legacy_mesh_instances']+=1;stats['legacy_triangles']+=len(ob.data.polygons)
for lc,ex in original:lc.exclude=ex
V.update()
packed=[]
for im in bpy.data.images:
 if im.source!='FILE':continue
 if not im.packed_file or not im.size[0] or not im.size[1]:issues.append(['missing_image',im.name]);continue
 sha=hashlib.sha256(bytes(im.packed_file.data)).hexdigest()
 if im.name.startswith('SU '):
  prefix=im.name.split(' | ')[0].split()[-1];f=P/'recovered_assets'/'textures'/('MAT_%04d.png'%int(prefix))
  if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=sha:issues.append(['source_texture_hash',im.name])
 packed.append({'name':im.name,'size':list(im.size),'sha256':sha})
if len(packed)!=28 or len(bpy.data.libraries):issues.append(['dependencies',len(packed),len(bpy.data.libraries)])
if stats['legacy_mesh_instances']!=2038:issues.append(['legacy_count',stats['legacy_mesh_instances']])
if S.unit_settings.system!='IMPERIAL' or S.unit_settings.scale_length!=1:issues.append(['units'])
report={'file':R['file'],'sha256':R['sha256'],'stats':dict(stats),'geometry_checks':geom_checks,'legacy_max_matrix_delta':mx,'legacy_max_bounds_delta_m':mb,'packed_images':packed,'external_libraries':len(bpy.data.libraries),'issues':issues,'pass':not issues,'scope':'Technical model/geometry validation only, not construction or code/fit certification.'}
(O/'R10_reopen_validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
print('REOPEN CHECKS',dict(stats),'geometry',geom_checks['roof'],'ISSUES',issues[:12],flush=True)
# Do not block diagnostic rendering on correctable geometry checks; report then inspect.
bpy.context.window.scene=S;V=bpy.context.view_layer;V.update()
S.render.engine='CYCLES';S.cycles.samples=28;S.cycles.use_denoising=True
S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
try:
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=(d.type=='OPTIX')
 if any(d.use for d in p.devices):S.cycles.device='GPU'
except Exception as e:print('CPU fallback',e,flush=True)
print('RENDER DEVICE',S.cycles.device,flush=True)
rd=O/'inspection';rd.mkdir(exist_ok=True)
cams=R['cameras'];levs={k:next(c for c in S.collection.children if c.name.startswith(n)) for k,n in [('LL','01 |'),('1F','02 |'),('2F','03 |'),('RF','04 |')]}
stairs=next(c for c in S.collection.children if c.name.startswith('05 |'));site=next(c for c in S.collection.children if c.name.startswith('06 |'))
orig={c:c.hide_render for c in [*levs.values(),stairs,site,*stairs.children]}
for k in ('21_PrimaryShower','07_HallBath'):
 for c,val in orig.items():c.hide_render=val
 if 'Cutaway' in k:
  focus={'10_1F_Cutaway':'1F','11_2F_Cutaway':'2F','12_LL_Cutaway':'LL'}[k]
  for l,c in levs.items():c.hide_render=(l!=focus)
  site.hide_render=True
  for c in stairs.children:c.hide_render=not (c.name.startswith({'LL':'LL to 1F','1F':'1F to 2F','2F':'2F to roof'}[focus]) or (focus=='1F' and c.name.startswith('R07 | Rear stair')))
 # Camera inside basement: grade plane would cut off view but is above ceiling. 
 S.camera=S.objects[cams[k]];path=rd/(k+'.png')
 S.render.filepath=str(path);print('RENDER',k,flush=True)
 try:bpy.ops.render.render(write_still=True)
 except Exception as e:
  print('GPU failure',str(e),flush=True);S.cycles.device='CPU';bpy.ops.render.render(write_still=True)
 print('RENDERED',k,path.stat().st_size,flush=True)
for c,val in orig.items():c.hide_render=val
print('ALL R09 RENDERS COMPLETE',flush=True)

