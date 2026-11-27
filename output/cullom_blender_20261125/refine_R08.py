import bpy, math, pathlib, json, hashlib, collections
from mathutils import Vector,Matrix
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R08';Q=json.loads((O/'R08_placement.json').read_text());N=json.loads((P/'delivery_R07'/'R07_refinement_receipt.json').read_text());G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text());IN=.0254
src=P/'delivery_R07'/N['file'];assert hashlib.sha256(src.read_bytes()).hexdigest()==N['sha256']
S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']]
bpy.context.window.scene=L
V=bpy.context.view_layer
ex=[(c,c.exclude) for c in V.layer_collection.children]
for c,_ in ex:c.exclude=False
V.update();oldm={n:L.objects[n].matrix_world.copy() for n in Q['dining']['objects']}
for c,e in ex:c.exclude=e
bpy.context.window.scene=S;S.name='01 | Phase1 Nov25 - R08 coordinated visualization';bpy.context.view_layer.update()
def coll(p):return next(c for c in S.collection.children if c.name.startswith(p))
def sub(k,p):return next(c for c in S.collection.children if c.name.startswith({'P1_LL':'01 |','P1_1F':'02 |','P1_2F':'03 |','P1_RF':'04 |'}[k])).children.get(p+' | '+k)
def child(n,p):
 c=bpy.data.collections.new(n);p.children.link(c);return c
def mat(p):return next((m for m in bpy.data.materials if m.name.startswith(p)),None)
def material(n,c,r=.5,m=0,cloth=False):
 a=bpy.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True;nodes=a.node_tree.nodes;b=nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=a.diffuse_color;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
 if cloth:
  b.inputs['Sheen Weight'].default_value=.22; t=nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=180;t.inputs['Detail'].default_value=2;bn=nodes.new('ShaderNodeBump');bn.inputs['Strength'].default_value=.16;bn.inputs['Distance'].default_value=.0005;a.node_tree.links.new(t.outputs['Fac'],bn.inputs['Height']);a.node_tree.links.new(bn.outputs['Normal'],b.inputs['Normal'])
 return a
linen=material('R08 | Ivory woven upholstery - visual study',(.64,.59,.51),.87,cloth=True)
sand=material('R08 | Oat linen - visual study',(.48,.40,.30),.84,cloth=True)
taupe=material('R08 | Warm gray woven fabric - visual study',(.29,.27,.23),.85,cloth=True)
sage=material('R08 | Olive gray textile - visual study',(.22,.26,.19),.82,cloth=True)
cream=material('R08 | Soft white linen - visual study',(.82,.78,.70),.87,cloth=True)
rugmat=material('R08 | Wool rug warm neutral - visual study',(.43,.38,.31),.92,cloth=True)
dark=mat('R04 | Blackened') or material('R08 | Dark metal',(.025,.025,.025),.32,.7)
wood=mat('R04 | Millwork oak')
gold=mat('R07 | Brizo Luxe Gold') or material('R08 | Gold finish visual approximation',(.485,.2705,.0648),.27,.83)
steel=mat('R07 | Luxe Steel') or material('R08 | Steel finish visual approximation',(.34,.37,.39),.28,.82)
black=material('R08 | Matte black fitting visual approximation',(.019,.019,.019),.44,.15)
record=[]
def mesh(n,verts,faces,c,m,props):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(n,me);c.objects.link(ob);me.materials.append(m)
 for k,v in props.items():ob[k]=v
 return ob
def uv(me):
 uv=me.uv_layers.new(name='R08 planar UV')
 for p in me.polygons:
  for l in p.loop_indices:
   a=me.vertices[me.loops[l].vertex_index].co
   uv.data[l].uv=(a.x*.8,a.y*.8) if abs(p.normal.z)>.5 else (a.x*.8,a.z*.8) if abs(p.normal.y)>.5 else (a.y*.8,a.z*.8)
def box(n,r,z,Z,c,m,bevel=0,props=None):
 x,y,X,Y=r;v=[(a*IN,b*IN,d*IN) for a,b,d in [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]]
 o=mesh(n,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c,m,props or {});uv(o.data)
 if bevel:
  b=o.modifiers.new('Soft edges - visual study','BEVEL');b.width=min(bevel,(X-x)/2.1,(Y-y)/2.1,(Z-z)/2.1)*IN;b.segments=5
  o.modifiers.new('Weighted face normals','WEIGHTED_NORMAL')
 return o
