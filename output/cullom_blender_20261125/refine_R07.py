import bpy,bmesh,math,pathlib,json,hashlib,numpy as np
from mathutils import Vector,Matrix
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R07';Q=json.loads((O/'R07_geometry.json').read_text());N=json.loads((P/'delivery_R06'/'R06_refinement_receipt.json').read_text());G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text());IN=.0254
S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']];bpy.context.window.scene=S;S.name='01 | Phase1 Nov25 - R07 coordinated studies';bpy.context.view_layer.update()
def coll(p):return next(c for c in S.collection.children if c.name.startswith(p))
def sub(k,p):return next(c for c in S.collection.children if c.name.startswith({'P1_LL':'01 |','P1_1F':'02 |','P1_2F':'03 |','P1_RF':'04 |'}[k])).children.get(p+' | '+k)
def child(name,parent):
 c=bpy.data.collections.new(name);parent.children.link(c);return c
def mat(p):
 m=next((m for m in bpy.data.materials if m.name.startswith(p)),None)
 if m:return m
 if p=='R04 | Brizo Luxe Gold':
  m=bpy.data.materials.new('R07 | Brizo Luxe Gold - finish visualization');m.use_nodes=True
  m.diffuse_color=(.485,.2705,.0648,1)
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=.27;bs.inputs['Metallic'].default_value=.83
  m['basis']='Original R04 gold visualization basis; no manufacturer color sample claim'
  return m
 raise ValueError('Required material absent: '+p)
white=mat('R04 | PT-01');ceil=mat('R04 | PT-02');oak=mat('R04 | White oak');cab=mat('R04 | Millwork oak');stone=mat('R04 | Taj Mahal');tile=mat('R04 | ID porcelain');metal=mat('R04 | Blackened');glass=mat('R04 | Clear glazing');reflect=mat('R04 | Neutral reflective');con=mat('R04 | Concrete');ext=mat('R04 | FC warm');brass=mat('R04 | Brizo Luxe Gold');walnut=mat('R04 | Millwork walnut')
changes=[];camrec=N['cameras'].copy()
def newmat(name,color,rough=.4,metallic=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metallic;return m
quartz=newmat('R07 | ST-02 neutral white quartz - design basis, SKU TBD',(.83,.81,.77),.25)
nickel=newmat('R07 | Luxe Nickel finish visualization',(.55,.53,.5),.29,.82)
steel=newmat('R07 | Luxe Steel finish visualization',(.34,.37,.39),.28,.82)
def uvfill(me):
 uv=me.uv_layers.new(name='R04 source scale')
 for f in me.polygons:
  sc=me.materials[f.material_index].get('source_uv_scale_per_in',[.025,.025]);n=f.normal
  for i in f.loop_indices:
   x,y,z=me.vertices[me.loops[i].vertex_index].co/IN;u,v=(x,y) if abs(n.z)>.6 else (y,z) if abs(n.x)>.6 else (x,z);uv.data[i].uv=(u*sc[0],v*sc[1])
def mesh(name,v,f,c,mats,mi=None,basis='',hold=''):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=bpy.data.objects.new(name,me);c.objects.link(ob)
 for ma in mats:me.materials.append(ma)
 if mi is not None:
  for po,i in zip(me.polygons,mi):po.material_index=i
 uvfill(me);ob['source_basis']=basis
 if hold:ob['coordination_status']=hold
 return ob
def rect(r):
 a,b,c,d=r;return [{'outer':[(a,b),(c,b),(c,d),(a,d)],'holes':[],'triangles':[[(a,b),(c,b),(c,d)],[(a,b),(c,d),(a,d)]]}]
def prism(name,parts,z0,z1,c,top,side=None,bottom=None,basis='',hold='',slab=False):
 mats=list(dict.fromkeys([top,side or top,bottom or side or top,ext]));vs=[];fs=[];mi=[];mp={}
 def ix(x,y,z):
  p=tuple(round(v,7) for v in (x,y,z))
  if p not in mp:mp[p]=len(vs);vs.append(tuple(v*IN for v in p))
  return mp[p]
 for p in parts:
  for t in p['triangles']:
   a,b,d=t;cr=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
   if abs(cr)<1e-9:continue
   if cr<0:t=[a,d,b]
   fs.append(tuple(ix(x,y,z1) for x,y in t));mi.append(mats.index(top))
   fs.append(tuple(ix(x,y,z0) for x,y in reversed(t)));mi.append(mats.index(bottom or side or top))
  for j,r in enumerate([p['outer']]+p['holes']):
   area=sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))
   if (area>0)!=(j==0):r=list(reversed(r))
   for a,b in zip(r,r[1:]+r[:1]):
    f=(ix(*a,z0),ix(*b,z0),ix(*b,z1),ix(*a,z1))
    if len(set(f))!=4:continue
    ma=side or top
    if slab:
     x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
     def dist(a,b):
      dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/max(dx*dx+dy*dy,1e-10)));return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
     ring=G['body'][0]['outer']
     if min(dist(a,b) for a,b in zip(ring,ring[1:]+ring[:1]))<.03:ma=ext
    fs.append(f);mi.append(mats.index(ma))
 return mesh(name,vs,fs,c,mats,mi,basis,hold)
