import bpy, pathlib, json, math, hashlib, collections, numpy as np, gzip, re
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R04'
G=json.loads((O/'phase1_schematic_geometry.json').read_text(encoding='utf8'))
R3=P/'delivery_R03'/'Cullom_Design_Development_R03.blend'
IN=.0254
assert bpy.data.filepath.lower().endswith('cullom_design_development_r03.blend')
legacy=bpy.context.scene;legacy.name='02 | Legacy Nov22 refined R03 - NOT current Phase1'
S=bpy.data.scenes.new('01 | Phase1 Nov25 - R04 schematic coordination')
bpy.context.window.scene=S
S.unit_settings.system='IMPERIAL';S.unit_settings.scale_length=1;S.unit_settings.length_unit='FEET'
S['authority']='Nov25 Phase1 DXF P1_LL/P1_1F/P1_2F/P1_RF, inches, x north from Cullom, y west from Oakley. New editable design-development scene. Old native source scene retained separately, unchanged in geometry.'
S['scope']='No garage. Nominal reduced body 25ft7in x 46ft4in, CAD roof body 556 x 306.972in. Roof enclosure approx198.107SF. Source annotations conflict with reduced outlines; preserve stated holds. NOT for permit, construction, fabrication or released procurement.'
S['finish_database']='https://app.smartsheet.com/sheets/M9qJcjMp4wcwRH73gcG43FcHg4RM9jj3rVGhxJq1'
S['plumbing_trade_budget']='PL-R03 preserved, 104 verified rows, $17,832 Brizo estimated trade cost, not actual quote. Existing coordination holds retained.'
S['baseline_R03_sha256']=hashlib.sha256(R3.read_bytes()).hexdigest();S['phase1_dxf_sha256']=G['source_zip_sha256']
def coll(name,parent=None):
 c=bpy.data.collections.new(name);(parent or S.collection).children.link(c);return c
levels={}
for k,label in [('P1_LL','01 | Lower level -5ft2in'),('P1_1F','02 | First floor +5ft4in'),('P1_2F','03 | Second floor +15ft10in'),('P1_RF','04 | Roof +27ft3.25in')]:
 c=coll(label);levels[k]={'main':c,'walls':coll('Walls and openings | '+k,c),'floor':coll('Slabs and finishes | '+k,c),'interior':coll('Cabinetry and fixtures | '+k,c),'ref':coll('CAD evidence | '+k,c)}
 levels[k]['ref'].hide_render=True;levels[k]['ref'].hide_viewport=True
stair=coll('05 | Helix and vertical circulation')
site=coll('06 | Site datum and visualization context')
cameras=coll('07 | Inspection cameras and lights')
assets=coll('08 | Unplaced exact manufacturer assets - fit holds')
assets.hide_render=True;assets.hide_viewport=True
holds=coll('09 | Coordination markers - no construction geometry');holds.hide_render=True;holds.hide_viewport=True
def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def mat(name,rgb,rough=.5,metal=0,tex=None,scale=(.025,.025)):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*[lin(v/255) for v in rgb],1)
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color;bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if tex:
  im=next((x for x in bpy.data.images if x.name.startswith('SU %03d |'%tex)),None)
  if im:
   n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;n.extension='REPEAT';uv=m.node_tree.nodes.new('ShaderNodeUVMap');uv.uv_map='R04 source scale';m.node_tree.links.new(uv.outputs['UV'],n.inputs['Vector']);m.node_tree.links.new(n.outputs['Color'],bs.inputs['Base Color'])
   m['source_material_id']=tex;m['source_uv_scale_per_in']=scale
 return m