def tube(n,pts,r,c,m,props,nseg=24):
 # Mesh circular sweep with endcaps; each segment uses oriented tangent. No external curve dependency.
 V=[Vector(p)*IN for p in pts];v=[];f=[]
 for i,p in enumerate(V):
  t=(V[min(i+1,len(V)-1)]-V[max(i-1,0)]).normalized()
  ref=Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))
  a=t.cross(ref).normalized();b=t.cross(a).normalized()
  for j in range(nseg):
   ang=math.tau*j/nseg;v.append(tuple(p+(a*math.cos(ang)+b*math.sin(ang))*r*IN))
 f.append(tuple(reversed(range(nseg))))
 for i in range(len(V)-1):
  for j in range(nseg):f.append((i*nseg+j,i*nseg+(j+1)%nseg,(i+1)*nseg+(j+1)%nseg,(i+1)*nseg+j))
 f.append(tuple(range((len(V)-1)*nseg,len(V)*nseg)))
 ob=mesh(n,v,f,c,m,props)
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 uv(ob.data);return ob
# Rigid transfer of source dining assets. Geometry and transform unchanged except translation.
c=child('R08 | Dining - native source components',sub('P1_1F','Cabinetry and fixtures'));T=Matrix.Translation(Vector(Q['dining']['translation_in'])*IN)
for n in Q['dining']['objects']:
 a=L.objects[n];o=a.copy();o.data=a.data;o.parent=None;o.name='R08 | Dining '+a.name;c.objects.link(o);o.matrix_world=T@oldm[n];o.hide_render=False;o.hide_viewport=False;o.hide_set(False);o['source_object_name']=a.name;o['source_basis']=Q['dining']['source'];o['coordination_status']='Provisional furnishing layout; no procurement'
 record.append({'object':o.name,'class':'rigid native source transfer','source':a.name})
# Furniture assemblies: actual editable rounded solid bodies, separate cushions/legs.
for q in Q['furniture']:
 c=child('R08 | '+q['name']+' - visual layout',sub(q['level'],'Cabinetry and fixtures'));x,y,X,Y=q['rect'];z=G['levels'][q['level']]['elev'][0];props={'source_basis':'CAD plan room-zone and footprint containment check; R08 placement record','coordination_status':q['status'],'geometry_class':'CONCEPTUAL FF&E STUDY - NOT SELECTED PRODUCT'}
 def b(n,r,a,d,m,bevel=0):return box(q['name']+' | '+n,r,z+a,z+d,c,m,bevel,props)
 if q['kind'] in ('sofa','chair'):
  w=X-x;dep=Y-y;arm=5 if q['kind']=='sofa' else 3.5;up=linen if q['level']=='P1_1F' else taupe
  b('recessed base',[x+2,y+2,X-2,Y-2],2,7,dark,1)
  b('upholstered frame',[x,y,X,Y],6,15,up,2.5)
  b('back',[x,y,X,y+7],14,33,up,2.5)
  b('left arm',[x,y+5,x+arm,Y],15,25,up,1.6);b('right arm',[X-arm,y+5,X,Y],15,25,up,1.6)
  count=3 if q['kind']=='sofa' else 1;ww=(w-2*arm)/count
  for i in range(count):
   a=x+arm+i*ww
   b('seat cushion %d'%(i+1),[a+.2,y+8,a+ww-.2,Y-.7],14,19.5,up,2)
   b('back cushion %d'%(i+1),[a+.45,y+5.7,a+ww-.45,y+10.7],19,31.5,up,2)
  if count>1:
   b('accent pillow left',[x+arm+1,y+10,x+arm+14,y+15],20,30,sand,2)
   b('accent pillow right',[X-arm-14,y+10,X-arm-1,y+15],20,30,sage,2)
 elif q['kind']=='table':
  b('recessed plinth',[x+6,y+3,X-6,Y-3],0,14,dark,.6)
  b('oak slab',[x,y,X,Y],14,16,wood,.8)
 elif q['kind']=='rug':b('woven rug',[x,y,X,Y],.06,.38,rugmat,.15)
 record.append({'assembly':q['name'],'class':'conceptual FF&E study','bounds_in':q['rect'],'level':q['level']})
# Bedding fits existing mattress bounds. Preserve all source furniture geometry.
bpy.context.view_layer.update()
def bounds(o):
 vs=[o.matrix_world@Vector(p) for p in o.bound_box]
 return [[min(v[i] for v in vs)/IN for i in range(3)],[max(v[i] for v in vs)/IN for i in range(3)]]
