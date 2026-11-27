import bpy,pathlib,json,hashlib,struct,shutil,math
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R12'
N=json.loads((P/'delivery_R11/R11_refinement_receipt.json').read_text());Q=json.loads((O/'BATH2_OPTION_GEOMETRY_R12.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'delivery_R11'/N['file'])==N['sha256']==Q['source_R11_sha256']
S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']];bpy.context.window.scene=S;bpy.context.view_layer.update()
IN=.0254
def sig(ob):
 m=ob.data;h=hashlib.sha256();h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
 for po in m.polygons:
  h.update(struct.pack('<II',len(po.vertices),po.material_index));h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
 for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
 for uv in m.uv_layers:
  h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
 h.update(json.dumps([x.name if x else None for x in m.materials]).encode())
 h.update(np.asarray(ob.matrix_world,dtype='<f8').tobytes());h.update(str((ob.hide_render,ob.hide_viewport,ob.hide_get(),sorted(c.name for c in ob.users_collection))).encode());return h.hexdigest()
before={o.name:sig(o) for o in S.objects if o.type=='MESH'}
top=S.objects['Bath 2 double vanity | quartzite worktop']; bowl=S.objects['Bath 2 double vanity | Kohler Verticyl 2']
assert bowl.get('product_code')=='K-2882-0' and bowl.data.get('source_sha256')
assert np.max(np.abs(np.asarray(top.matrix_world)-np.eye(4)))<1e-8
assert abs(bowl.location.x/IN-Q['right_baseline']['center'][0])<.0002
assert abs(bowl.location.y/IN-Q['right_baseline']['center'][1])<.0002
z0=min(v.co.z for v in top.data.vertices)/IN;z1=max(v.co.z for v in top.data.vertices)/IN
assert abs(z0-224.75)<.001 and abs(z1-226)<.001
mats=list(top.data.materials);mi0={p.material_index for p in top.data.polygons};assert len(mi0)==1
mi0=next(iter(mi0))
hold=next(c for c in S.collection.children if c.name.startswith('09 |'));c=bpy.data.collections.new('R12 | BATH2 option B - NOT APPROVED - swap two objects');hold.children.link(c)
# Keep the actual manufacturer's topology, rotation, material, units and elevation. Only rigid translation.
alt=bowl.copy();alt.name='R12 | Bath2 option B exact K-2882-0 right basin';c.objects.link(alt)
alt.location.x+=Q['right_shift_x_in']*IN;alt['coordination_status']='UNAPPROVED candidate only; rigid translation, shared exact manufacturer mesh. Original right bowl must be hidden to view.'
alt['replaces_in_option_only']=bowl.name
vs=[];fs=[];mp={}
def idx(x,y,z):
 k=tuple(round(v,7) for v in (x,y,z))
 if k not in mp:mp[k]=len(vs);vs.append(tuple(v*IN for v in k))
 return mp[k]
for part in Q['top']:
 for t in part['triangles']:
  a,b,d=t;cross=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);t=t if cross>0 else [a,d,b]
  fs.append(tuple(idx(x,y,z1) for x,y in t));fs.append(tuple(idx(x,y,z0) for x,y in reversed(t)))
 for j,r in enumerate([part['outer']]+part['holes']):
  signed=sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))
  if (signed>0)!=(j==0):r=list(reversed(r))
  for a,b in zip(r,r[1:]+r[:1]):fs.append((idx(*a,z0),idx(*b,z0),idx(*b,z1),idx(*a,z1)))
me=bpy.data.meshes.new('R12 | Bath2 schematic top - shifted original cutout');me.from_pydata(vs,[],fs);me.update()
for m in mats:me.materials.append(m)
for po in me.polygons:po.material_index=mi0
uv=me.uv_layers.new(name=top.data.uv_layers.active.name)
for f in me.polygons:
 sc=me.materials[f.material_index].get('source_uv_scale_per_in',[.025,.025]);n=f.normal
 for i in f.loop_indices:
  x,y,z=me.vertices[me.loops[i].vertex_index].co/IN;u,v=(x,y) if abs(n.z)>.6 else (y,z) if abs(n.x)>.6 else (x,z);uv.data[i].uv=(u*sc[0],v*sc[1])