white=mat('R04 | PT-01 warm white walls (native basis)',(244,241,236),.81)
ceil=mat('R04 | PT-02 flat white ceilings',(246,246,244),.9)
ext=mat('R04 | FC warm white board-batten - native texture',(232,229,222),.68,tex=39,scale=(.03125,.03125))
concrete=mat('R04 | Concrete / foundation',(189,186,179),.78)
oak=mat('R04 | White oak herringbone - recovered source texture',(203,177,141),.43,tex=20,scale=(.0126269,.0336723))
lvp=mat('R04 | LL LVP native color reference',(216,169,114),.57,tex=64,scale=(.0416667,.0208333))
tile=mat('R04 | ID porcelain - source texture',(234,231,225),.46,tex=156,scale=(.0416667,.0416667))
walnut=mat('R04 | Millwork walnut - native basis',(96,70,50),.43)
cab=mat('R04 | Millwork oak - native basis',(196,164,120),.46,tex=64,scale=(.0416667,.0208333))
quartz=mat('R04 | Taj Mahal quartzite - source texture',(234,226,210),.29,tex=62,scale=(.0104167,.0208333))
metal=mat('R04 | Blackened architectural metal',(35,35,37),.35,.72)
bronze=mat('R04 | Bronze hardware - native basis',(65,49,39),.33,.77)
porcelain=mat('R04 | Kohler white vitreous china',(250,250,247),.22)
acrylic=mat('R04 | Kohler white acrylic',(250,250,248),.23)
paver=mat('R04 | Roof paver - visualization neutral',(177,173,164),.78)
glass=mat('R04 | Clear glazing - schematic',(211,231,234),.09)
bs=glass.node_tree.nodes.get('Principled BSDF');bs.inputs['Transmission Weight'].default_value=.86;bs.inputs['IOR'].default_value=1.45
mirror=mat('R04 | Neutral reflective mirror',(235,235,235),.035,1)
brass=mat('R04 | Brizo Luxe Gold visual finish proxy',(185,142,72),.27,.83)
floor_map={'P1_LL':lvp,'P1_1F':oak,'P1_2F':oak}
objects=[];new_assets=[];opening_records=[];stair_records=[];holds_list=[]
def link_mesh(name,verts,faces,collection,mats,material_idx=None,source='',attrs=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 ob=bpy.data.objects.new(name,mesh);collection.objects.link(ob)
 for m in mats:mesh.materials.append(m)
 if material_idx:
  for poly,j in zip(mesh.polygons,material_idx):poly.material_index=j
 uv=mesh.uv_layers.new(name='R04 source scale')
 for po in mesh.polygons:
  ma=mesh.materials[po.material_index] if len(mesh.materials) else None
  sc=ma.get('source_uv_scale_per_in',[.025,.025]) if ma else [.025,.025]
  n=po.normal
  for i in po.loop_indices:
   x,y,z=mesh.vertices[mesh.loops[i].vertex_index].co/IN
   if abs(n.z)>.6:u,v=x,y
   elif abs(n.x)>.6:u,v=y,z
   else:u,v=x,z
   uv.data[i].uv=(u*sc[0],v*sc[1])
 ob['source_basis']=source
 if attrs:
  for k,v in attrs.items():ob[k]=v
 objects.append(ob)
 return ob
def prism(name,parts,zlo,zhi,collection,top,side=None,bottom=None,source='',side_selector=None):
 # Bottom and top can be functions of x,y for piecewise planar roof slopes.
 if not parts:return None
 mats=list(dict.fromkeys([top,side or top,bottom or side or top,ext,white]))
 vs=[];fs=[];mi=[];vmap={}
 def idx(x,y,z):
  k=tuple(round(v,7) for v in (x,y,z))
  if k not in vmap:vmap[k]=len(vs);vs.append(tuple(v*IN for v in k))
  return vmap[k]
 def zz(z,x,y):return z(x,y) if callable(z) else z
 for part in parts:
  for t in part['triangles']:
   a,b,c=t;cross=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
   t=t if cross>0 else [a,c,b]
   fs.append(tuple(idx(x,y,zz(zhi,x,y)) for x,y in t));mi.append(mats.index(top))
   fs.append(tuple(idx(x,y,zz(zlo,x,y)) for x,y in reversed(t)));mi.append(mats.index(bottom or side or top))
  for i,r in enumerate([part['outer']]+part['holes']):
   signed=sum(r[j][0]*r[(j+1)%len(r)][1]-r[(j+1)%len(r)][0]*r[j][1] for j in range(len(r)))
   if (signed>0)!=(i==0):r=list(reversed(r))
   for a,b in zip(r,r[1:]+r[:1]):
    x,y=a;X,Y=b
    fs.append((idx(x,y,zz(zlo,x,y)),idx(X,Y,zz(zlo,X,Y)),idx(X,Y,zz(zhi,X,Y)),idx(x,y,zz(zhi,x,y))))
    m=side_selector(a,b) if side_selector else side or top
    if m not in mats:mats.append(m)
    mi.append(mats.index(m))
 if not fs:return None
 return link_mesh(name,vs,fs,collection,mats,mi,source)
def rectparts(r):
 x,y,X,Y=r
 a=[x,y];b=[X,y];c=[X,Y];d=[x,Y]
 return [{'outer':[a,b,c,d],'holes':[],'triangles':[[a,b,c],[a,c,d]],'area':(X-x)*(Y-y)}]
def cube(name,r,z0,z1,c,m,source=''):
 if r[2]-r[0]<.00001 or r[3]-r[1]<.00001 or z1-z0<.00001:return
 return prism(name,rectparts(r),z0,z1,c,m,source=source)
def boundary_distance(x,y):
 pts=G['body'][0]['outer']
 def d(a,b):
  dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
  return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
 return min(d(a,b) for a,b in zip(pts,pts[1:]+pts[:1]))
# Architectural levels from A101..A103; source cut contours unchanged, display wall voids closed <4in.
for k,D in G['levels'].items():
 C=levels[k];ff,clg,nextff=D['elev']
 z0=ff-4 if k=='P1_LL' else (45 if k=='P1_1F' else 178)
 walltop=64 if k=='P1_LL' else clg
 floor=prism(k+' | finished slab and underside',D['floor'],z0,ff,C['floor'],floor_map[k],concrete,ceil,'DXF plan footprint, vertical levels from A101-A104; assembly thickness visual zone, not structural design')
 if k=='P1_1F':
  prism('A102 | sunken foyer +4ft9.125in',D['foyer'],45,57.125,C['floor'],tile,white,ceil,'A102 195,434,435,23C-23E; 6-7/8in drop; perimeter assembly held')
 # exact source cut shapes, as editable reference geometry not rendered.
 prism(k+' | native CAD cut profile - unmodified',D['cut'],ff,ff+.04,C['ref'],metal,source='Native CAD cut union; source outline witness')
 def wallside(a,b):
  x=(a[0]+b[0])/2;y=(a[1]+b[1])/2
  if k=='P1_LL':return concrete if min(abs(x-187.2),abs(x-776.71),abs(y-44.766),abs(y-350.236))<2 else white
  return ext if boundary_distance(x,y)<1.5 else white
 prism(k+' | wall assemblies - CAD profile',D['walls'],ff,walltop,C['walls'],white,white,white,'DXF CUT hatch contours; schematic closure of framing voids under 4in; original CUT reference retained',wallside)
 for w in D['windows']:
  z0w=w['sill'];z1w=z0w+w['height'];wdepth=w['depth'];axis=w['axis'];fixed=w['fixed'];a=w['start'];b=w['end'];mark=w['mark']
  if ff<z0w:prism(mark+' | sill wall',w['polygon'],ff,z0w,C['walls'],white,white,white,w['source'],wallside)
  if z1w<walltop:prism(mark+' | head wall',w['polygon'],z1w,walltop,C['walls'],white,white,white,w['source'],wallside)
  # Source exact plan clear interval, thin frame/glazing as dimensionally coordinated proxy, not Marvin product CAD.
  if axis=='x':p=fixed+wdepth/2;horizontal=True
  elif axis=='xn':p=fixed-wdepth/2;horizontal=True
  elif axis=='y':p=fixed+wdepth/2;horizontal=False
  else:p=fixed-wdepth/2;horizontal=False
  def rect(A,B,d):return [A,p-d/2,B,p+d/2] if horizontal else [p-d/2,A,p+d/2,B]
  frame=1.6
  for n,rr,zl,zh in [('jamb L',rect(a,a+frame,3.25),z0w,z1w),('jamb R',rect(b-frame,b,3.25),z0w,z1w),('head',rect(a+frame,b-frame,3.25),z1w-frame,z1w),('sill',rect(a+frame,b-frame,3.25),z0w,z0w+frame),('IGU',rect(a+frame,b-frame,.75),z0w+frame,z1w-frame)]:
   ob=cube(mark+' | '+n,rr,zl,zh,C['walls'],glass if n=='IGU' else metal,w['source']+'; visual frame profile, operation and exact product held')
   if ob:ob['window_mark']=mark
  if mark in ['W101','W108','W207']:
   mid=(a+b)/2
   cube(mark+' | multi-slide meeting stile',rect(mid-.8,mid+.8,2.8),z0w+frame,z1w-frame,C['walls'],metal,'A102/A103 multi-slide intent; panel count/profile visual only')
  opening_records.append({'level':k,'mark':mark,'width_in':b-a,'height_in':w['height'],'sill_in':z0w,'source':w['source']})
 # Full source linework as hidden reference (all entities; model-space inches).
 vs=[];ed=[]
 for ln in G['references'][k]['lines']:
  st=len(vs);vs.extend((x*IN,y*IN,(ff+.025)*IN) for x,y in ln['points']);ed.extend((st+i,st+i+1) for i in range(len(ln['points'])-1))
 me=bpy.data.meshes.new(k+' DXF linework');me.from_pydata(vs,ed,[]);me.update()
 ob=bpy.data.objects.new(k+' | DXF linework witness',me);C['ref'].objects.link(ob);ob.display_type='WIRE';ob.show_in_front=True;ob['source']='Exact extracted CAD points, arcs sampled for reference only'
# Roof: direct hatch profiles A2,4FC,890,525,527,529; enclosure outer area measured from CAD.
RF=G['roof'];C=levels['P1_RF'];E=RF['elev'];ridge=RF['ridge_y']
def roofz(x,y):return E['walking_ridge']-(abs(y-ridge)/(ridge-44.014))*(E['walking_ridge']-E['walking_eave'])
for j,parts in enumerate(RF['deck']):
 prism('A104 | roof deck slope %d'%(j+1),parts,E['ceiling'],roofz,C['floor'],paver,white,ceil,'A104 explicit roof eave/ridge walking heights, provisional total roof zone; no truss design')
prism('A104 | parapet cut profile',RF['parapet'],316,E['parapet_top'],C['walls'],ext,ext,white,'A104 hatch A2; parapet top 31ft4in; metal coping/overflow details held')
prism('A104 | doghouse walls - 198.107SF envelope',RF['doghouse_walls'],E['doghouse_floor'],E['doghouse_roof']-10,C['walls'],white,ext,white,'A104 hatches 4FC/890; exact CAD enclosure bounds; roof-deck access opening held')
prism('A104 | mechanical partition',RF['mechanical_partition'],E['doghouse_floor'],E['doghouse_roof']-10,C['walls'],white,white,white,'A104 hatches 525/527/529, mechanical room configuration; louvered door details held')
prism('A104 | enclosure floor - stair void',RF['doghouse_floor'],E['doghouse_floor']-10,E['doghouse_floor'],C['floor'],tile,white,ceil,'A104 enclosure footprint minus D-shaped source stair opening; threshold coordination hold')
prism('A104 | enclosure roof',RF['doghouse_footprint'],E['doghouse_roof']-10,E['doghouse_roof'],C['floor'],paver,ext,ceil,'A104 doghouse roof top +37ft3.25in, assembly depth diagrammatic')
prism('A104 | condenser screen',RF['screen'],E['walking_eave'],359.8125,C['interior'],metal,metal,metal,'A104 hatch138/13A, top per 36in screen note; louvers and equipment clearances held')
# Source condenser envelopes 36x36, max30in tall, no selected model.
for i,r in enumerate([[635.8,298.9,671.8,334.9],[683.8,298.9,719.8,334.9]]):
 z=roofz((r[0]+r[2])/2,(r[1]+r[3])/2)+4
 ob=cube('A104 | ACCU %d - dimension envelope, not product'%(i+1),r,z,z+30,C['interior'],concrete,'A104 130/134 footprint; <=30in height limit, 4in rails; actual equipment TBD')
 if ob:ob['coordination_status']='Equipment envelope only; MEP clearance and model selection held'
# Roof source reference linework.
vs=[];ed=[]
for ln in G['references']['P1_RF']['lines']:
 st=len(vs);vs.extend((x*IN,y*IN,(327.25+.025)*IN) for x,y in ln['points']);ed.extend((st+i,st+i+1) for i in range(len(ln['points'])-1))
me=bpy.data.meshes.new('A104 DXF linework');me.from_pydata(vs,ed,[]);me.update();ob=bpy.data.objects.new('A104 | DXF linework witness',me);C['ref'].objects.link(ob);ob.display_type='WIRE';ob.show_in_front=True
# Helix: CAD D-shaped plan, 18 equal risers in upper flight, actual top datum.
D=G['core_dimensions'];cx=D['cx'];cy=D['cy'];ri=D['inside_radius_in'];ro=D['outside_radius_in'];ly=D['landing_y'];rm=(ri+ro)/2;leg=cy-ly;arc=math.pi*rm;length=2*leg+arc
def station(t,r):
 if t<=leg:return (cx+r,ly+t)
 if t<=leg+arc:
  a=(t-leg)/rm;return (cx+r*math.cos(a),cy+r*math.sin(a))
 return (cx-r,cy-(t-leg-arc))
def ribbon(t0,t1,r0,r1):
 n=max(2,int((t1-t0)/3)+1)
 ts=sorted(set([t0,t1]+[t0+(t1-t0)*j/n for j in range(1,n)]+[t for t in (leg,leg+arc) if t0<t<t1]))
 outer=[station(t,r1) for t in ts];inner=[station(t,r0) for t in ts];tri=[]
 for a,b,c,d in zip(outer,outer[1:],inner[1:],inner):
  tri.extend([[a,b,c],[a,c,d]])
 return [{'outer':outer+inner[::-1],'holes':[],'triangles':tri,'area':0}]
for name,low,high,nr in [('LL to 1F',-62,64,16),('1F to 2F',64,190,16),('2F to roof',190,327.25,18)]:
 c=coll(name+' | stair flight',stair);rise=(high-low)/nr;nt=nr-1
 for j in range(nt):
  a=length*j/nt;b=length*(j+1)/nt;z=low+rise*(j+1)
  prism(name+' | tread %02d'%(j+1),ribbon(a,b,ri,ro),z-2,z,c,oak,white,white,'A103 source D plan arc 380/381 + A104 vertical datums; parametric equal path tread study; connection, nosing, supports and headroom require A6 detail')
  # Riser fascia, visually continuous, not structural.
  prism(name+' | riser %02d'%(j+1),ribbon(a,min(a+.55,b),ri,ro),z-rise,z-2,c,white,white,white,'Equal-riser schematic face')
 # Transparent stair guard, separated from source-approved installation.
 for j in range(nt):
  a=length*j/nt;b=length*(j+1)/nt;z=low+rise*(j+1)
  prism(name+' | inner guard study %02d'%(j+1),ribbon(a,b,ri,ri+.38),z,z+36,c,glass,glass,glass,'Visualization-only source glass guard material; 36in placeholder height, code/design/attachment held')
 stair_records.append({'flight':name,'rise_total_in':high-low,'risers':nr,'treads':nt,'riser_in':rise,'D_clear_width_in':ro-ri,'path_length_in':length,'path_division_in':length/nt,'status':'Schematic parametric reconstruction; original D profile retained; A104 18R exact, detailed winding/landing/headroom and railing engineering held'})
# Exact manufacturer meshes: parse native OBJ faces/normals, retain unchanged physical proportions, inches -> meters.
def manufacturer_obj(path,kind):
 v=[];f=[]
 for l in path.read_text(encoding='utf8',errors='replace').splitlines():
  if l.startswith('v '):v.append(tuple(float(x) for x in l.split()[1:4]))
  elif l.startswith('f '):f.append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 ar=np.array(v)
 if kind=='basin':ar=ar[:,[2,1,0]]*np.array([1,-1,1]);ar[:,2]-=ar[:,2].max()
 else:ar[:,2]-=ar[:,2].min()
 ar[:,:2]-=(ar[:,:2].min(0)+ar[:,:2].max(0))/2
 me=bpy.data.meshes.new('Exact CAD | '+path.stem)
 me.from_pydata((ar*IN).tolist(),[],f);me.update()
 # Recalculate outward consistent normals once via bmesh; preserve native topology.
 import bmesh
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 for p in me.polygons:p.use_smooth=True
 me.materials.append(porcelain if kind=='basin' else acrylic)
 me['source_url']='https://resources.kohler.com/webassets/kpna/cad/'+('2882.obj' if kind=='basin' else '24010.obj')
 me['source_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();me['native_vertex_count']=len(v);me['native_face_count']=len(f);me['units']='inch, rigid axis rotation only'
 return me,np.ptp(ar,axis=0).tolist()
basin,bsize=manufacturer_obj(P/'manufacturer_R04'/'K-2882-0.obj','basin')
tub,tsize=manufacturer_obj(P/'manufacturer_R04'/'K-24010-0.obj','tub')
def place_asset(name,me,center,z,c,sku,source,status):
 ob=bpy.data.objects.new(name,me);c.objects.link(ob);ob.location=(center[0]*IN,center[1]*IN,z*IN);ob['product_code']=sku;ob['source_basis']=source;ob['coordination_status']=status;new_assets.append(ob);return ob
# Schematic millwork: source outline, separate case/front/top; actual bowl fits within cavity.
for rec in G['cabinetry']:
 k=rec['level'];ff=G['levels'][k]['elev'][0];C=levels[k]['interior'];r=rec['rect'];name=rec['name']
 cm=walnut if 'Primary' in name else cab
 # body from prior R03 design intent, nominal 36in countertop; recess undermount area.
 cube(name+' | recessed plinth',[r[0]+1.2,r[1]+1.2,r[2]-1.2,r[3]-1.2],ff,ff+3,C,metal,'R03 finish intent, schematic toe kick')
 prism(name+' | casework',rec['base'],ff+3,ff+26,C,cm,source=rec['source']+'; nominal 36in top, fabrication held')
 prism(name+' | upper cavity shell',rec['shell'],ff+26,ff+34.75,C,cm,source='Schematic cavity for undermount bowl, actual support held')
 prism(name+' | quartzite worktop',rec['top'],ff+34.75,ff+36,C,quartz,source=rec['source']+'; cutout not manufacturer fabrication template')
 if rec['centers'] and rec['bowls_fit_envelope']:
  for j,p in enumerate(rec['centers']):
   place_asset(name+' | Kohler Verticyl %d'%(j+1),basin,p,ff+34.75,C,'K-2882-0',rec['source'],'Exact manufacturer OBJ shape; schematic placement; countertop template, drain compatibility, support, rough-in held')
 # Seam lines along front, mirror spec only in powder from R03 (mirror dimensions not verified here).
 # Shallow vanity basin intentionally withheld.
 if not rec['centers']:holds_list.append(name+': selected exact basin exceeds nominal depth; do not silently scale or change cabinetry')
# Exact tub with explicit plan-symbol fit translation.
p=G['tub']['placement_center']
place_asset('Primary bath | Kohler Stargaze K-24010-0',tub,p,190,levels['P1_2F']['interior'],'K-24010-0',G['tub']['reason'],'Exact manufacturer mesh, orientation from plan, 2.1115in translation fit study; filler, waste and rough-in held')
# Exact basin specimen for unresolved Bath 1 fit. No counterfeit exact Brizo meshes.
place_asset('Asset specimen | K-2882-0 - Bath1 unplaced',basin,(0,0),0,assets,'K-2882-0','Kohler first-party OBJ','Unplaced because source cabinet depth 15.075in < product 15.6106in')
# Kitchen source-based editable casework; dimensioned plan footprints, R03 material palette.
C=levels['P1_1F']['interior'];K=G['kitchen'];ff=64
for name,r in [('Kitchen north run',K['north_run']),('Kitchen west run',K['west_run']),('Living wet bar',K['wetbar'])]:
 cube(name+' | toe kick',[r[0]+1.5,r[1]+1.5,r[2]-1.5,r[3]-1.5],ff,ff+4,C,metal,'Source plan footprint; R03 nominal cabinetry proportions')
 cube(name+' | oak cabinetry',r,ff+4,ff+34.75,C,cab,'A102 plan profile, R03 oak finish; cabinet modules provisional')
 cube(name+' | quartzite worktop',r,ff+34.75,ff+36,C,quartz,'A102 footprint; R03 quartzite material, exact sink cutout/edge and appliance selections held')
I=K['island'];r=I['bounds']
cube('Kitchen island | recessed kick',[r[0]+2,r[1]+2,r[2]-2,r[3]-2],ff,ff+4,C,metal,'A102 island outline, nominal kick')
prism('Kitchen island | walnut body',I['base'],ff+4,ff+27,C,walnut,source='A102 island footprint; R03 walnut intent; schematic module layout')
# Preserve open top cavity at documented sink symbol. Use a schematic stainless sink envelope, not a selected product.
prism('Kitchen island | stone top with source sink opening',I['top'],ff+34.75,ff+36,C,quartz,source='A102 linework 76C-771; source sink symbol, actual selected sink SKU held')
r0=I['sink'];steel=mat('R04 | Stainless sink visual study',(166,169,170),.32,.85)
cube('Kitchen sink | schematic bowl bottom',r0,ff+27,ff+27.3,C,steel,'A102 opening envelope, not manufacturer CAD')
for rr in [[r0[0],r0[1],r0[0]+.4,r0[3]],[r0[2]-.4,r0[1],r0[2],r0[3]],[r0[0],r0[1],r0[2],r0[1]+.4],[r0[0],r0[3]-.4,r0[2],r0[3]]]:cube('Kitchen sink | provisional bowl wall',rr,ff+27,ff+34.75,C,steel,'Schematic visualization only; exact sink model and drain held')
# Add island cavity outer case panels only, not solid top conflicting with sink.
for rr in [[r[0],r[1],r[0]+.75,r[3]],[r[2]-.75,r[1],r[2],r[3]],[r[0],r[1],r[2],r[1]+.75],[r[0],r[3]-.75,r[2],r[3]]]:cube('Kitchen island | upper cabinet side',rr,ff+27,ff+34.75,C,walnut,'A102 island envelope; schematic construction')
# Powder mirror uses reflected material, exact installation height held.
cube('Powder | reflective mirror - size study',[559,249.15,592,249.45],64+43,64+83,levels['P1_1F']['interior'],mirror,'R03 powder mirror reflection correction carried forward; schematic placement/size, final mirror selection held')
# Primary shower: A103 named 72x42 curbless; reduced drawn plan differs. Preserve a coordination marker,
# do not fabricate a tile pan, glass wall, head or body spray mounting.
holds_list.extend(['Primary shower: A103 notes 72x42 curbless; reduced CAD outline must be coordinated with actual pan/drain, glass, valve and body sprays. No guessed mounting.','A104 doghouse exterior access/bifold threshold and exact opening omitted pending coordinated detail.','1F rear passage remains open per A102 hold; no unapproved door.','A101 lower-level rear foundation extent exceeds above-grade body; exact CAD retained.','LL bedroom escape opening, rear stair landing, window width/sill conflicts, full-height window guards and roof drainage remain held.','Brizo exact CAD unavailable (manufacturer challenge). No mislabelled fixtures; all selected SKU and pricing data preserved in linked database.','No new structural design or code certification; R03 original architectural design and rich furnishings retained as legacy scene.'])
# Exact selection reference objects: dimension-only sample held, not installed geometry.
for name,diam,sku in [('Sensori overhead raincan diameter specimen',12,'81392-GL'),('HydraChoice round body spray diameter specimen',3.5,'T84613-GL')]:
 # wire circle: only stated diameter, not fake manufacturer's body geometry.
 r=diam/2;vs=[(r*math.cos(j*math.tau/64)*IN,r*math.sin(j*math.tau/64)*IN,0) for j in range(64)]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[(j,(j+1)%64) for j in range(64)],[]);ob=bpy.data.objects.new(name,me);assets.objects.link(ob);ob['product_code']=sku;ob['status']='Diameter reference only. Not manufacturer 3D asset or installation.'
# Site presentation: simple contextual grade plane, not survey grading.
cube('Grade datum | presentation plane',[60,-55,850,435],-2,0,site,concrete,'Grade datum 0 from A101; visualization plane, not grading or property boundary')
# Cameras from actual source coordinates, plus isolated level views.
def camera(name,pos,target,lens=24,ortho=None):
 data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data);cameras.objects.link(ob);ob.location=Vector(pos)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler()
 data.lens=lens;data.clip_start=.025;data.clip_end=300
 if ortho:data.type='ORTHO';data.ortho_scale=ortho*IN
 return ob
