import bpy,bmesh,pathlib,json,hashlib,math,random,struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';O=P/'delivery_CONTEXT_R02'
N=json.loads((B/'R13_final_receipt.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());G=json.loads((O/'R14_GEOMETRY.json').read_text());F=json.loads((O/'R14_CONFORMED.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(B/N['file'])==N['sha256']==G['base_native_sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
C={k:bpy.data.collections[v] for k,v in N['context_collections'].items()}
FT=.3048
def sig(o):
 h=hashlib.sha256();h.update(str((o.type,o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode());h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
 if o.type=='MESH':
  m=o.data;h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
  for po in m.polygons:h.update(struct.pack('<II',len(po.vertices),po.material_index));h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
  for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
  for uv in m.uv_layers:h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
  h.update(str([m.name if m else None for m in m.materials]).encode())
 elif o.type=='LIGHT':h.update(str((o.data.type,o.data.energy,tuple(o.data.color))).encode())
 elif o.type=='CAMERA':h.update(str((o.data.type,o.data.lens,o.data.ortho_scale)).encode())
 return h.hexdigest()
ctxnames={o.name for o in root.all_objects}
preserved={o.name:sig(o) for o in S.objects if o.name not in ctxnames}
legacy={o.name:sig(o) for o in bpy.data.scenes[N['legacy']].objects}
assert sum(S.objects[n].type=='MESH' for n in preserved)==699
def make_mat(name,c,rough=.85,metal=0):
 m=bpy.data.materials.new('R14 CTX | '+name);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;return m
def noise_mat(name,c0,c1,scale,bump=.015,rough=.9):
 m=make_mat(name,c0,rough);nt=m.node_tree;n=nt.nodes;l=nt.links;p=n.get('Principled BSDF')
 co=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=4;l.new(co.outputs['Object'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.17;ramp.color_ramp.elements[0].color=(*c0,1);ramp.color_ramp.elements[1].position=.83;ramp.color_ramp.elements[1].color=(*c1,1);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=bump;l.new(tex.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal']);return m
def lap(name,col):
 m=make_mat(name,col,.78);nt=m.node_tree;n=nt.nodes;l=nt.links;p=n.get('Principled BSDF')
 uv=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(uv.outputs['UV'],sep.inputs[0])
 # Periodic lap-siding seam based on metric face UV height. Approximate exterior cladding, not a measured profile.
 mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=1/.16;l.new(sep.outputs['Y'],mul.inputs[0])
 frac=n.new('ShaderNodeMath');frac.operation='FRACT';l.new(mul.outputs[0],frac.inputs[0])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
 for i,(pos,v) in enumerate([(0,.45),(.035,.65),(.10,1.0),(.86,.93),(.97,.68),(1,.42)]):
  e=ramp.color_ramp.elements[0] if i==0 else ramp.color_ramp.elements.new(pos);e.position=pos;e.color=(*(min(1,a*v) for a in col),1)
 l.new(frac.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Base Color'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.55;b.inputs['Distance'].default_value=.008;l.new(frac.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
 return m
siding=[lap('painted lap siding interpretation '+str(i),c) for i,c in enumerate([(.40,.42,.40),(.53,.49,.40),(.39,.44,.46),(.57,.56,.51),(.33,.36,.33),(.48,.40,.34)])]
pave={
 'roads':noise_mat('weathered asphalt',(.060,.060,.057),(.13,.125,.116),26,.005),
 'alleys':noise_mat('weathered alley pavement',(.145,.137,.126),(.33,.315,.29),13,.008),
 'sidewalks':noise_mat('aggregate concrete',(.39,.37,.34),(.58,.55,.49),21,.004),
 'curbs':noise_mat('curb concrete',(.40,.39,.36),(.54,.52,.48),30,.004),
 'parkways':noise_mat('mixed lawn',(.075,.115,.038),(.19,.24,.085),5,.018)
}
bark=noise_mat('fine bark',(.075,.043,.022),(.18,.115,.063),19,.012)
fol=[]
for i,(a,b) in enumerate([((.036,.086,.014),(.15,.235,.043)),((.05,.105,.025),(.21,.30,.069)),((.029,.071,.018),(.115,.195,.039)),((.06,.13,.029),(.26,.33,.084))]):
 m=noise_mat('layered leaf clusters '+str(i),a,b,11,.023,.78);p=m.node_tree.nodes.get('Principled BSDF')
 if 'Subsurface Weight' in p.inputs:p.inputs['Subsurface Weight'].default_value=.04
 fol.append(m)
trim=make_mat('neutral painted window and garage trim',(.56,.55,.49),.75);glass=make_mat('shaded contextual glazing',(.045,.065,.075),.28,.15)
door=lap('garage panel interpretation',(.37,.36,.32))
R=G['registration'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);ex=R['extent_epsg3435']
def aerialuv(v):
 p=org+nu*v[0]+wu*v[1];return ((p[0]-ex['xmin'])/(ex['xmax']-ex['xmin']),(p[1]-ex['ymin'])/(ex['ymax']-ex['ymin']))
def mesh_data(name,faces,mats,idxs=None,uvfun=None,smooth=False):
 vs=[];fs=[];mp={};ixs=[]
 for i,f in enumerate(faces):
  ids=[]
  for v in f:
   k=tuple(round(float(a),6) for a in v)
   if k not in mp:mp[k]=len(vs);vs.append(tuple(a*FT for a in k))
   ids.append(mp[k])
  if len(set(ids))<3:continue
  fs.append(tuple(ids));ixs.append(i)
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
 for ma in mats:m.materials.append(ma)
 for po,i in zip(m.polygons,ixs):
  if idxs is not None:po.material_index=idxs[i]
  po.use_smooth=smooth
 if uvfun:
  uv=m.uv_layers.new(name='R14 metric / geospatial UV')
  for po,i in zip(m.polygons,ixs):
   for j,li in enumerate(po.loop_indices):
    v=m.vertices[m.loops[li].vertex_index].co/FT;uv.data[li].uv=uvfun(v,i,j)
 return m
def up(f):
 a,b,c=np.array(f[:3]);return f if np.cross(b-a,c-a)[2]>=0 else list(reversed(f))
def replace(o,faces,mats,idxs=None,uvfun=None,smooth=False):
 old=o.data;m=mesh_data(o.name+' | R14',faces,mats,idxs,uvfun,smooth);o.data=m
 if old.users==0:bpy.data.meshes.remove(old)
 return o
def add(name,faces,col,mats,idxs=None,uvfun=None,smooth=False):
 o=bpy.data.objects.new(name,mesh_data(name,faces,mats,idxs,uvfun,smooth));col.objects.link(o);return o
terrain=next(o for o in C['terrain'].objects if o.name.startswith('CTX terrain'))
terrain_faces=[up(f) for f in G['terrain']]
replace(terrain,terrain_faces,[terrain.data.materials[0]],uvfun=lambda v,i,j:aerialuv(v));terrain['basis']='2022 ISGS 1-foot DTM NAVD88; sampled 3ft near and 8ft far; 16ft blend to preserved R12 grade interface; not survey.'
bpy.context.view_layer.update()
tv=[v.co.copy() for v in terrain.data.vertices];tp=[tuple(p.vertices) for p in terrain.data.polygons];tb=BVHTree.FromPolygons(tv,tp,all_triangles=True)
def ground(x,y):
 hit=tb.ray_cast(Vector((x*FT,y*FT,100)),Vector((0,0,-1)),200)
 return hit[0].z/FT if hit[0] is not None else 0.0
# Overlay conforming to the exact prepared terrain planes; add visible side walls at exposed curb/sidewalk/path edges.
def overlay_faces(faces,skirt):
 fs=[up(f) for f in faces]
 if skirt>0:
  edges={}
  for f in fs:
   for a,b in zip(f,f[1:]+f[:1]):
    k=tuple(sorted((tuple(round(x,5) for x in a),tuple(round(x,5) for x in b))));edges[k]=edges.get(k,0)+1
  for (a,b),cnt in edges.items():
   if cnt==1 and math.dist(a[:2],b[:2])>.02:fs.append([list(a),list(b),[b[0],b[1],b[2]-skirt],[a[0],a[1],a[2]-skirt]])
 return fs
pathcoll=bpy.data.collections.new('11 | Aerial-supported walks and garage aprons - approximate');root.children.link(pathcoll)
for k,faces in F['surfaces'].items():
 if not faces:continue
 old=next((o for o in root.all_objects if o.name.startswith('CTX '+k+' | aerial-derived outline')),None)
 ma=pave.get(k,pave['sidewalks']);skirt=.16 if k=='curbs' else .05 if k=='sidewalks' or k not in pave else 0
 fs=overlay_faces(faces,skirt)
 if old:replace(old,fs,[ma],uvfun=lambda v,i,j:(v[0]*FT,v[1]*FT));o=old
 else:o=add('R14 CTX | '+k,pathcoll=pathcoll,faces=fs,col=pathcoll,mats=[ma]) if False else add('R14 CTX | '+k,fs,pathcoll,[ma])
 o['basis']='2025 aerial interpreted plan outline; conforming to 2022 DTM terrain triangles; visualization relief, not civil design.'
base={r['id']:r for r in Q['buildings']};fits={r['id']:r for r in G['roofs']};acc={r['id']:r for r in F['accepted']}
byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
assert set(byid)==set(base)
# Roofs and walls are recreated with unchanged footprint vertices. Reject unreliable complete-building roof fits.
def inside(pt,ring):
 x,y=pt;j=len(ring)-1;hit=False
 for i in range(len(ring)):
  a=ring[i];b=ring[j]
  if ((a[1]>y)!=(b[1]>y)) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:hit=not hit
  j=i
 return hit
def in_foot(pt,r):
 return any(inside(pt,p['outer']) and not any(inside(pt,h) for h in p['holes']) for p in r['footprint'])
def outward(w,r):
 a=np.array(w[0][:2]);b=np.array(w[1][:2]);d=b-a;le=np.linalg.norm(d);u=d/le;n=np.array([u[1],-u[0]])
 return -n if in_foot((a+b)/2+n*.05,r) else n
def panel(a,b,t0,t1,z0,z1,n,off):
 a=np.asarray(a);b=np.asarray(b);u=(b[:2]-a[:2])/np.linalg.norm(b[:2]-a[:2]);p0=a[:2]+u*t0+n*off;p1=a[:2]+u*t1+n*off
 return [[*p0,z0],[*p1,z0],[*p1,z1],[*p0,z1]]
material_updates=[];garage_panels=0;updated_facades=0;roof_changes=[]
for ident,o in byid.items():
 r=base[ident];f=fits.get(ident);used=ident in acc
 srcwalls=f['walls'] if used else r['walls'];rt=[up(t) for t in (f['roof_tris'] if used else r['roof_tris'])]
 walls=[]
 for w0 in srcwalls:
  w=[list(x) for x in w0]
  # Match DTM ground; extend down modestly to avoid floating exterior walls. Roof height unchanged when fit rejected.
  w[0][2]=min(w[0][2],ground(*w[0][:2])-.06);w[1][2]=min(w[1][2],ground(*w[1][:2])-.06)
  if w[2][2]-w[1][2]<.05 or w[3][2]-w[0][2]<.05:raise RuntimeError(('wall height',ident))
  # outward-facing wall winding
  n=outward(w,r);a,b,c=np.asarray(w[:3]);cr=np.cross(b-a,c-a)[:2]
  if np.dot(n,cr)<0:w=list(reversed(w))
  walls.append(w)
 oldm=list(o.data.materials);attr=G['parcel_attributes'].get(r['address'],{});construction=attr.get('bldg_const_desc')
 ma=oldm[0]
 if construction=='Frame':
  ma=siding[ident%len(siding)];material_updates.append(ident)
 o['parcel_construction']=str(construction or 'unknown');o['wall_finish']='Painted siding is an interpretation of assessor frame construction, exact cladding/color not verified' if construction=='Frame' else 'R13 schematic facade material; actual cladding not verified'
 if attr.get('BLDGAGE') is not None:o['assessor_building_age']=int(attr['BLDGAGE'])
 def uvf(v,i,j):
  if i>=len(walls):return (v[0]*FT,v[1]*FT)
  w=walls[i];pts=np.array(w);a=pts[0,:2];b=pts[1,:2];dd=b-a
  if np.linalg.norm(dd)<.001:b=pts[2,:2];dd=b-a
  dd/=max(.0001,np.linalg.norm(dd));return (float(np.dot(np.array([v[0],v[1]])-a,dd))*FT,v[2]*FT)
 replace(o,walls+rt,[ma,oldm[1]],[0]*len(walls)+[1]*len(rt),uvf)
 o['R14_roof_basis']='DSM fitted simple roof within GIS maximum and footprint tolerances; approximate profile' if used else 'R13 roof form/height retained; DSM unsupported or conflicting, canopy contamination possible'
 if used:
  o['R14_roof_fit']=f['roof_model'];o['R14_fit_p80_ft']=f['p80_residual_ft'];o['R14_roof_max_relative_ft']=f['new_max_relative_ft'];roof_changes.append(ident)
 # Existing independently toggleable facade witness panels: preserve those below the refined roof;
 # no claim of exact opening count or placement. Regenerate only where incompatible.
 d=next((d for d in C['details'].objects if d.name.startswith('CTX facade study %d |'%ident)),None)
 if d:
  # triangulated roof BVH for local height; use nearby inset sample to check upper panels.
  rv=[];rf=[]
  for t in rt:
   i=len(rv);rv.extend(Vector(v)*FT for v in t);rf.append((i,i+1,i+2))
  roofb=BVHTree.FromPolygons(rv,rf,all_triangles=True)
  faces=[];mi=[]
  for po in d.data.polygons:
   v=[list(d.data.vertices[i].co/FT) for i in po.vertices];center=np.mean(v,axis=0);tops=[]
   for dx,dy in [(0,0),(.2,0),(-.2,0),(0,.2),(0,-.2),(.5,0),(-.5,0),(0,.5),(0,-.5)]:
    if in_foot((center[0]+dx,center[1]+dy),r):
     h=roofb.ray_cast(Vector(((center[0]+dx)*FT,(center[1]+dy)*FT,100)),Vector((0,0,-1)),200)
     if h[0] is not None:tops.append(h[0].z/FT)
   if tops and max(p[2] for p in v)>min(tops)-.35:continue
   faces.append(v);mi.append(min(1,po.material_index))
  if faces:
   replace(d,faces,[trim,glass],mi);d['basis']='Retained schematic R13 openings; incompatible panels removed against refined roof envelope; exact window/door positions unavailable'
  else:d.hide_render=True;d.hide_viewport=True
  updated_facades+=1
 # Add a single restrained alley-facing garage door study where accessory footprint and alley relation support it.
 if r['accessory_interpreted'] and r['near']:
  cen=np.mean([v for p in r['footprint'] for v in p['outer']],axis=0);toward=1 if cen[0]<133 else -1
  if abs(cen[0]-133)<30:
   options=[]
   for w in srcwalls:
    n=outward(w,r);le=math.dist(w[0][:2],w[1][:2])
    if n[0]*toward>.7 and le>9:options.append((le,w,n))
   if options:
    le,w,n=max(options,key=lambda a:a[0]);z0=max(ground(*w[0][:2]),ground(*w[1][:2]))+.05;z1=min(z0+7,min(w[2][2],w[3][2])-.6)
    if z1-z0>5:
     width=min(12,le-2);l=(le-width)/2;fr=panel(w[0],w[1],l-.18,l+width+.18,z0,z1+.12,n,.055);pa=panel(w[0],w[1],l,l+width,z0,z1,n,.075)
     g=add('R14 CTX garage door study '+str(ident),[fr,pa],C['details'],[trim,door],[0,1],uvfun=lambda v,i,j:((v[1] if abs(n[0])>.7 else v[0])*FT,v[2]*FT));g['basis']='Approximate alley-facing door study based on accessory footprint; exact opening unavailable';garage_panels+=1
# Individual tree positions fixed. Height estimates accepted only when adequate sample and plausible crown scale.
def cyl(a,b,r0,r1,n=9):
 a=Vector(a);b=Vector(b);ax=(b-a).normalized();u=ax.cross(Vector((1,0,0)))
 if u.length<.01:u=ax.cross(Vector((0,1,0)))
 u.normalize();v=ax.cross(u);v.normalize();aa=[a+r0*(math.cos(2*math.pi*i/n)*u+math.sin(2*math.pi*i/n)*v) for i in range(n)];bb=[b+r1*(math.cos(2*math.pi*i/n)*u+math.sin(2*math.pi*i/n)*v) for i in range(n)]
 return [[tuple(aa[i]),tuple(aa[(i+1)%n]),tuple(bb[(i+1)%n]),tuple(bb[i])] for i in range(n)]+[[tuple(x) for x in reversed(aa)],[tuple(x) for x in bb]]
# Reuse a fixed triangulated sphere template; irregular small lobes rather than giant low-poly crowns.
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.verts.index_update();bm.verts.ensure_lookup_table();iv=np.array([v.co[:] for v in bm.verts]);ifaces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
def lobe(c,sc,rng):
 # deterministic correlated perturbation with restrained faceting
 arr=(iv*np.array(sc))*np.array([rng.uniform(.90,1.09) for v in iv])[:,None]+np.asarray(c)
 return [[arr[j].tolist() for j in f] for f in ifaces]
treefits={r['index']:r for r in G['trees']};tree_applied=[];tree_held=[]
for i,r in enumerate(Q['trees'],1):
 o=next(o for o in C['trees'].objects if o.name.startswith('CTX tree canopy %02d |'%i));f=treefits.get(i);rad=r['radius_ft'];z=ground(r['x'],r['y']);x,y=r['x'],r['y'];hh=r['height_ft']
 if f and f['samples']>=25 and f['height_ft']>=max(10,rad*1.2) and f['height_ft']<=75:
  hh=f['height_ft'];tree_applied.append(i);basis='DSM-DTM 90th percentile canopy-height estimate; possible adjacent crown mixing'
 else:tree_held.append(i);basis='R13 approximate canopy height retained; DSM evidence missing/partial/ambiguous'
 rng=random.Random(142025+i);faces=cyl((x,y,z-.05),(x,y,z+hh*.53),max(.3,min(.95,rad*.045)),.16);mi=[0]*len(faces)
 # canopy base raised on taller mature trees; maintain inferred radius and trunk coordinates.
 near=math.hypot(x-43,y-16)<150;count=42 if near else 26
 for j in range(7 if near else 5):
  ang=math.tau*j/(7 if near else 5)+rng.uniform(-.3,.3);d=rad*rng.uniform(.38,.60);end=(x+math.cos(ang)*d,y+math.sin(ang)*d,z+hh*rng.uniform(.60,.77));fs=cyl((x,y,z+hh*rng.uniform(.33,.48)),end,max(.13,rad*.027),.055,7);faces.extend(fs);mi.extend([0]*len(fs))
 for j in range(count):
  a=rng.uniform(0,math.tau);u=rng.uniform(0,1);dist=rad*.69*math.sqrt(u);frac=rng.uniform(.55,.87);sh=math.sqrt(max(.12,1-((frac-.73)/.25)**2));dist*=sh
  lr=rad*rng.uniform(.21,.37);rz=min(hh*.17,rad*rng.uniform(.27,.44));cz=min(z+hh-rz,z+hh*frac);cen=(x+math.cos(a)*dist,y+math.sin(a)*dist,cz)
  fs=lobe(cen,(lr,lr*rng.uniform(.80,1.1),rz),rng);faces.extend(fs);mi.extend([1+j%4]*len(fs))
 # small top lobe ensures the measured canopy envelope is represented without placing a giant sphere.
 fs=lobe((x,y,z+hh-min(hh*.10,rad*.25)),(rad*.23,rad*.25,min(hh*.10,rad*.25)),rng);faces.extend(fs);mi.extend([2]*len(fs))
 replace(o,faces,[bark,*fol],mi,smooth=True);o['R14_height_ft']=hh;o['R14_height_basis']=basis;o['R14_ground_ft']=z;o['basis']='Aerial-interpreted trunk/plan center and crown radius; procedural deciduous canopy, species and precise branching unknown'
# Cameras: preserve all six R13 locations/compositions. Add two supplementary roof and rear context views.
def cam(name,pos,target,lens):
 d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);C['cams'].objects.link(o);o.location=Vector(pos)*FT;o.rotation_euler=(Vector(target)*FT-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.05;d.clip_end=1000;return o.name
cams=dict(N['cameras'])
cams['CTX07_Rooftop_Relationship']=cam('R14 CTX | 07 rooftop relationship',(76,-12,50),(48,31,19),27)
cams['CTX08_Rear_Elevated']=cam('R14 CTX | 08 rear elevated context',(123,42,76),(50,17,15),33)
S.name='01 | Phase1 Nov25 - R14 refined neighborhood context';S['revision']='BL-R14-CTX-R02';S['scope']='R13 project retained, DTM/DSM-supported context refinement. All design/installation holds remain.'
t=bpy.data.texts.new('R14 | Source qualifications');t.write('R14 refines context only. ISGS 2022 DTM/DSM 1ft raster, Cook County DEM corroboration, parcel construction attributes and 2025 aerial. Accepted roof fits bounded by source footprint and GIS max; rejected fits retain R13. Frame siding interpretation is not proof of actual cladding. Canopy height estimates mixed with adjacent crown, positions fixed. Street photos unavailable (403/429). Roads and walks approximate; no survey or civil approval. Architecture/fixtures/materials/lighting and PL-R03 unchanged.')
assert all(sig(S.objects[n])==h for n,h in preserved.items())
assert all(sig(bpy.data.scenes[N['legacy']].objects[n])==h for n,h in legacy.items())
assert len([i for i in bpy.data.images if i.source=='FILE'])==29 and all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert not bpy.data.libraries
S.camera=S.objects[cams['CTX02_Corner']]
dest=O/'Cullom_Phase1_R14_Context_Final.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
(O/'R14_preservation.json').write_text(json.dumps({'architecture_and_noncontext':preserved,'legacy':legacy},indent=2))
receipt={'file':dest.name,'sha256':sha(dest),'source_R13_sha256':N['sha256'],'scene':S.name,'legacy':N['legacy'],'cameras':cams,'preserved_architectural_meshes':699,'preserved_noncontext_objects':len(preserved),'preserved_legacy_objects':len(legacy),'context_meshes':sum(o.type=='MESH' for o in root.all_objects),'building_count':len(byid),'roof_fit_applied':len(roof_changes),'roof_fit_ids':roof_changes,'roof_candidates_rejected':len(F['rejected']),'frame_interpretations':len(material_updates),'frame_ids':material_updates,'tree_height_applied':tree_applied,'tree_height_held':tree_held,'garage_door_studies':garage_panels,'updated_facade_studies':updated_facades,'hardscape_segments':sum(k not in pave and bool(v) for k,v in F['surfaces'].items()),'packed_images':29,'external_libraries':0,'source_quality':G['quality'],'architectural_changes':'None; no new controlling evidence for prior design/installation holds.'}
(O/'R14_build_receipt.json').write_text(json.dumps(receipt,indent=2));print('SAVED R14',dest.stat().st_size,receipt['sha256'],'roof',len(roof_changes),'frame',len(material_updates),'trees',len(tree_applied),'paths',receipt['hardscape_segments'],flush=True)

