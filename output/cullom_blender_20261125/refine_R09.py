import bpy, math, pathlib, json, hashlib, collections, bmesh
from mathutils import Vector,Matrix
P=pathlib.Path(__file__).resolve().parent
O=P/'delivery_R09';O.mkdir(exist_ok=True)
N=json.loads((P/'delivery_R08'/'R08_refinement_receipt.json').read_text())
assert hashlib.sha256((P/'delivery_R08'/N['file']).read_bytes()).hexdigest()==N['sha256']
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text())
Q=json.loads((P/'delivery_R07'/'R07_geometry.json').read_text())
S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']]
bpy.context.window.scene=S;S.name='01 | Phase1 Nov25 - R09 coordinated design study';bpy.context.view_layer.update()
IN=.0254;changes=[]
def coll(p):return next(c for c in S.collection.children if c.name.startswith(p))
def sub(k,p):return next(c for c in S.collection.children if c.name.startswith(k)).children.get(p)
def child(n,p):
 c=bpy.data.collections.new(n);p.children.link(c);return c
gold=next(m for m in bpy.data.materials if m.name.startswith('R07 | Brizo Luxe Gold'))
black=next(m for m in bpy.data.materials if m.name.startswith('R08 | Matte black'))
def mat(n,c,r=.4,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal;return m
rubber=mat('R09 | dark spray nozzle visualization',(.055,.047,.037),.65)
# Mesh helper: cylinders are generated in real-world units along the indicated endpoints.
def cyl(n,a,b,d,c,ma,sku,source,hold,segments=64):
 A=Vector(a)*IN;B=Vector(b)*IN;v=B-A
 bpy.ops.mesh.primitive_cylinder_add(vertices=segments,radius=d/2*IN,depth=v.length,end_fill_type='NGON',location=(A+B)/2)
 ob=bpy.context.object;ob.name=n;ob.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 for co in list(ob.users_collection):co.objects.unlink(ob)
 c.objects.link(ob);ob.data.materials.append(ma)
 for po in ob.data.polygons:po.use_smooth=len(po.vertices)==4
 ob['geometry_class']='DIMENSION-BOUNDED VISUAL STUDY - NOT MANUFACTURER CAD'
 ob['scheduled_product_code']=sku;ob['source_basis']=source;ob['coordination_status']=hold
 return ob
def hose(n,pts,d,c,ma,sku,source,hold):
 # Smooth continuous curve converted to editable mesh with UVs.
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=16;cu.bevel_depth=d/2*IN;cu.bevel_resolution=4
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for p,q in zip(sp.bezier_points,pts):p.co=Vector(q)*IN;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
 ob=bpy.data.objects.new(n,cu);c.objects.link(ob);bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
 bpy.ops.object.convert(target='MESH');ob=bpy.context.object;ob.data.materials.append(ma)
 if not ob.data.uv_layers:ob.data.uv_layers.new(name='R09 hose UV')
 ob['geometry_class']='VISUAL HOSE DRAPE - NOT MANUFACTURER CAD';ob['scheduled_product_code']=sku;ob['source_basis']=source;ob['coordination_status']=hold
 return ob
# Source-bound bathroom mirror/faucet overlap correction: nominal visual height only.
for c in list(S.collection.children_recursive):
 if not(c.name.startswith('R08 | ') and ' fitting ' in c.name):continue
 moved=[]
 for ob in c.objects:
  if ob.type=='MESH' and ob.get('scheduled_product_code'):
   ob.matrix_world=Matrix.Translation(Vector((0,0,-1.5*IN)))@ob.matrix_world
   ob['coordination_status']=str(ob.get('coordination_status',''))+' R09 visual centerline lowered 1.5in to avoid mirror overlap; mounting remains held.'
   moved.append(ob.name)
 if moved:changes.append({'class':'visual mounting study','collection':c.name,'delta_z_in':-1.5,'objects':moved})
# Primary shower: exact drawn CAD shower, 62.868 x 42.06 in, 190in finish floor.
# Use verified product dimensions; all mounting coordinates are PROPOSED visual design intent.
c=child('R09 | C.02 Sensori - provisional visible layout NOT released',sub('03 |','Cabinetry and fixtures | P1_2F'))
hold='Proposed visible layout only, no approved outlet or valve heights, no installation fit. A103 drawn 62.868x42.06 versus 72x42 note; backing, ceiling, rough-in, sequencing, flow, drainage and waterproofing held.'
y=340.90;floor=190;ceil=G['roof']['elev']['ceiling'];x=(196.17+259.038)/2;cy=(298.9+340.96)/2
sp1='Brizo BSP-B-81392 Rev B, 11.75in diameter and 2.375in overall; 1.75gpm. https://www.afsupply.com/pub/media/catalog/product/matridtech/delta/spec/DEL81392PN-brizo-specsheet.pdf'
sp2='Brizo RP48986GL nominal 10in ceiling arm; BSP-B-RP48985 Rev E, 2.375in flange. https://www.brizo.com/bath/product/RP48986GL'
# Head assembly modeled by outer envelope; thickness of face and fitting silhouette illustrative.
top=ceil-10
cyl('R09 | Raincan ceiling flange',(x,cy,ceil-.13),(x,cy,ceil),2.375,c,gold,'RP48986GL',sp2,hold)
cyl('R09 | 10in ceiling arm',(x,cy,top),(x,cy,ceil),.72,c,gold,'RP48986GL',sp2,hold)
cyl('R09 | Raincan upper connector',(x,cy,top-1.90),(x,cy,top),1.25,c,gold,'81392-GL',sp1,hold)
cyl('R09 | Raincan 11.75in face',(x,cy,top-2.375),(x,cy,top-1.90),11.75,c,gold,'81392-GL',sp1,hold)
# Illustrative nozzle dots, not an assertion of exact manufacturer pattern.
for rr,num in [(1.5,8),(3,16),(4.6,24)]:
 for j in range(num):
  a=2*math.pi*j/num;X=x+rr*math.cos(a);Y=cy+rr*math.sin(a)
  cyl('R09 | Raincan nozzle study',(X,Y,top-2.39),(X,Y,top-2.375),.12,c,rubber,'81392-GL',sp1,hold+' Illustrative nozzle array.',12)
# Thermostatic temperature trim and lever: distinct from three volume-control branches.
s='Brizo BSP-B-T66T075-LHP Rev B: 7.5in plate, separate HL6675 lever. https://media.brizo.com/SpecSheet/BSP-B-T66T075-LHP%20Rev%20B.pdf'
z=floor+48
cyl('R09 | Sensori temperature plate',(210,y,z),(210,y-.28,z),7.5,c,gold,'T66T075-GLLHP',s,hold)
cyl('R09 | Sensori temperature hub',(210,y-.28,z),(210,y-2.125,z),2.25,c,gold,'T66T075-GLLHP',s,hold)
cyl('R09 | HL6675 lever silhouette',(210,y-2.125,z),(214,y-2.125,z),.78,c,gold,'HL6675-GL',s,hold)
s='Brizo BSP-B-T66675 Rev H: 2-5/32in plate, 3-7/8in projection, 2.5in lever from center. https://media.brizo.com/SpecSheet/BSP-B-T66675%20Rev%20H.pdf'
for i,X in enumerate([222,232,242]):
 zone=['Rain','Hand','Paired body sprays'][i]
 cyl('R09 | Volume '+zone+' plate',(X,y,z),(X,y-.25,z),2.15625,c,gold,'T66675-GL',s,hold)
 cyl('R09 | Volume '+zone+' hub',(X,y-.25,z),(X,y-3.875,z),1.30,c,gold,'T66675-GL',s,hold)
 cyl('R09 | Volume '+zone+' lever',(X,y-3.45,z),(X+2.5,y-3.45,z),.48,c,gold,'T66675-GL',s,hold)
# Flush body-spray pair on solid east partition (actual coordinate is design study only).
s='Brizo T84613-GL product page: 3.5in outside dia, flush-mount, paired SH84101-GL and R84100. https://www.brizo.com/bath/product/T84613-GL'
for i,H in enumerate([32,48]):
 Z=floor+H
 cyl('R09 | Body spray '+str(i+1)+' flush trim',(258.98,320,Z),(258.82,320,Z),3.5,c,gold,'T84613-GL',s,hold)
 cyl('R09 | Body spray '+str(i+1)+' face silhouette',(258.82,320,Z),(258.78,320,Z),1.75,c,rubber,'SH84101-GL',s,hold+' Internal face proportions illustrative.')
# Handshower per dimensional orthographic drawing.
s='Brizo BSP-B-88875 Rev E: 9in wand, 2.75in wall plates, 3.875in holder projection, 2.5in elbow projection, 60-82in stretchable hose. https://media.brizo.com/SpecSheet/BSP-B-88875%20Rev%20E.pdf'
X=251;Z=floor+62
cyl('R09 | Handshower bracket plate',(X,y,Z),(X,y-.24,Z),2.75,c,gold,'88875-GL',s,hold)
cyl('R09 | Handshower bracket',(X,y-.24,Z),(X,y-3.875,Z),1.15,c,gold,'88875-GL',s,hold)
cyl('R09 | Handshower 9in wand',(X,y-3.875,Z-3),(X,y-3.875,Z+6),1.0,c,gold,'88875-GL',s,hold)
cyl('R09 | Handshower supply flange',(X-4,y,floor+65),(X-4,y-.25,floor+65),2.75,c,gold,'88875-GL',s,hold)
cyl('R09 | Handshower elbow silhouette',(X-4,y-.25,floor+65),(X-4,y-2.5,floor+65),.95,c,gold,'88875-GL',s,hold)
hose('R09 | Handshower hose drape',[(X-4,y-2.5,floor+64),(X-4,y-2.6,floor+44),(X-2,y-3.1,floor+34),(X,y-3.875,floor+44),(X,y-3.875,Z-3)],.42,c,gold,'88875-GL',s,hold+' Hose drape illustrative.')
changes.append({'class':'source-dimensional visible fixture study','collection':c.name,'shower_plan_in':Q['shower']['actual_size'],'components':{'temperature':'T66T075-GLLHP + HL6675-GL','volume':'3 x T66675-GL','rain':'81392-GL and RP48986GL','body':'2 x T84613-GL + SH84101-GL','hand':'88875-GL'},'hold':hold})
# Bath 2 option is kept hidden and editable. Exact tested anchor and original 90deg orientation.
root=child('R09 | Coordination options - NOT APPROVED',S.collection);root.hide_render=True;root.hide_viewport=True
wc=child('Bath2 WC | 1.375in nominal shift - unapproved',root)
for n in ['R06 | Bath 1 WC Aquia proxy','R06 | Bath 1 WC Aquia tank proxy']:
 a=S.objects.get(n)
 if not a:continue
 o=a.copy();o.data=a.data;wc.objects.link(o);o.parent=None;o.name='R09 | Bath2 alternate | '+a.name
 X,Y=Q['wc_bath2']['minimum_shift'][1:];o.matrix_world=Matrix.Translation(Vector((X,Y,190))*IN)@Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Translation(Vector((0,.75*IN,0)))
 o.hide_render=True;o['geometry_class']='DIMENSIONED TOTO PROXY - UNAPPROVED ALTERNATE';o['coordination_status']='R07 nominal plan fit only. No actual flange, carrier, door or clearance approval.'
changes.append({'class':'hidden Bath2 alternate','anchor_in':Q['wc_bath2']['minimum_shift'][1:],'objects':len(wc.objects),'hold':Q['wc_bath2']['status']})
# Studio daylight gradient. Keep original world as diffuse illumination to avoid unwanted lighting shift.
S.world=S.world.copy();S.world.name='R09 | Neutral daylight studio backdrop - no site claim';S.world.use_nodes=True
nt=S.world.node_tree;ns=nt.nodes;ls=nt.links
out=next(n for n in ns if n.type=='OUTPUT_WORLD');sock=out.inputs['Surface'];old=sock.links[0].from_socket
tc=ns.new('ShaderNodeTexCoord');sep=ns.new('ShaderNodeSeparateXYZ');ls.new(tc.outputs['Normal'],sep.inputs[0])
ramp=ns.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.65,.69,.73,1);ramp.color_ramp.elements[1].color=(.30,.42,.57,1);ls.new(sep.outputs['Z'],ramp.inputs['Fac'])
bg=ns.new('ShaderNodeBackground');bg.inputs['Strength'].default_value=.7;ls.new(ramp.outputs['Color'],bg.inputs['Color'])
lp=ns.new('ShaderNodeLightPath');mix=ns.new('ShaderNodeMixShader');ls.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);ls.new(old,mix.inputs[1]);ls.new(bg.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],sock)
changes.append({'class':'presentation','change':'studio gradient background, not geographic site geometry'})
# Reframe tight shower view from inside glass, toward north wall, with ceiling head visible.
cams=N['cameras'].copy()
def camera(k,p,t,lens):
 ob=S.objects[cams[k]];ob.location=Vector(p)*IN;ob.rotation_euler=(Vector(t)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.lens=lens;ob.data.clip_start=.015
camera('21_PrimaryShower',(208,303,246),(235,339,250),16)
camera('15_PrimaryVanity',(248,260,251),(251,211,236),19)
# Balance blown highlights and retain actual inspection-only lighting.
S.view_settings.exposure=-.35
for ob in coll('07 |').objects:
 if ob.type=='LIGHT' and ob.data.type=='AREA':ob.data.energy*=.85
S.cycles.samples=64;S.cycles.use_denoising=True
S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100
S['revision']='BL-R09';S['inspection_cameras']=json.dumps(cams);S.camera=S.objects[cams['01_Exterior']]
S['scope']='Nov25 CAD-derived Phase1 visualization; exact Kohler OBJ, nominal TOTO and Brizo dimensioned visual studies. Provisional fixture positions not released. Legacy source preserved.'
holds=N['remaining_holds'].copy()+[hold,'R09 Bath2 alternate is hidden, not installed. Roof threshold 3.0625in, rear landing and guards held. TOTO RFA extraction blocked; no exact mesh claim.']
T=bpy.data.texts.new('R09 | Revision and coordination register');T.write(json.dumps({'changes':changes,'holds':holds,'source_R08':N['sha256'],'PL-R03':'104 verified rows, $17,832 Brizo estimate, no writes'},indent=2))
# Recalculate normals on NEW proxy mesh objects only; never alter shared legacy mesh data.
for ob in c.objects:
 if ob.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
bpy.context.view_layer.update();bpy.ops.file.pack_all();S.render.filepath='//inspection/'
dest=O/'Cullom_Phase1_Refined_R09.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
R={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R08_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'changes':changes,'cameras':cams,'remaining_holds':holds}
(O/'R09_refinement_receipt.json').write_text(json.dumps(R,indent=2))
print('R09 SAVED',dest.stat().st_size,R['sha256'],len(changes),flush=True)