at=bpy.data.objects.new('R12 | Bath2 option B alternate schematic quartz worktop',me);c.objects.link(at)
at['coordination_status']='UNAPPROVED schematic cutout translation, not exact fabrication template or cabinet support detail. Original worktop must be hidden to view.'
at['replaces_in_option_only']=top.name
at['source_basis']='R11 existing vanity top CAD-derived perimeter and original left cutout unchanged; right cutout rigidly shifted +6.6415in X.'
def wire(name,pts,edges,status):
 m=bpy.data.meshes.new(name);m.from_pydata([tuple(x*IN for x in p) for p in pts],edges,[]);m.update()
 o=bpy.data.objects.new(name,m);c.objects.link(o);o.display_type='WIRE';o.show_in_front=True;o['coordination_status']=status;return o
# Existing R11 nominal mirror AFF datum retained solely for witness. Faucet plan witness is at countertop datum, NOT a height.
yp=Q['wall_plane_y']+.05;d=Q['right_option'];a,b=d['mirror_x']
wire('R12 | right MR01 mirror envelope - unapproved',[(a,yp,233.2),(b,yp,233.2),(b,yp,269.2),(a,yp,269.2)],[(0,1),(1,2),(2,3),(3,0)],'24x36 existing MR01, 0.88in nominal jamb gap; elevation inherited R11 witness only; attachment and sash operation held.')
a,b=d['trim_x'];x=d['center'][0];y=Q['wall_plane_y'];z=226.05
wire('R12 | Vettis 14in trim span and 8.5in reach PLAN witness',[(a,y,z),(b,y,z),(x,y,z),(x,d['spout_tip_plan_y'],z)],[(0,1),(2,3)],'PLAN-ONLY dimensional witness. Brizo T65886LF-NK-ECO Rev B; 14in overall width, 8.5in reach. Not faucet height or exact CAD.')
for i,x in enumerate(d['hole_centers_x']):
 wire('R12 | Vettis nominal bore %d PLAN witness'%(i+1),[(x-.75,y,z),(x+.75,y,z)],[(0,1)],'1.5in bore diameter; 4in nominal adjacent centers from Brizo installation 92167 Rev F. Plan witness only; no bore made, exact rough-in held.')
c.hide_render=True;c.hide_viewport=True
bpy.context.view_layer.update()
assert all(sig(S.objects[n])==h for n,h in before.items())
assert alt.data==bowl.data and abs((alt.location.x-bowl.location.x)/IN-Q['right_shift_x_in'])<.0002
S.name='01 | Phase1 Nov25 - R12 coordinated design development';S['revision']='BL-R12';S['scope']='R11 unchanged default architecture; new hidden Bath2 option B based on exact selected manufacturer trim dimensions. NOT installation or construction.'
reg=(O/'COORDINATION_ADDENDUM_R12.md').read_text(encoding='utf8')
T=bpy.data.texts.new('R12 | Bath2 candidate and outstanding decisions');T.write(reg)
dest=O/'Cullom_Phase1_Refined_R12.blend';assert not dest.exists();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
(O/'R12_preservation_signatures.json').write_text(json.dumps({'R11_meshes':before,'new_meshes':{o.name:sig(o) for o in c.objects}},indent=2),encoding='utf8')
rd=O/'inspection';rd.mkdir(exist_ok=True)
for k in N['cameras']:shutil.copy2(P/'delivery_R11'/'inspection'/(k+'.png'),rd/(k+'.png'))
R={'file':dest.name,'sha256':sha(dest),'source_R11_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'cameras':N['cameras'],'render_updates':[],'unchanged_current_meshes':len(before),'new_hidden_objects':sorted(o.name for o in c.objects),'original_top':top.name,'original_right_bowl':bowl.name,'alternative_top':at.name,'alternative_right_bowl':alt.name,'alternative_collection':c.name,'remaining_holds':N['remaining_holds'],'pricing_preserved':17832,'default_scene_changes':'None. All 23 R11 inspection images retained. Option-only rigid right basin and schematic cutout relocation, nominal mirror/trim/bore witnesses.'}
(O/'R12_refinement_receipt.json').write_text(json.dumps(R,indent=2),encoding='utf8')
print('R12 SAVED',dest.stat().st_size,R['sha256'],len(before),'preserved meshes',len(c.objects),'new hidden meshes',flush=True)

