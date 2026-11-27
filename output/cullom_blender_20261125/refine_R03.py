import bpy, pathlib, json, math, hashlib, collections, numpy as np, gzip
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R03'; O.mkdir(exist_ok=True)
S=bpy.context.scene; V=bpy.context.view_layer; FT=.3048;V.update()
r02=P/'delivery_R02'; R=json.loads((P/'delivery_R01'/'conversion_receipt.json').read_text(encoding='utf8'))
assert len(R['mesh_instances'])==2038
assert hashlib.sha256((r02/'Cullom_Design_Development_R02.blend').read_bytes()).hexdigest()=='d0d8e1409e9de739b460ff58a60ecb0300f6f6dc98cb955d8d708d506a67017c'
camcol=next(c for c in S.collection.children if c.name.startswith('05 |'))
core=next(c for c in S.collection.children if c.name.startswith('01 |'))
archive=next(c for c in S.collection.children if c.name.startswith('03 |'))
review=next(c for c in S.collection.children if c.name.startswith('02 |'))
refs=next(c for c in S.collection.children if c.name.startswith('04 |'))
changes=[]; variants={}
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
rgb=tuple(lin(x/255) for x in (246,246,244))
# Probed first-floor slab hits are at 5.68ft (not 4.68ft). Replace only the underside shader on these
# exact existing faces. Preserve source attributes, UVs, tops, and solid geometry.
probes=json.loads((r02/'ceiling_ray_probes.json').read_text(encoding='utf8'))
probe_faces=collections.defaultdict(set)
for r in probes:
 if r['pid']==6097343 and r['front_id'] in (20,153) and r['back_id'] in (20,153):
  probe_faces[r['object']].add(r['face'])
def paint_side(old,front):
 key=(old.name,front)
 if key in variants:return variants[key]
 ma=old.copy();ma.name=('PT-02 underside | '+old.name)[:63];ma.use_fake_user=True
 nt=ma.node_tree;out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
 sock=out.inputs['Surface'];link=sock.links[0];orig=link.from_socket;nt.links.remove(link)
 b=nt.nodes.new('ShaderNodeBsdfPrincipled');b.label='PT-02 flat white, provisional';b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=.88
 g=nt.nodes.new('ShaderNodeNewGeometry');mix=nt.nodes.new('ShaderNodeMixShader')
 nt.links.new(g.outputs['Backfacing'],mix.inputs[0]);nt.links.new(b.outputs[0] if front else orig,mix.inputs[1]);nt.links.new(orig if front else b.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],sock)
 ma['visualization_override']='PT-02 source-probed slab underside; original source shader retained on upper side. No new ceiling assembly.'
 variants[key]=ma;return ma
for name,indices in probe_faces.items():
 ob=bpy.data.objects[name];me=ob.data
 if me.users>1:ob.data=me.copy();me=ob.data
 # Include all horizontal triangles at same elevations and same source floor finishes, not just sampled hits.
 faces=[]
 for poly in me.polygons:
  zs=[(ob.matrix_world@me.vertices[i].co).z/FT for i in poly.vertices]
  if max(zs)-min(zs)>.005 or min(abs(sum(zs)/len(zs)-z) for z in [5.68,5.18])>.02:continue
  old=me.materials[poly.material_index]
  if old.get('source_front_material_id') not in (20,153) or old.get('source_back_material_id') not in (20,153):continue
  wn=(ob.matrix_world.to_3x3().inverted().transposed()@poly.normal).normalized()
  if abs(wn.z)<.98:continue
  front=wn.z<0
  if ob.matrix_world.to_3x3().determinant()<0:front=not front
  new=paint_side(old,front)
  idx=next((i for i,m in enumerate(me.materials) if m==new),None)
  if idx is None:me.materials.append(new);idx=len(me.materials)-1
  faces.append({'face':poly.index,'source_pid':me.attributes['SU_Face_PID'].data[poly.index].value,'z_ft':sum(zs)/len(zs),'old':old.name,'new':new.name,'paint_front':front})
  poly.material_index=idx
 assert indices.issubset({x['face'] for x in faces}),(name,indices-{x['face'] for x in faces})
 ob['PT02_visual_override']='Source-probed existing slab underside. No ceiling framing/depth change.'
 changes.append({'type':'ceiling underside material','object':name,'faces':faces})