def box(name,r,z0,z1,c,ma,basis='',hold=''):
 if r[2]-r[0]<.0001 or r[3]-r[1]<.0001 or z1-z0<.0001:return
 return prism(name,rect(r),z0,z1,c,ma,basis=basis,hold=hold)
def bounds(ob):
 v=np.empty(len(ob.data.vertices)*3,dtype=np.float64);ob.data.vertices.foreach_get('co',v);M=np.array(ob.matrix_world);p=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])/IN
 return p.min(0),p.max(0)
# Replace the first-floor slab mesh, retaining original object identity, material UVs and underside.
# The actual A102 stair run occupied 24.442 SF of the old slab, a demonstrable circulation obstruction.
R=Q['rear'];old=S.objects['P1_1F | finished slab and underside'];ob=prism('R07 | source-derived replacement slab mesh',R['floor'],45,64,sub('P1_1F','Slabs and finishes'),oak,con,ceil,R['source'],'Stair opening structural framing and headroom held',True)
old.data=ob.data;bpy.data.objects.remove(ob,do_unlink=True);old['source_basis']=R['source'];old['coordination_status']='Exact plan stair run removed; structure and landing hold'
r=R['rect'];c=child('R07 | Rear stair A102 - 9R grade flight',coll('05 |'));rise=R['rise_in']
for i in range(8):
 x=r[0]+11*i;z=64-rise*(i+1)
 box('R07 | Rear stair tread %02d'%(i+1),[x,r[1],x+11,r[3]],z-1.5,z,c,oak,R['source'],'Equal-rise diagram; structure and nosing held')
 box('R07 | Rear stair riser %02d'%(i+1),[x,r[1],x+.5,r[3]],z,z+rise,c,white,R['source'],'Riser face schematic, not construction')
# Last riser to grade at the source run end, no unsupported exterior grade changes.
box('R07 | Rear stair last riser',[r[2]-.5,r[1],r[2],r[3]],0,rise,c,white,R['source'],'Grade landing and door operation held')
# Side guard visual strip on exposed stair edge. Source requires guards/handrails, actual geometry pending.
for i in range(8):
 x=r[0]+11*i;z=64-rise*(i+1)
 box('R07 | Rear stair guard study %02d'%(i+1),[x,r[1],x+11,r[1]+.38],z,z+36,c,glass,'A102 D0C requires guards; 36in nominal visualization','Not approved guard engineering; stair opening, landing and attachments held')