for n,head,accent in [('primary bed mattress','ymin',sand),('bed 1 bed mattress','ymax',taupe),('bed 2 bed mattress','xmax',sage),('bed 3 bed mattress','xmin',sand)]:
 o=next((o for o in S.objects if o.name.startswith('R06 | '+n)),None)
 if not o:continue
 (x,y,z),(X,Y,Z)=bounds(o);c=child('R08 | '+n+' - bedding design intent',sub('P1_2F','Cabinetry and fixtures'));props={'geometry_class':'DESIGN INTENT TEXTILES','source_basis':'Native mattress bounds, distinct coordinated neutral linens; not purchased products'}
 # Pillow zone at actual headboard side; coverlet wraps remaining top only.
 if head.startswith('y'):
  d=Y-y;yy=y if head=='ymin' else Y-17
  for j in range(2):
   w=(X-x-4)/2;a=x+2+j*w
   box(n+' | pillow '+str(j+1),[a+1,yy+1,a+w-1,yy+16],Z+.1,Z+4,c,cream,2,props)
  r=[x+.1,y+19 if head=='ymin' else y+.2,X-.1,Y-.2 if head=='ymin' else Y-19]
  foot=[x+.15,Y-22 if head=='ymin' else y+.15,X-.15,Y-.15 if head=='ymin' else y+22]
 else:
  xx=x if head=='xmin' else X-17
  for j in range(2):
   w=(Y-y-4)/2;a=y+2+j*w
   box(n+' | pillow '+str(j+1),[xx+1,a+1,xx+16,a+w-1],Z+.1,Z+4,c,cream,2,props)
  r=[x+19 if head=='xmin' else x+.2,y+.1,X-.2 if head=='xmin' else X-19,Y-.1]
  foot=[X-22 if head=='xmin' else x+.15,y+.15,X-.15 if head=='xmin' else x+22,Y-.15]
 box(n+' | duvet',r,Z+.08,Z+1.9,c,cream,.7,props);box(n+' | folded coverlet',foot,Z+2,Z+3.1,c,accent,.45,props)
 record.append({'assembly':n,'class':'mattress-bounded bedding design intent','mattress_bounds_in':[[x,y,z],[X,Y,Z]]})
# Source selected fittings. Reproduce stated reach/overall height and configuration only.
# Unknown handle radii and spout profiles are visual approximations, explicitly not manufacturer geometry.
for q in Q['fittings']:
 c=child('R08 | '+q['room']+' fitting '+str(q['index']+1),sub(q['level'],'Cabinetry and fixtures'));x=q['center'][0];y=q['wall_y'];n=q['normal'];z=G['levels'][q['level']]['elev'][0]+36+6;reach=q['reach'];h=q['height'];m={'GL':gold,'SL':steel,'BL':black}[q['finish']]
 pr={'geometry_class':'DIMENSION-BOUNDED BRIZO VISUAL PROXY - NOT MANUFACTURER CAD','scheduled_product_code':q['sku'],'source_basis':q['source'],'coordination_status':q['status'],'verified_reach_in':reach,'published_height_in':h}
 nm=q['room']+' | '+str(q['index']+1)
 tube(nm+' escutcheon',[(x,y+n*.05,z),(x,y+n*.28,z)],1.3,c,m,pr)
 # Stream centerline at published projection; rounded path not an installation specification.
 if q['config']=='three':
  pts=[(x,y+n*.28,z),(x,y+n*(reach-1),z),(x,y+n*reach,z-.5)]
 else:pts=[(x,y+n*.28,z),(x,y+n*(reach-.6),z),(x,y+n*reach,z-.4)]
 tube(nm+' spout silhouette',pts,.48,c,m,pr)
 if q['config']=='three':
  for sign in (-1,1):
   X=x+sign*q['centers']/2
   tube(nm+' control plate '+str(sign),[(X,y+n*.05,z),(X,y+n*.35,z)],1.15,c,m,pr)
   tube(nm+' control lever '+str(sign),[(X,y+n*.35,z),(X,y+n*1.05,z),(X+sign*1.8,y+n*1.05,z)],.28,c,m,pr)
 elif q['config']=='two':
  # Unknown center spacing; do not fabricate control placement. Control remains absent.
  pr['coordination_status']+=' Separate handle placement not established; handle withheld.'
 else:
  # Single-handle trim lever shown near inlet, illustrative only.
  tube(nm+' integral lever silhouette',[(x,y+n*.5,z+.3),(x+1.8,y+n*.5,z+.3)],.25,c,m,pr)
 record.append({'assembly':nm,'class':'visual fitting proxy','source':q['source'],'sku':q['sku'],'reach_in':reach})