assert sum(len(x['faces']) for x in changes)>0
# Source powder mirror is named explicitly. Glass shader was inappropriate for its reflective face.
mirror=bpy.data.materials.new('MR | Mirror glass - neutral silver, provisional');mirror.use_nodes=True
bs=mirror.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.93,.93,.93,1);bs.inputs['Metallic'].default_value=1;bs.inputs['Roughness'].default_value=.025
mirror.diffuse_color=(.8,.8,.8,1);mirror['source_basis']='Native explicitly named powder mirror; reflective visualization only; exact mirror product held.'
for ob in bpy.data.objects:
 if ob.type=='MESH' and ob.get('review_disposition')=='core' and ob.get('source_instance_name','').lower()=='powder mirror':
  if ob.data.users>1:ob.data=ob.data.copy()
  me=ob.data;idx=len(me.materials);me.materials.append(mirror);orig=[]
  # Broad mirror face only, keep edge materials.
  for f in me.polygons:
   n=(ob.matrix_world.to_3x3().inverted().transposed()@f.normal).normalized()
   if abs(n.x)>.95:
    orig.append([f.index,me.materials[f.material_index].name]);f.material_index=idx
  if orig:changes.append({'type':'mirror optical material','object':ob.name,'faces':orig})
# Correct source-identifiable material labels without replacing geometry or asserting product SKUs.
# Existing native proxy glass/tubs/vanities are explicitly NOT the verified selected products.
for ob in bpy.data.objects:
 if ob.type!='MESH' or ob.get('review_disposition')!='core':continue
 n=ob.get('source_instance_name','').lower()
 if any(k in n for k in ['primary shower pan','primary shower glass','primary freestanding tub','primary double vanity sink','primary wc toilet','bath 2 tub/shower','bath 1 tub/shower','bath 1 toilet','bath 2 toilet','powder wc','powder floating vanity']):
  ob['coordination_status']='LEGACY SOURCE PROXY; PL-R03 selection/rough-in/fit not verified. Do not use as product or installation geometry.'
  if n.startswith('primary'):ob['live_finish_assembly']='C.02; PL-R03 Sensori selection reference in embedded text; mounting and fit held.'
# Register exact target dimensions as an independent schematic reference in model coordinates, not fictitious remodeled geometry.
# Keep source reference outlines; add explicit comparison data and use separate reference layer.
S['phase1_body_dimensions_ft']='46ft 4in depth x 25ft 7in width (Nov25 cover); older body 49ft 10-1/2in x 26ft 4-1/2in. Squeezed room/core geometry pending updated Revit.'
S['phase1_roof_dimensions_ft']='15ft 5-3/8in x 12ft 9-3/4in; 198 SF target, staircase and mechanical only. Native roof enclosure not certified.'
S['phase1_status']='Schematic scope applied by segregating garage and earlier studies. Do not treat older native massing as current permit envelope.'
S['finish_authority']='PT-02 correction from source ray probes; original finish shader remains on upper face. Powder mirror optical material corrected. Native proxies remain. PL-R03 not changed.'
# Replace the failed camera candidates with inside-room positions drawn from native section diagnostics.
def cam(name,pos,target,lens=24):
 ob=bpy.data.objects.get(name)
 if not ob:
  d=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,d);camcol.objects.link(ob)
 ob.location=Vector(pos)*FT;ob.rotation_euler=(Vector(target)*FT-ob.location).to_track_quat('-Z','Y').to_euler()
 ob.data.lens=lens;ob.data.clip_start=.025;ob.data.clip_end=250
 ob['purpose']='Native geometry inspection; not a fixture location'
 return ob
