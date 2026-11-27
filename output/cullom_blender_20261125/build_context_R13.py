import bpy, bmesh, pathlib, json, hashlib, math, random, struct
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; B=P/'delivery_R12'; O=P/'delivery_CONTEXT_R01'
N=json.loads((B/'R12_refinement_receipt.json').read_text()); Q=json.loads((O/'CONTEXT_GEOMETRY_R01.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(B/N['file'])==N['sha256']==Q['source_R12_sha256']
S=bpy.data.scenes[N['scene']]; L=bpy.data.scenes[N['legacy']]; bpy.context.window.scene=S
FT=.3048
# Local-space fingerprints avoid evaluating the already hidden R12 option matrices.
def mesh_sig(o):
 m=o.data;h=hashlib.sha256()
 h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
 for po in m.polygons:
  h.update(struct.pack('<II',len(po.vertices),po.material_index));h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
 for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
 for uv in m.uv_layers:
  h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
 h.update(json.dumps([m.name if m else None for m in o.data.materials]).encode())
 h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
 h.update(str((o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode())
 return h.hexdigest()
before={o.name:mesh_sig(o) for o in S.objects if o.type=='MESH'}
assert len(before)==699
existing_collections={c.name:[c.hide_viewport,c.hide_render] for c in S.collection.children}
existing_light={o.name:{'type':o.data.type,'energy':o.data.energy,'matrix_basis':[list(r) for r in o.matrix_basis]} for o in S.objects if o.type=='LIGHT'}
# Separate context root; turning off the collection returns the R12 architectural model.
root=bpy.data.collections.new('10 | Neighborhood context CTX-R01 - GIS and interpreted detail');S.collection.children.link(root)
def coll(name):
 c=bpy.data.collections.new(name);root.children.link(c);return c
C={k:coll(v) for k,v in {
'terrain':'01 | Terrain - LiDAR ground interpolation and aerial underlay',
'roads':'02 | Street and alley surfaces - approximate ortho tracing',
'walks':'03 | Sidewalks curbs and parkways - approximate',
'near':'04 | Immediate buildings - GIS footprints and heights',
'far':'05 | Distant buildings - GIS massing',
'garages':'06 | Likely accessory buildings and garages',
'details':'07 | Interpreted near facade details - NOT surveyed',
'trees':'08 | Vegetation - 2025 aerial canopy interpretation',
'parcels':'09 | Parcel and registration witnesses - GIS not survey',
'cams':'10 | Context inspection cameras'}.items()}
def srgb(v):
 return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def solid(name,col,rough=.8,metal=0):
 m=bpy.data.materials.new('CTX | '+name);m.use_nodes=True
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 m.diffuse_color=(*col,1);return m
def noise_mat(name,c0,c1,scale,rough=.85):
 m=solid(name,c0,rough);nt=m.node_tree;b=nt.nodes.get('Principled BSDF')
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=3
 co=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(co.outputs['Object'],tex.inputs['Vector'])
 ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*c0,1);ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(*c1,1);nt.links.new(tex.outputs['Fac'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],b.inputs['Base Color'])
 return m
def brick(name,col0,col1):
 m=solid(name,col0,.86);nt=m.node_tree;b=nt.nodes.get('Principled BSDF');t=nt.nodes.new('ShaderNodeTexBrick');t.inputs['Scale'].default_value=1;t.inputs['Brick Width'].default_value=.215;t.inputs['Row Height'].default_value=.065;t.inputs['Mortar Size'].default_value=.008;t.inputs['Mortar Smooth'].default_value=.004;t.inputs['Color1'].default_value=(*col0,1);t.inputs['Color2'].default_value=(*col1,1);t.inputs['Mortar'].default_value=(.30,.27,.23,1)
 uv=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(uv.outputs['UV'],t.inputs['Vector']);nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
 return m
masonry=[brick('schematic red-brown brick',(.22,.078,.043),(.32,.132,.079)),brick('schematic buff brick',(.36,.27,.16),(.45,.33,.20)),brick('schematic dark brick',(.16,.105,.075),(.26,.18,.12)),brick('schematic warm gray brick',(.30,.27,.22),(.40,.35,.28))]
siding=[solid('interpreted neutral siding',(.48,.45,.39)),solid('interpreted gray siding',(.31,.33,.32)),solid('interpreted beige masonry',(.47,.39,.29))]
far=[solid('massing wall warm '+str(i),c) for i,c in enumerate([(.33,.29,.24),(.43,.39,.32),(.35,.26,.19),(.49,.48,.43),(.30,.32,.32)])]
glass=solid('schematic dark window panel',(.055,.085,.104),.28,.12);frame=solid('schematic window trim',(.63,.60,.52),.65)
asphalt=noise_mat('asphalt aggregate',(.063,.064,.061),(.115,.117,.112),10,.93)
concrete=noise_mat('sidewalk concrete',(.44,.43,.40),(.59,.57,.53),7,.9)
curbmat=solid('concrete curb',(.50,.48,.44),.91)
alley=noise_mat('alley aged paving',(.18,.18,.16),(.30,.29,.26),8,.9)
grass=noise_mat('parkway / lawn interpretation',(.075,.13,.043),(.19,.25,.09),2,.95)
bark=noise_mat('tree bark',(.08,.052,.027),(.19,.125,.068),7)
fol=[noise_mat('deciduous crown '+str(i),lo,hi,1.6) for i,(lo,hi) in enumerate([((.045,.105,.025),(.17,.27,.055)),((.06,.13,.033),(.22,.32,.078)),((.039,.09,.023),(.13,.22,.052)),((.085,.155,.04),(.26,.34,.10))])]
# Exact aerial georegistration. Source imagery packed, subject historical roof pixels masked in derived texture.
image=bpy.data.images.load(str(O/'CookCounty_2025_context_underlay.jpg'),check_existing=False);image.name='CTX | Cook County 2025 ortho - masked subject';image.pack()
terrainmat=solid('2025 ortho ground underlay',(.3,.33,.22),.95)
nt=terrainmat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=image;tex.extension='CLIP';nt.links.new(nt.nodes.new('ShaderNodeTexCoord').outputs['UV'],tex.inputs['Vector']);nt.links.new(tex.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
reg=Q['registration'];org=np.array(reg['origin']);nu=np.array(reg['north_axis']);wu=np.array(reg['west_axis']);ex=reg['extent_epsg3435']
def aerialuv(v):
 p=org+nu*v[0]+wu*v[1];return ((p[0]-ex['xmin'])/(ex['xmax']-ex['xmin']),(p[1]-ex['ymin'])/(ex['ymax']-ex['ymin']))
def mesh(name,faces,col,mats,idxs=None,uvfun=None,wire=False):
 vs=[];fs=[];mp={}
 def ix(v):
  key=tuple(round(float(a),6) for a in v)
  if key not in mp:mp[key]=len(vs);vs.append(tuple(a*FT for a in key))
  return mp[key]
 for f in faces:
  ids=tuple(ix(v) for v in f)
  if len(set(ids))>=3:fs.append(ids)
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
 for ma in mats:m.materials.append(ma)
 if idxs is not None:
  assert len(idxs)==len(m.polygons),(name,len(idxs),len(m.polygons))
  for po,i in zip(m.polygons,idxs):po.material_index=i
 if uvfun:
  uv=m.uv_layers.new(name='CTX metric or geospatial UV')
  for po in m.polygons:
   for j,i in enumerate(po.loop_indices):
    v=m.vertices[m.loops[i].vertex_index].co/FT;uv.data[i].uv=uvfun(v,po,j)
 o=bpy.data.objects.new(name,m);col.objects.link(o)
 return o
# The terrain surrounds, rather than fills, the R12 grade/basement void.
o=mesh('CTX terrain 660ft square | interpolated LiDAR samples',Q['terrain'],C['terrain'],[terrainmat],uvfun=lambda v,p,j:aerialuv(v));o['basis']='Cook County Ground_Z from building footprint data, IDW, blend to R12 grade; not surveyed terrain'
# Non-destructive color overlay on existing grade top faces. Do not replace or alter R12 grade mesh.
g=S.objects['R05 | Grade datum with basement void']; faces=[]
for p in g.data.polygons:
 vs=[g.matrix_world@g.data.vertices[i].co for i in p.vertices]
 if all(abs(v.z)<.0002 for v in vs):
  faces.append([(v.x/FT,v.y/FT,v.z/FT+.006) for v in vs])
assert faces
ov=mesh('CTX subject grade overlay | aerial-neutral landscape study',faces,C['terrain'],[terrainmat],uvfun=lambda v,p,j:aerialuv(v));ov['basis']='Overlay follows actual R12 grade top faces; existing void remains open. Proposed landscape not approved.'
# Explicit surface geometry sits above the interpolated terrain.
for key,ma in [('roads',asphalt),('alleys',alley),('sidewalks',concrete),('curbs',curbmat),('parkways',grass)]:
 o=mesh('CTX '+key+' | aerial-derived outline',Q['surfaces'][key],C['roads' if key in ('roads','alleys') else 'walks'],[ma],uvfun=lambda v,p,j:(v[0]*FT,v[1]*FT));o['basis']='Approximate visual tracing of 2025 aerial imagery; not civil survey/approved grading.'
# Building solids: one independent wall/roof mesh per source footprint.
def face_uv(f):
 a=np.array(f[0]);b=np.array(f[1]);w=np.linalg.norm((b-a)[:2])*FT
 return [(0,a[2]*FT),(w,b[2]*FT),(w,f[2][2]*FT),(0,f[3][2]*FT)]
roofmaterials={}
def roofmat(c):
 # Quantized roof color sampled from actual imagery; use procedural surface detail, not invented exact roof material.
 k=tuple(int(round(v*12)) for v in c)
 if k not in roofmaterials:
  t=tuple(srgb(v/12) for v in k);roofmaterials[k]=noise_mat('roof color from ortho '+str(k),tuple(v*.84 for v in t),tuple(min(1,v*1.08+.008) for v in t),6,.86)
 return roofmaterials[k]
def panel_rect(a,b,t0,t1,z0,z1,n,offset):
 a=np.array(a);b=np.array(b);d=b[:2]-a[:2];l=np.linalg.norm(d);u=d/l;n=np.array(n);p0=a[:2]+u*t0+n*offset;p1=a[:2]+u*t1+n*offset
 return [[*p0,z0],[*p1,z0],[*p1,z1],[*p0,z1]]
details_count=0
for r in Q['buildings']:
 ident=r['id'];rng=random.Random(ident);cat='garages' if r['accessory_interpreted'] else 'near' if r['near'] else 'far'
 wa=masonry[ident%len(masonry)] if cat=='near' else siding[ident%len(siding)] if cat=='garages' else far[ident%len(far)]
 ra=roofmat(r['roof_color_srgb'])
 walls=r['walls'];roofs=r['roof_tris'];faces=walls+roofs; idx=[0]*len(walls)+[1]*len(roofs)
 def uvfn(v,p,j):
  if p.index<len(walls):return face_uv(walls[p.index])[j]
  return (v[0]*FT,v[1]*FT)
 o=mesh('CTX BLDG %d.%d | %s'%(ident,r['part'],r['address']),faces,C[cat],[wa,ra],idx,uvfn)
 o['source_id']=ident;o['source_year']=2022;o['height_ft']=r['height_ft'];o['height_basis']=r['height_basis'];o['ground_ft_relative']=r['ground_ft'];o['footprint_sqft']=r['footprint_area_sqft'];o['roof_form']=r['roof'];o['roof_basis']='Aerial interpretation for selected near roofs; otherwise simplified flat massing, not surveyed';o['wall_finish']='Contextual material approximation, not verified facade finish';o['subject_overlap_sqft']=r['subject_overlap_sqft']
 if r['subject_overlap_sqft']>.1:o['coordination_hold']='Retained actual GIS footprint despite parcel-boundary overlap; roof eave/parcel mapping uncertainty.'
 # Give prominent facades readable residential scale with reversible, explicitly schematic window panels.
 # Only close principal buildings; no assertion of actual window count or placement.
 if cat!='near' or r['height_ft']<18:continue
 detail=[];mi=[]
 # Select long edges facing street or subject; omit very narrow side walls.
 cent=np.mean([p for f in r['footprint'] for p in f['outer']],axis=0)
 for w in walls:
  a,b=w[0],w[1];dv=np.array(b[:2])-a[:2];length=np.linalg.norm(dv)
  if length<12:continue
  u=dv/length;normal=np.array([u[1],-u[0]]);mid=(np.array(a[:2])+np.array(b[:2]))/2
  if np.dot(normal,mid-cent)<0:normal=-normal
  # Limit visible facade detail to edges near subject and street, to avoid adding a generic dense window pattern everywhere.
  if math.hypot(mid[0]-42,mid[1]-16)>155:continue
  zlo=max(a[2],b[2]);zhi=min(w[2][2],w[3][2]);ground=r['ground_ft'];floor_count=min(3,max(1,int((zhi-ground-3)/9.5)))
  cols=max(1,min(6,int(length/7.8)))
  for f in range(floor_count):
   bot=ground+3.3+f*9.0;top=bot+4.5
   if top>zhi-.9:continue
   for j in range(cols):
    x=length*(j+.5)/cols;ww=min(3.0,length/(cols*2))
    if x-ww/2-.22<.75 or x+ww/2+.22>length-.75:continue
    detail.append(panel_rect(a,b,x-ww/2-.15,x+ww/2+.15,bot-.15,top+.15,normal,.035));mi.append(0)
    detail.append(panel_rect(a,b,x-ww/2,x+ww/2,bot,top,normal,.06));mi.append(1)
 if detail:
  d=mesh('CTX facade study %d | approximate fenestration'%ident,detail,C['details'],[frame,glass],mi)
  d['basis']='Schematic residential facade articulation, not observed individual openings; independently toggleable.';details_count+=1
# Tree proxy mesh: trunk and branches plus irregular compound crowns. Each tree editable.
def sphere_faces(center,scale,rng,segments=10,rings=7):
 cx,cy,cz=center;rx,ry,rz=scale;v=[];faces=[]
 for k in range(1,rings):
  p=math.pi*k/rings
  for i in range(segments):
   a=2*math.pi*i/segments;jit=rng.uniform(.86,1.15)
   v.append((cx+rx*math.sin(p)*math.cos(a)*jit,cy+ry*math.sin(p)*math.sin(a)*jit,cz+rz*math.cos(p)*jit))
 top=(cx,cy,cz+rz);bottom=(cx,cy,cz-rz)
 for i in range(segments):faces.append([top,v[i],v[(i+1)%segments]])
 for k in range(rings-2):
  for i in range(segments):faces.append([v[k*segments+i],v[(k+1)*segments+i],v[(k+1)*segments+(i+1)%segments],v[k*segments+(i+1)%segments]])
 for i in range(segments):faces.append([v[(rings-2)*segments+i],bottom,v[(rings-2)*segments+(i+1)%segments]])
 return faces
def cylinder(a,b,r0,r1,n=9):
 a=Vector(a);b=Vector(b);axis=(b-a).normalized();u=axis.cross(Vector((1,0,0)))
 if u.length<.01:u=axis.cross(Vector((0,1,0)))
 u.normalize();v=axis.cross(u);v.normalize()
 aa=[a+r0*(math.cos(2*math.pi*i/n)*u+math.sin(2*math.pi*i/n)*v) for i in range(n)];bb=[b+r1*(math.cos(2*math.pi*i/n)*u+math.sin(2*math.pi*i/n)*v) for i in range(n)]
 return [[tuple(aa[i]),tuple(aa[(i+1)%n]),tuple(bb[(i+1)%n]),tuple(bb[i])] for i in range(n)]+[[tuple(x) for x in reversed(aa)],[tuple(x) for x in bb]]
for i,r in enumerate(Q['trees']):
 rng=random.Random(2025+i);x,y,z=r['x'],r['y'],r['ground_ft'];rr=r['radius_ft'];hh=r['height_ft']
 fs=cylinder((x,y,z-.15),(x,y,z+hh*.63),max(.35,rr*.04),.15);mi=[0]*len(fs)
 for j in range(4):
  ang=rng.uniform(0,math.tau);end=(x+math.cos(ang)*rr*.46,y+math.sin(ang)*rr*.46,z+hh*rng.uniform(.62,.80))
  f=cylinder((x,y,z+hh*.32),end,rr*.022,.08,6);fs+=f;mi+=[0]*len(f)
 for j in range(9):
  ang=rng.uniform(0,math.tau);dist=rng.uniform(0,rr*.58);cen=(x+math.cos(ang)*dist,y+math.sin(ang)*dist,z+hh*rng.uniform(.62,.84));sc=(rr*rng.uniform(.38,.62),rr*rng.uniform(.38,.62),rr*rng.uniform(.43,.65))
  f=sphere_faces(cen,sc,rng);fs+=f;mi+=[1+j%4]*len(f)
 t=mesh('CTX tree canopy %02d | interpreted'% (i+1),fs,C['trees'],[bark,*fol],mi)
 t['basis']=r['basis'];t['radius_ft']=rr;t['height_ft']=hh
 for po in t.data.polygons:po.use_smooth=True
# Parcel lines retain actual GIS coordinates, disabled by default so not rendered as physical borders.
for p in Q['parcels']:
 vs=[];edges=[]
 for ring in p['rings']:
  j=len(vs);vs.extend([(x*FT,y*FT,.02) for x,y in ring]);edges.extend((j+i,j+i+1) for i in range(len(ring)-1))
 if not vs:continue
 name='CTX parcel '+str(p['pin']);m=bpy.data.meshes.new(name);m.from_pydata(vs,edges,[]);m.update();o=bpy.data.objects.new(name,m);C['parcels'].objects.link(o);o.display_type='WIRE';o.show_in_front=True;o['address']=str(p['address']);o['basis']='Cook County GIS; not survey'
C['parcels'].hide_render=True;C['parcels'].hide_viewport=True
# Cameras preserve existing architectural cameras and lighting; added context cameras only.
def camera(key,position,target,lens=35,ortho=None):
 d=bpy.data.cameras.new('CTX | '+key);o=bpy.data.objects.new('CTX | '+key,d);C['cams'].objects.link(o);o.location=Vector(position)*FT;o.rotation_euler=(Vector(target)*FT-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.05;d.clip_end=1000
 if ortho:d.type='ORTHO';d.ortho_scale=ortho*FT
 return o.name
cams={
'CTX01_Cullom_Street':camera('01 Cullom street',(-36,51,6.0),(29,14,17),29),
'CTX02_Corner':camera('02 Cullom Oakley corner',(-38,-38,6.4),(31,15,17),27),
'CTX03_Oakley_Street':camera('03 Oakley frontage',(54,-39,6.0),(40,15,17),28),
'CTX04_Neighborhood_Aerial':camera('04 neighborhood aerial',(-132,-145,160),(46,27,7),32),
'CTX05_Rear_Alley':camera('05 rear alley relationship',(136,-43,38),(55,15,16),36),
'CTX06_Full_Context':camera('06 full 660ft context',(43,16,700),(43,16,0),35,940)}
# Site reference data are native editable object metadata and text.
S.name='01 | Phase1 Nov25 - R13 neighborhood context';S['revision']='BL-R13-CTX-R01';S['geographic_registration']=json.dumps(reg);S['scope']='R12 architecture preserved; context GIS massing and visually interpreted details, no construction approval'
T=bpy.data.texts.new('CTX | Provenance and limitations');T.write('Cook County EPSG:3435 parcels, 2022 footprints and LiDAR-derived heights, 2025 ortho. See external source register. Context root toggle removes all added site context. Historical subject IDs 567200 and 567517 excluded; 567374 retained with 31.46 sq ft GIS parcel overlap. Road, curb, sidewalk, parkway, roof, vegetation and facade details approximate. Subject grade color overlay is non-authorized landscape visualization; underlying R12 grade and basement void retained. Prior coordination holds and Brizo $17,832 estimate remain unchanged.')
bpy.context.view_layer.update()
assert all(mesh_sig(S.objects[n])==h for n,h in before.items())
assert all([bpy.data.collections[n].hide_viewport,bpy.data.collections[n].hide_render]==v for n,v in existing_collections.items())
assert all(S.objects[n].data.energy==v['energy'] and [list(r) for r in S.objects[n].matrix_basis]==v['matrix_basis'] for n,v in existing_light.items())
dest=O/'Cullom_Phase1_R13_Context_R01.blend';assert not dest.exists()
S.camera=S.objects[cams['CTX02_Corner']];S.render.filepath='//context_renders/'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
(O/'R13_preservation.json').write_text(json.dumps({'source_mesh_signatures':before,'source_root_collection_visibility':existing_collections,'source_lights':existing_light},indent=2))
receipt={'file':dest.name,'sha256':sha(dest),'source_R12_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'cameras':cams,'original_cameras':N['cameras'],'source_meshes_preserved':len(before),'context_meshes':sum(o.type=='MESH' for o in root.all_objects),'building_count':len(Q['buildings']),'facade_studies':details_count,'tree_candidates':len(Q['trees']),'parcel_count':len(Q['parcels']),'context_collections':{k:v.name for k,v in C.items()},'excluded_historical_structures':Q['excluded_ids'],'architectural_changes':'None. Existing source-dependent R12 holds preserved. TOTO native extraction still unexecuted per last receipt. No plumbing database changes.','price_estimate':17832}
(O/'R13_build_receipt.json').write_text(json.dumps(receipt,indent=2));print('NATIVE SAVED',dest.stat().st_size,receipt['sha256'],receipt['context_meshes'],'context meshes',details_count,'facade studies',flush=True)