changes.append({'type':'rear stair and opening','cut_area_sqft':R['floor_overlap_sq_in']/144,'run_in':[88,39.996],'risers':9,'riser_in':rise,'top_landing_hold':'C64/D00: 36in nominal versus 40in; drawn partition to run 31.744in. No wall moved.'})
# Primary shower from exact glass linework. Existing wet floor stays level; source calls for recessed/sloped substrate, still held.
sh=Q['shower'];c=sub('P1_2F','Cabinetry and fixtures');box('R07 | Primary frameless glass plan witness',sh['glass_bounds'],190,271,c,glass,sh['source'],'Source 62.868x42.06 drawn envelope vs 72x42 annotation; height inherited from old model; glass sizing, backing, pan and drain not released')
# Full-height TW-01 shower wall finish study on verified three walls, internal cladding less than 1/16in visual thickness.
# Avoid changing the architectural opening or structural thickness.
x,y,X,Y=sh['plan_bounds'];wall_finish=tile.copy();wall_finish.name='R07 | TW-01 Boundless Avorio basis - texture reference, not exact sample';wall_finish['source_uv_scale_per_in']=(1/24,1/48)
for label,rr in [('south wall',[x+.01,y,x+.05,Y]),('WC partition',[X-.05,y,X-.01,Y]),('west exterior wall',[x,Y-.05,X,Y-.01])]:
 box('R07 | Primary shower '+label+' tile finish',rr,190.04,298.625,c,wall_finish,'TW-01, full-height 24x48 basis; source plan limits','Tile layout, waterproofing, source dimensional conflict and rough-in held')