if Q.get('kitchen_faucet'):
 q=Q['kitchen_faucet'];x,y=q['center'];z=100;c=child('R08 | Kitchen faucet study',sub('P1_1F','Cabinetry and fixtures'));pr={'geometry_class':'DIMENSION-BOUNDED BRIZO VISUAL PROXY - NOT MANUFACTURER CAD','scheduled_product_code':q['sku'],'source_basis':q['source'],'coordination_status':q['status']}
 tube('Kitchen faucet | base',[(x,y,z),(x,y,z+2)],1.1,c,gold,pr);tube('Kitchen faucet | upright',[(x,y,z+1),(x,y,z+15.5)],.55,c,gold,pr)
 tube('Kitchen faucet | articulating upper arm',[(x,y,z+15.5),(x,y+3.6,z+21.5),(x,y+7.125,z+16.5)],.43,c,gold,pr)
 tube('Kitchen faucet | outlet',[(x,y+7.125,z+16.5),(x,y+7.125,z+12.7)],.62,c,gold,pr)
 record.append({'assembly':'Kitchen faucet','class':'visual fitting proxy','sku':q['sku'],'source':q['source']})
# Additional useful dining camera; reframe living and recreation around layout. Render settings remain inspection quality.
cams=N['cameras'].copy()
def camera(k,n,p,t,lens):
 o=S.objects.get(cams.get(k,'')) if k in cams else None
 if not o:
  data=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,data);coll('07 |').objects.link(o)
 o.location=Vector(p)*IN;o.rotation_euler=(Vector(t)*IN-o.location).to_track_quat('-Z','Y').to_euler();o.data.lens=lens;o.data.clip_start=.015;o.data.clip_end=300;cams[k]=o.name
camera('05_Living','05 | Furnished living',(552,181,128),(674,117,93),23)
camera('09_LL_Rec','09 | Furnished recreation',(347,173,3),(442,116,-30),22)
camera('22_Dining','22 | Native dining assembly',(337,189,130),(240,116,95),24)
camera('23_KitchenFaucet','23 | Kitchen faucet reach study',(371,215,125),(287,269,107),25)
# Preserve inspection lighting; add soft localized fill in newly occupied spaces.
def light(n,p,t,e,size):
 data=bpy.data.lights.new(n,'AREA');data.energy=e;data.shape='DISK';data.size=size*IN;data.color=(1,.96,.91);o=bpy.data.objects.new(n,data);coll('07 |').objects.link(o);o.location=Vector(p)*IN;o.rotation_euler=(Vector(t)*IN-o.location).to_track_quat('-Z','Y').to_euler();o['purpose']='Visualization-only inspection lighting; no electrical layout approval'
light('R08 | Dining soft fill',(248,126,174),(248,126,85),85,55)
light('R08 | Living soft fill',(670,138,174),(670,138,82),80,65)
light('R08 | Recreation soft fill',(439,128,42),(439,128,-44),90,62)
S['revision']='BL-R08';S['inspection_cameras']=json.dumps(cams);S['scope']='Phase1 Nov25 CAD-derived architectural design-development visualization with original source geometry, verified Kohler OBJs, clearly labeled nominal TOTO and Brizo proxies and FF&E design studies. Not construction, engineering, installation, procurement or approved room layout.'
S.camera=S.objects[cams['01_Exterior']];S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.filepath='//inspection/'
T=bpy.data.texts.new('R08 | Asset classification and remaining holds')
holds=['TOTO CT426CFG RFA open request queued; no usable 3D family extraction. Nominal TOTO proxies only.','Bath 2 toilet alternate 1.375in translation: unapproved, rough-in and clearances unresolved.','A104 H3 threshold delta 3.0625in; access opening and approved elevation held.','A102 rear stair landing width/door/guard and structure held.','Primary shower drawn 62.868 x 42.06in vs 72 x 42in annotation; Sensori and body spray mounting, flow, drainage and backing held.','Bath 2 wall faucets and mirror conflict; no unsupported mounting. Bath 1 basin fit hold.','Fittings are only dimension-bounded visual studies, no exact CAD or installation dimensions.','FF&E and linens are visualization design intent, not approved items.','PL-R03 $17,832 trade estimate unchanged, no database writes.']
T.write(json.dumps({'changes':record,'holds':holds,'source_R07':N['sha256']},indent=2))
bpy.context.view_layer.update();bpy.ops.file.pack_all();dest=O/'Cullom_Phase1_Refined_R08.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
R={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R07_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'changes':record,'cameras':cams,'remaining_holds':holds}
(O/'R08_refinement_receipt.json').write_text(json.dumps(R,indent=2));print('R08 SAVED',dest.stat().st_size,R['sha256'],len(record),flush=True)