cams={}
cams['01_Exterior']=camera('01 | Phase1 exterior corner',(-240,-350,300),(440,195,167),35)
cams['02_Roof']=camera('02 | Roof enclosure and parapet',(890,-110,770),(455,197,310),40)
cams['03_Kitchen']=camera('03 | Kitchen / island',(383,181,130),(272,286,102),23)
cams['04_Stair']=camera('04 | Helix from first floor hall',(480,178,129),(489,293,130),22)
cams['05_Living']=camera('05 | Living and gallery',(674,103,130),(452,230,110),24)
cams['06_PrimaryBath']=camera('06 | Primary bath and exact Kohler',(280,232,252),(226,255,221),21)
cams['07_HallBath']=camera('07 | Bath2 double vanity',(523,105,253),(510,65,222),20)
cams['08_LL_Bath']=camera('08 | Lower level spa vanity',(621,245,3),(621,283,-28),20)
cams['09_LL_Rec']=camera('09 | Lower level circulation',(360,110,4),(525,215,-15),24)
cams['10_1F_Cutaway']=camera('10 | First floor axonometric',(950,-250,650),(450,196,65),35,860)
cams['11_2F_Cutaway']=camera('11 | Second floor axonometric',(950,-250,760),(450,196,190),35,860)
cams['12_LL_Cutaway']=camera('12 | Lower level axonometric',(950,-250,520),(480,196,-62),35,900)
def light(name,loc,target,power,size):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size*IN;l.color=(1,.96,.92);o=bpy.data.objects.new(name,l);cameras.objects.link(o);o.location=Vector(loc)*IN;o.rotation_euler=(Vector(target)*IN-o.location).to_track_quat('-Z','Y').to_euler();o['purpose']='Temporary visualization lighting, not electrical design'
sun=bpy.data.lights.new('Daylight | inspection','SUN');sun.energy=2.3;sun.angle=math.radians(14);o=bpy.data.objects.new('Daylight | inspection',sun);cameras.objects.link(o);o.rotation_euler=(math.radians(30),math.radians(-25),math.radians(-30))
light('Kitchen fill',(285,250,174),(285,250,85),170,82)
light('Living fill',(620,170,174),(620,170,85),190,96)
light('Stair fill',(489,250,175),(489,290,100),140,44)
light('Primary bath fill',(243,250,294),(243,250,200),105,46)
light('Bath2 fill',(510,100,294),(510,65,210),100,46)
light('LL spa fill',(619,270,41),(619,283,-40),110,38)
light('LL rec fill',(440,165,41),(440,165,-40),180,88)
S.world=bpy.data.worlds.new('R04 neutral daylight');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.86,.9,1,1);bg.inputs['Strength'].default_value=.4
S.render.engine='CYCLES';S.cycles.samples=32;S.cycles.use_denoising=True
S.render.resolution_x=1600;S.render.resolution_y=1080;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.filepath='//inspection/'
S.view_settings.view_transform='AgX';S.camera=cams['01_Exterior'];S['inspection_cameras']=json.dumps({k:v.name for k,v in cams.items()})
# Scene-level notes and explicit source/installation separation.
T=bpy.data.texts.new('R04 | Source authority, changes and holds')
T.write('2300 W CULLOM / 26-030 / BL-R04\\nNov25 schematic derived scene, not construction/permit or fully coordinated Revit.\\nLegacy R03 scene preserves every original geometry/finish source.\\n'+S['scope']+'\\nRoof area: '+str(RF['doghouse_area_sqft'])+' SF.\\n'+S['plumbing_trade_budget']+'\\n\\nHOLDS\\n'+'\\n'.join('- '+x for x in holds_list))
# Correct saved viewport orientation and phase scene default.
for screen in bpy.data.screens:
 for a in screen.areas:
  if a.type=='VIEW_3D':
   sp=a.spaces.active;sp.region_3d.view_location=Vector((450,196,155))*IN;sp.region_3d.view_rotation=S.camera.rotation_euler.to_quaternion();sp.region_3d.view_distance=31;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.overlay.show_extras=False