changes.append({'type':'primary shower source glass and wall finish','actual_plan_in':sh['actual_size'],'glass_in':sh['glass_length'],'height_in':81,'hold':'72x42 annotation conflict, no fixture mounting or drain invented'})
# Correct powder casework intrusion into its new wall. Bowl remains untouched, nominal 36in countertop.
# Interior face of south partition from CAD x572 line is y257.355. Cabinet portion behind it is superseded.
cabrec=next(x for x in G['cabinetry'] if x['name'].startswith('Powder'));cp=sub('P1_1F','Cabinetry and fixtures');wall_y=257.355
for ob in list(S.objects):
 if not ob.name.startswith(cabrec['name']+' |') or ob.type!='MESH' or ob.get('product_code'):continue
 if 'plinth' in ob.name:
  ob.hide_render=True;ob.hide_set(True);ob['superseded']='MW-05 floating vanity basis'
  continue
 # Clip only solid casework portions to exact room-side plane. No basin changes.
 if any(s in ob.name for s in ('casework','upper cavity','quartzite worktop')):
  me=ob.data.copy();ob.data=me;bm=bmesh.new();bm.from_mesh(me)
  geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
  # BMesh plane in mesh coordinates; geometry is source-coordinate mesh identity.
  res=bmesh.ops.bisect_plane(bm,geom=geom,dist=1e-7,plane_co=Vector((0,wall_y*IN,0)),plane_no=Vector((0,1,0)),clear_inner=True,clear_outer=False)
  cut=[e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
  if cut:bmesh.ops.holes_fill(bm,edges=cut,sides=0)
  if 'casework' in ob.name:
   for v in bm.verts:
    if v.co.z<80*IN:v.co.z=80*IN # Floating case bottom at 16in AFF, schematic study; retain positive case depth
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
  ob['source_basis']='A102 y257.355 inner powder wall; MW-05 floating oak vanity; 24in AFF bottom inherited old source, 36in top R04; sink remains at exact scale'
  ob['coordination_status']='Provisional casework rebase, support, cutout and final depth held'
# Old mirror was buried in wall. Preserve only in R06/legacy, disable in current R07 and use schedule 24x36.
oldm=S.objects.get('Powder | reflective mirror - size study')
if oldm:oldm.hide_render=True;oldm.hide_set(True);oldm['superseded']='MR-01, corrected wall face'
# Mirror placement at actual powder wall face, fit span 560.312..584.312 lies in solid partition.
Q['mirrors'].append({'room':'Powder vanity - exact basin fit study','index':0,'level':'P1_1F','side':'ymin','wall':257.355,'center':572.312,'size':[24,36],'lower_aff':43.2,'status':'MR-01 24x36; A102 actual inner partition y257.355; product/attachment and wall plumbing held'})
def mirror_build(m):
 k=m['level'];c=sub(k,'Cabinetry and fixtures');z=G['levels'][k]['elev'][0]+m['lower_aff'];n=m['center'];v=m['wall'];side=m['side'];ma=brass if m['room'].startswith('Primary') else metal if m['room'].startswith('Powder') else steel
 normal=1 if side.endswith('min') else -1
 def rr(a,b,d0,d1):
  Y=sorted([v+normal*d0,v+normal*d1]);return [a,Y[0],b,Y[1]] if side.startswith('y') else [Y[0],a,Y[1],b]
 nm='R07 | '+m['room']+' mirror '+str(m['index']+1)
 for label,lo,hi,z0,z1 in [('left',n-12,n-11.65,z,z+36),('right',n+11.65,n+12,z,z+36),('base',n-11.65,n+11.65,z,z+.35),('top',n-11.65,n+11.65,z+35.65,z+36)]:
  box(nm+' '+label,rr(lo,hi,.03,.6),z0,z1,c,ma,'MR-01, 24x36, frame to match selected fitting finish',m['status'])
 box(nm+' reflection',rr(n-11.65,n+11.65,.08,.48),z+.35,z+35.65,c,reflect,'MR-01 dimensional visual mirror study',m['status'])
for m in Q['mirrors']:mirror_build(m)
changes.append({'type':'vanity coordination','powder_wall_y':wall_y,'mirror_count':len(Q['mirrors']),'mirror_study':Q['mirrors'],'holds':['Bath2 W206 conflicts with 24x36 wall mirror; no mirror over glass','Bath1 basin remains fit-held','LL second mirror not wall-supported; no unapproved mounting']})
# Apply scheduled cabinet finish and counter material rather than unsupported walnut / Taj on every vanity.
for ob in S.objects:
 if ob.type!='MESH':continue
 if ob.name.startswith(('Primary double vanity |','Kitchen island |')):
  for i,m in enumerate(ob.data.materials):
   if m==walnut:ob.data.materials[i]=cab
 if any(ob.name.startswith(x['name']+' |') for x in G['cabinetry']) and 'quartzite worktop' in ob.name and not ob.name.startswith('Powder'):
  for i,m in enumerate(ob.data.materials):
   if m==stone:ob.data.materials[i]=quartz
  ob['source_basis']='ST-02 quartz counter basis; exact slab and sample pending'
# Island waterfall end panels per ST-01 within exact CAD envelope; preserve overall dimensions.
r=G['kitchen']['island']['bounds'];c=sub('P1_1F','Cabinetry and fixtures');x,y,X,Y=r
for ob in list(S.objects):
 if ob.type!='MESH' or not ob.name.startswith('Kitchen island |') or 'stone top' in ob.name or 'kick' in ob.name:continue
 if 'body' in ob.name or 'cabinet side' in ob.name:
  me=ob.data.copy();ob.data=me
  for v in me.vertices:
   if abs(v.co.x/IN-x)<.001:v.co.x=(x+1.25)*IN
   elif abs(v.co.x/IN-X)<.001:v.co.x=(X-1.25)*IN
  me.update()
for side,rr in [('left',[x,y,x+1.25,Y]),('right',[X-1.25,y,X,Y])]:
 box('R07 | Island quartzite waterfall '+side,rr,64,98.75,c,stone,'ST-01 explicit waterfall ends; 1.25in depth matches existing R04 top','Slab, miters and cabinet details pending')
# Kitchen backsplash (18in) and stone shelf (4in), source schedule ST-01 and exact north-run face.
r=G['kitchen']['north_run'];box('R07 | North run 18in quartzite backsplash',[r[0],r[3]-.55,r[2],r[3]],100,118,c,stone,'ST-01 18in splash, current CAD cabinet extent','Stone shop detail and appliances held')
box('R07 | North run 4in stone shelf',[r[0],r[3]-4,r[2],r[3]],118,119.25,c,stone,'ST-01 4in shelf, current cabinet extent','Shelf support and hood interface held')
changes.append({'type':'millwork and finish alignment','basis':'MW-01/MW-02/MW-05 white oak; ST-01 Taj Mahal waterfall, 18in splash and 4in shelf; ST-02 quartz vanities; no new finish procurement'})
# Restore actual roof threshold datum conflict as selectable coordination study, not a fictitious door.
hold=coll('09 |');roofhold=child('R07 | H3/H5 roof threshold - unresolved',hold);roofhold.hide_render=True;roofhold.hide_viewport=True
for label,z in [('Doghouse floor',327.25),('Outside paver at bifold',330.3125)]:
 ob=bpy.data.objects.new('R07 | H3 '+label,None);roofhold.objects.link(ob);ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.25;ob.location=Vector((508,194.865,z))*IN;ob['source_basis']='A104 H3 exact spot elevations';ob['elevation_inches']=z;ob['status']='Coordination datum only; no verified opening'
S.objects['A104 | enclosure floor - stair void']['coordination_status']='H3 paver 330.3125in versus floor327.25in: 3.0625in step, floor raise vs threshold detail owner/A decision. No unapproved opening or alteration to 18R flight.'
# Record Bath2 alternate anchor but do not install or alter partition; native geometry retrieval still queued.
ob=bpy.data.objects.new('R07 | Bath2 WC alternative nominal envelope anchor',None);hold.objects.link(ob);ob.empty_display_type='CUBE';ob.empty_display_size=.12
wc=Q['wc_bath2'];shift=wc['minimum_shift']
if shift:ob.location=Vector((shift[1],shift[2],190))*IN
ob['fit_study']=json.dumps(wc);ob['coordination_status']='Nominal geometry-only shift; actual trap/flange, door/circulation, product and layout not verified. Do not install.'
# Reframe inspection cameras with more informative bathroom/stair compositions.
def camera(key,name,pos,target,lens):
 ob=S.objects.get(camrec.get(key,'')) if key in camrec else None
 if not ob:
  ca=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,ca);coll('07 |').objects.link(ob)
 ob.location=Vector(pos)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.lens=lens;ob.data.clip_start=.015;ob.data.clip_end=300;camrec[key]=ob.name