cams={k:bpy.data.objects[n] for k,n in json.loads(S['inspection_camera_names']).items()}
cams['04_Stair']=cam('04 Interior | Helix stair',(40,14.4,10.65),(41.5,24.8,12.1),22)
cams['06_Lower_Level']=cam('06 Interior | Lower-level rec room',(28,7,-.1),(40.5,13,-.7),22)
cams['07_Primary_Bath']=cam('07 Interior | Primary bathroom - source geometry',(20.3,18.7,21),(13.5,22.4,19.0),19)
cams['09_Roof']=cam('09 Roof | native enclosure and deck',(70,-10,48),(36,18,26.8),34)
cams['10_Bath_C03']=cam('10 Interior | C03 vanity - source geometry',(39.6,6.6,21),(38.9,4.0,19.5),16)
cams['11_Bath_C04']=cam('11 Interior | C04 bath - source geometry',(50.5,23.65,21.1),(48.3,25.5,19.6),17)
cams['12_Powder']=cam('12 Interior | Powder - source geometry',(49.5,21.1,10.55),(47.5,24.7,9.2),17)
cams['13_Primary_Vanity']=cam('13 Interior | Primary vanity - source geometry',(18.6,21.0,21.1),(17,16.2,19.3),19)
def light(name,loc,target,power,size):
 ob=bpy.data.objects.get(name)
 if not ob:
  l=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,l);camcol.objects.link(ob)
 ob.data.energy=power;ob.data.shape='DISK';ob.data.size=size;ob.data.color=(1,.96,.91);ob.location=Vector(loc)*FT;ob.rotation_euler=(Vector(target)*FT-ob.location).to_track_quat('-Z','Y').to_euler()
 ob['purpose']='Temporary inspection lighting, not electrical or fixture schedule'
light('C03 inspection light',(39.7,5.9,24.8),(38.5,4.5,19),90,.65)
light('C04 inspection light',(49.5,23.5,24.7),(48.2,24.5,19),90,.65)
light('Powder inspection light',(48.8,22.1,14.0),(47.7,24,8.8),70,.6)
light('Primary bath vanity fill',(18.4,18.8,24.6),(17,16.4,19),95,1)
light('LL inspection bounce',(39,11,3.9),(35,14,-3),140,1.6)
# Add portable provenance and coordination notes; no new physical fixtures.
t=bpy.data.texts.get('READ ME | 2300 W Cullom model authority')
t.write('\nBL-R03: exact ray-probed first-floor underside corrected to PT-02 flat white; mirror reflection assigned to source powder mirror; source face and UV metadata retained. Cameras across all levels and three secondary bath conditions, temporary lights. Native envelope is not the Nov25 reduced permit model. Embedded source finish/fixture notes are selection intent, not installation coordinates. PL-R03 live readback 104/104, $17,832 Brizo trade estimate unchanged.\n')
S.name='2300 W Cullom | Design Development R03'
S['inspection_camera_names']=json.dumps({k:o.name for k,o in cams.items()})
S.camera=cams['01_Exterior_Corner'];S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True
S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.filepath='//inspection/'
S.view_settings.view_transform='AgX'
bpy.ops.file.pack_all()
for vl in S.view_layers:vl.use=(vl==V)
V.update();dest=O/'Cullom_Design_Development_R03.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
receipt={'revision':'BL-R03','model':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R02_sha256':hashlib.sha256((r02/'Cullom_Design_Development_R02.blend').read_bytes()).hexdigest(),'changes':changes,'cameras':{k:o.name for k,o in cams.items()},'packed_textures':sum(i.source=='FILE' and bool(i.packed_file) for i in bpy.data.images),'phase1_hold':S['phase1_status']}
(O/'refinement_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
print('R03 SAVED',dest.stat().st_size,'face corrections',[(x['type'],len(x['faces'])) for x in changes],flush=True)