bpy.ops.file.pack_all()
bpy.context.view_layer.update()
dest=O/'Cullom_Phase1_Design_Development_R04.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
receipt={'revision':'BL-R04','file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'R03_sha256':S['baseline_R03_sha256'],'source_DXF_sha256':G['source_zip_sha256'],'new_scene':S.name,'legacy_scene':legacy.name,'new_editable_meshes':len(objects),'placed_manufacturer_instances':[{ 'name':o.name,'sku':o.get('product_code'),'location_m':list(o.location),'source':o.get('source_basis'),'status':o.get('coordination_status')} for o in new_assets],'exact_manufacturer_dimensions_in':{'K-2882-0':bsize,'K-24010-0':tsize},'roof_area_sqft':RF['doghouse_area_sqft'],'body_dimensions_in':[G['roof_body_depth_in'],G['roof_body_width_in']],'window_openings':opening_records,'stairs':stair_records,'holds':holds_list,'cameras':{k:v.name for k,v in cams.items()},'packed_file_images':sum(i.source=='FILE' and bool(i.packed_file) for i in bpy.data.images),'legacy_mesh_objects':sum(o.type=='MESH' for o in legacy.objects)}
(O/'R04_build_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
print('R04 SAVED',dest.stat().st_size,'mesh objects',len(objects),'manufacturer instances',len(new_assets),'roof area',RF['doghouse_area_sqft'],flush=True)

