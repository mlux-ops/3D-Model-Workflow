import bpy,pathlib,json,math,hashlib,collections,numpy as np
from mathutils import Vector,Matrix
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R06';N=json.loads((P/'delivery_R05'/'R05_refinement_receipt.json').read_text());G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text());Q=json.loads((O/'placement_studies.json').read_text())
S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']];IN=.0254
S.name='01 | Phase1 Nov25 - R06 presentation study';bpy.context.window.scene=L
V=bpy.context.view_layer;V.update()
source_matrices={o.name:o.matrix_world.copy() for r in Q['furniture'] for name in r['objects'] for o in [L.objects[name]]}
bpy.context.window.scene=S;V=bpy.context.view_layer;V.update()
def coll(prefix):return next(c for c in S.collection.children if c.name.startswith(prefix))
def sub(k,prefix):return next(c for c in S.collection.children if c.name.startswith({'P1_LL':'01 |','P1_1F':'02 |','P1_2F':'03 |','P1_RF':'04 |'}[k])).children.get(prefix+' | '+k)
def child(name,parent):
 c=bpy.data.collections.new(name);parent.children.link(c);return c
def mat(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
porc=mat('R04 | Kohler white vitreous');metal=mat('R04 | Blackened');glass=mat('R04 | Clear glazing');white=mat('R04 | PT-01');wood=mat('R04 | Millwork walnut');mirror=mat('R04 | Neutral reflective');ext=mat('R04 | FC warm')
records=[];camrec=N['cameras'].copy()
# Carry old geometry without rescaling. Shared mesh data and original identifiers retained.
for r in Q['furniture']:
 c=child('R06 | '+r['room']+' - rigid source study',sub('P1_1F' if 'Kitchen' in r['room'] else 'P1_2F','Cabinetry and fixtures'))
 T=Matrix.Translation(Vector(r['translation_in'])*IN)
 for name in r['objects']:
  src=L.objects[name];ob=src.copy();ob.data=src.data;ob.parent=None;ob.name='R06 | '+src.name;c.objects.link(ob);ob.matrix_world=T@source_matrices[name]
  ob.hide_render=False;ob.hide_viewport=False;ob.hide_set(False)
  ob['source_basis']=r['source'];ob['source_object_name']=src.name;ob['coordination_status']='Rigid legacy mesh transfer; design study only. No new procurement or fabrication approval.'
  records.append({'type':'rigid source transfer','object':ob.name,'source_object':src.name,'translation_in':r['translation_in'],'source_basis':r['source']})
# Dimensioned toilet visualization proxies. No native family geometry claim.
# Generate smooth lofted shells with exact nominal outside dimensions from manufacturer orthographic drawings.
# Intermediate contours are explicitly illustrative, not manufacturer CAD.
proxy_collection={}
def mesh(name,verts,faces,c,ma,props):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 ob=bpy.data.objects.new(name,me);c.objects.link(ob);me.materials.append(ma)
 for k,v in props.items():ob[k]=v
 return ob
def rounded_rect_points(w,l,cy,p=2.5,n=96):
 pts=[]
 for i in range(n):
  a=math.tau*i/n;co=math.cos(a);si=math.sin(a)
  pts.append((w/2*math.copysign(abs(co)**(2/p),co),cy+l/2*math.copysign(abs(si)**(2/p),si)))
 return pts
def bowl(name,c,kind):
 # Each ring has an independent x width, y depth/center, z height.
 # AP 15x21.25 with pictured 16.125 rim, 4.75 underside; Aquia 15.5x27.5625, 16.125 rim.
 if kind=='AP':
  W=15;D=21.25;Z=16.125;spec='TOTO SS-01515 v06 p2, CT426CFG 15 x 21-1/4 in, illustrated 16-1/8in rim; installation range 15-19in, carrier held'
  rings=[(9.8,15.9,7.95,4.75,2.7),(12.4,18.8,9.4,8.5,2.9),(15,D,D/2,15.6,2.5),(14.9,D-.1,D/2,Z,2.5),(10.9,15.0,12.3,Z-.05,2.3),(9.3,12.7,12.4,12.6,2.1),(5.5,6.7,11.7,9.9,2.0)]
 else:
  W=15.5;D=27.5625;Z=16.125;spec='TOTO SS-02061 v02 p2, CST446CEMFGN 15-1/2 x 27-9/16in, 16-1/8in rim, 30-1/4in tank top, 3/4in wall gap'
  rings=[(9.8,19,12.1,0,2.8),(10.3,20,12.1,4,2.8),(12.2,23.0,13.7,9.2,2.7),(W,24.4,15.3625,15.6,2.3),(W-.1,24.3,15.4125,Z,2.3),(11.2,16.6,16.8,Z-.05,2.15),(9.1,13.5,16.7,12.7,2.1),(5.4,6.7,16.4,10.1,2.0)]
 verts=[];faces=[];n=96
 for w,l,cy,z,p in rings:verts.extend([(x*IN,y*IN,z*IN) for x,y in rounded_rect_points(w,l,cy,p,n)])
 faces.append(tuple(reversed(range(n))))
 for j in range(len(rings)-1):
  for i in range(n):
   f=(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i);faces.append(f)
 faces.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
 ob=mesh(name,verts,faces,c,porc,{'geometry_class':'DIMENSIONED VISUAL PROXY - NOT MANUFACTURER CAD','nominal_spec':spec,'coordination_status':'Only nominal plan envelope checked. Mounting, seat, clearances, carrier, rough-in and installation not released.'})
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 # Seat rim is represented by shell opening; no separate guessed exact seat.
 return ob
def cubemesh(name,b,c,ma,props):
 x,y,z,X,Y,Z=b;v=[(a*IN,b*IN,c*IN) for a,b,c in [(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return mesh(name,v,f,c,ma,props)
def place_proxy(w):
 k=w['level'];c=child('R06 | '+w['name']+' - dimensional proxy',sub(k,'Cabinetry and fixtures'))
 x,y=w['anchor'];z=G['levels'][k]['elev'][0];a=math.radians(w['angle']);gap=.0625 if w['kind']=='AP' else .75
 M=Matrix.Translation(Vector((x,y,z))*IN)@Matrix.Rotation(a,4,'Z')@Matrix.Translation(Vector((0,gap,0))*IN)
 ob=bowl('R06 | '+w['name']+' '+w['kind']+' proxy',c,w['kind']);ob.matrix_world=M
 ob['scheduled_product_code']='CT426CFG#01' if w['kind']=='AP' else 'CST446CEMFGN#01'
 ob['fit_study_source']='R05 CAD plan overlap + exact manufacturer nominal dimensions. Unverified installation.'
 oo=[ob]
 if w['kind']=='Aquia':
  t=cubemesh('R06 | '+w['name']+' Aquia tank proxy',[-7.75,0,16.125,7.75,6.375,30.25],c,porc,{'geometry_class':'DIMENSIONED VISUAL PROXY - NOT MANUFACTURER CAD','scheduled_product_code':'ST446EMNA#01','nominal_spec':'SS-02061 v02 p2 15-1/2in width, 6-3/8in tank depth, 30-1/4in overall height'})
  t.matrix_world=M;be=t.modifiers.new('Illustrative softened edges','BEVEL');be.width=.22*IN;be.segments=3;t.modifiers.new('Weighted normals','WEIGHTED_NORMAL');oo.append(t)
 for ob in oo:records.append({'type':'nominal manufacturer dimension proxy','object':ob.name,'room':w['name'],'source':ob.get('nominal_spec'),'sku':ob.get('scheduled_product_code'),'fit_study':w})
for w in Q['wc']:
 if w['fit_with_wall_gap']:place_proxy(w)
# The new A102 opening is directly bounded by 1C7/1D2. Carry the earlier main entry
# vertical design dimension (8.67ft) without pretending a released pivot assembly.
# Keep the diagrammatic frame/leaf distinct and expose its source/height hold.
c=child('R06 | Entry 102 - schematic assembly study',sub('P1_1F','Walls and openings'))
x0,x1=401.917,457.402;y0,y1=52.125,55.157;z0=57.125;z1=z0+104.04
props={'source_basis':'A102 opening jamb edges 1C7-1D2 and pivot leaf line 37A; vertical 104.04in inherited from Nov22 Door glass SU7304625','coordination_status':'Schematic entry assembly; exact pivot product, jamb profile, glass and elevation held; no fabrication approval.'}
# Full opening width is source geometry. Frame profile nominal visual only.
for label,b in [('left jamb',[x0,y0,z0,x0+1.5,y1,z1]),('right jamb',[x1-1.5,y0,z0,x1,y1,z1]),('head',[x0+1.5,y0,z1-1.5,x1-1.5,y1,z1])]:
 ob=cubemesh('R06 | Entry102 '+label,b,c,metal,props);records.append({'type':'entry schematic study','object':ob.name})
ob=cubemesh('R06 | Entry102 glazed pivot envelope',[x0+1.5,(y0+y1)/2-.375,z0,x1-1.5,(y0+y1)/2+.375,z1-1.5],c,glass,props)
records.append({'type':'entry schematic study','object':ob.name})
# Actual primary vanity image shows a low camera, not absent geometry. Reframe for room overview.
def camera(key,name,pos,target,lens):
 ob=S.objects.get(camrec.get(key,'')) if key in camrec else None
 if not ob:
  ca=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,ca);coll('07 |').objects.link(ob)
 ob.location=Vector(pos)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.lens=lens;ob.data.clip_start=.015;ob.data.clip_end=300
 camrec[key]=ob.name;return ob
camera('03_Kitchen','03 | Kitchen',(390,185,129),(283,299,118),22)
camera('13_PrimaryBedroom','13 | Primary bedroom',(313,172,252),(245,98,219),23)
camera('14_Powder','14 | Powder',(576,301,123),(574,253,116),16)
camera('15_PrimaryVanity','15 | Primary vanity',(244,255,248),(244,210,233),18)
camera('16_PrimaryWC','16 | Primary WC nominal proxy',(278,293,251),(278,330,211),17)
camera('17_Bedroom1','17 | Bedroom 1',(614,192,252),(665,306,222),23)
camera('18_Bedroom2','18 | Bedroom 2',(592,161,252),(685,115,220),23)
camera('19_Bedroom3','19 | Bedroom 3',(436,178,252),(380,120,220),22)
# Strengthen neutral modeling light for a clearer presentation; still not electrical fixture layout.
sun=next((o for o in coll('07 |').objects if o.type=='LIGHT' and o.data.type=='SUN'),None)
if sun:
 sun.rotation_euler=Vector((1,1,-2)).to_track_quat('-Z','Y').to_euler();sun.data.energy=2.8;sun.data.angle=math.radians(9)
S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.32
try:S.view_settings.look='AgX - Medium High Contrast'
except:pass
def light(name,loc,target,power,size):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size*IN;l.shape='DISK';l.color=(1,.96,.91);o=bpy.data.objects.new(name,l);coll('07 |').objects.link(o);o.location=Vector(loc)*IN;o.rotation_euler=(Vector(target)*IN-o.location).to_track_quat('-Z','Y').to_euler();o['purpose']='Temporary inspection lighting'
light('R06 | Bedroom1 fill',(667,270,294),(667,290,200),120,55)
light('R06 | Bedroom2 fill',(662,112,294),(682,110,200),125,55)
light('R06 | Bedroom3 fill',(389,126,294),(379,126,200),115,50)
light('R06 | WC fill',(278,315,294),(278,330,201),48,15)
# Record model authority. Do not change legacy scene, PL-R03 selections or pricing.
S['revision']='BL-R06';S['inspection_cameras']=json.dumps(camrec);S.camera=S.objects[camrec['01_Exterior']]
S['scope']='Nov25 CAD-derived Phase1 design-development visualization. Exact Kohler OBJ assets; TOTO dimensioned visual proxies only; legacy furniture study; not released installation/permit model.'
T=bpy.data.texts.new('R06 | Presentation study and asset classification');T.write(json.dumps({'changes':records,'remaining_holds':N['source_holds'],'TOTO':'Native manufacturer RFA recovered; family.open original UUID b00581fe-e4b2-4238-b1f8-1564089aa5e7 remained queued. No 3D manufacturer mesh extracted. Explicit dimensional proxies only. Bath2 partition collision held, LL WC location not established.','entry':'A102 plan and older source door height; elevation and pivot details held.','PL-R03':'No database writes, 104-row prior verified readback, $17,832 Brizo estimate.'},indent=2))
S.cycles.samples=48;S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.filepath='//inspection/'
bpy.context.view_layer.update();bpy.ops.file.pack_all()
dest=O/'Cullom_Phase1_Refined_R06.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
receipt={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R05_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'changes':records,'cameras':camrec,'remaining_holds':N['source_holds']}
(O/'R06_refinement_receipt.json').write_text(json.dumps(receipt,indent=2));print('R06 SAVED',dest.stat().st_size,receipt['sha256'],len(records),flush=True)