camera('06_PrimaryBath','06 | Primary bath',(283,233,251),(230,292,227),21)
camera('15_PrimaryVanity','15 | Primary vanity',(245,261,250),(245,211,235),21)
camera('14_Powder','14 | Powder',(576,301,123),(572,263,117),18)
camera('20_RearStair','20 | Rear stair coordination',(611,319,128),(673,320,41),20)
camera('21_PrimaryShower','21 | Primary shower plan geometry',(249,276,254),(227,319,233),18)
# Reduce excessive white wash from R06 inspection lighting without claiming installed lighting.
for o in coll('07 |').objects:
 if o.type=='LIGHT' and o.data.type=='AREA':o.data.energy*=.72
S.view_settings.exposure=-.22;S.camera=S.objects[camrec['01_Exterior']]
S['revision']='BL-R07';S['inspection_cameras']=json.dumps(camrec)
S['scope']='Nov25 CAD source-supported design-development study, legacy retained; R07 rear stair, shower and finish coordination. NOT construction or approved fixture install; native TOTO RFA extraction still queued; exact Kohler OBJ only.'
T=bpy.data.texts.new('R07 | source coordination and hold register');T.write(json.dumps({'changes':changes,'H3':{'floor_in':327.25,'paver_in':330.3125,'delta_in':3.0625,'status':'Opening/threshold detail and owner choice held'},'Bath2':wc,'remaining_holds':N['remaining_holds'],'price':'PL-R03 $17,832; no database writes','mirror_finish_sources':['08_mirrors.csv MR-01','02_stone_tile_flooring.csv ST-01, ST-02, TW-01','03_millwork_finishes.csv MW-01, MW-02, MW-05'],'TOTO':'Exact RFA recovered, native open job queued; prior nominal proxies retained; no claim of exact mesh or installation'},indent=2))
bpy.context.view_layer.update();bpy.ops.file.pack_all()
dest=O/'Cullom_Phase1_Refined_R07.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
R={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R06_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'changes':changes,'cameras':camrec,'remaining_holds':N['remaining_holds'],'wc_bath2':wc}
(O/'R07_refinement_receipt.json').write_text(json.dumps(R,indent=2));print('R07 SAVED',dest.stat().st_size,R['sha256'],flush=True)

