import bpy, json, pathlib, hashlib, math, shutil, struct
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R11'
N=json.loads((P/'delivery_R10/R10_refinement_receipt.json').read_text()); Q=json.loads((O/'R11_geometry.json').read_text())
G=json.loads((P/'delivery_R04/phase1_schematic_geometry.json').read_text())
IN=.0254
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'delivery_R10'/N['file'])==N['sha256']==Q['source_R10_sha256']
S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']];bpy.context.window.scene=S;bpy.context.view_layer.update()
old=S.objects['P1_1F | finished slab and underside']
def mesh_signature(ob):
    m=ob.data; h=hashlib.sha256()
    h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
    for po in m.polygons:
        h.update(struct.pack('<II',len(po.vertices),po.material_index))
        h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
    for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
    for uv in m.uv_layers:
        h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
    h.update(json.dumps([x.name if x else None for x in m.materials]).encode())
    h.update(np.asarray(ob.matrix_world,dtype='<f8').tobytes())
    h.update(str((ob.hide_render,ob.hide_viewport,ob.hide_get(),sorted(c.name for c in ob.users_collection))).encode())
    return h.hexdigest()
before={ob.name:mesh_signature(ob) for ob in S.objects if ob.type=='MESH'}
# Source geometry must match the actual R10 slab; verify top area and datum before rebuilding just that mesh.
def top_area(ob):
    top=64*IN
    m=ob.data;return sum(po.area for po in m.polygons if all(abs(m.vertices[i].co.z-top)<2e-5 for i in po.vertices))/IN**2
assert np.max(np.abs(np.asarray(old.matrix_world)-np.eye(4)))<1e-8
assert abs(top_area(old)-Q['rear']['original_slab_area_sq_in'])<.2, (top_area(old),Q['rear']['original_slab_area_sq_in'])
assert abs(min(v.co.z for v in old.data.vertices)/IN-45)<.001
assert abs(max(v.co.z for v in old.data.vertices)/IN-64)<.001
mats=list(old.data.materials);assert len(mats)==4 and mats[0].name.startswith('R04 | White oak') and mats[1].name.startswith('R04 | Concrete') and mats[2].name.startswith('R04 | PT-02') and mats[3].name.startswith('R04 | FC warm')
vs=[];fs=[];mi=[];mp={}
def ix(x,y,z):
    p=tuple(round(v,7) for v in (x,y,z))
    if p not in mp:mp[p]=len(vs);vs.append(tuple(v*IN for v in p))
    return mp[p]
def dist(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/max(dx*dx+dy*dy,1e-10)))
    return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
for p in Q['rear']['floor']:
    for t in p['triangles']:
        a,b,d=t;cr=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
        if abs(cr)<1e-9:continue
        if cr<0:t=[a,d,b]
        fs.append(tuple(ix(x,y,64) for x,y in t));mi.append(0)
        fs.append(tuple(ix(x,y,45) for x,y in reversed(t)));mi.append(2)
    for j,r in enumerate([p['outer']]+p['holes']):
        area=sum(r[i][0]*r[(i+1)%len(r)][1]-r[(i+1)%len(r)][0]*r[i][1] for i in range(len(r)))
        if (area>0)!=(j==0):r=list(reversed(r))
        for a,b in zip(r,r[1:]+r[:1]):
            f=(ix(*a,45),ix(*b,45),ix(*b,64),ix(*a,64))
            if len(set(f))!=4:continue
            x,y=(a[0]+b[0])/2,(a[1]+b[1])/2;ring=G['body'][0]['outer']
            mat=3 if min(dist(x,y,a,b) for a,b in zip(ring,ring[1:]+ring[:1]))<.03 else 1
            fs.append(f);mi.append(mat)
m=bpy.data.meshes.new('R11 | S-101/A102 rear well corrected slab');m.from_pydata(vs,[],fs);m.update()
for ma in mats:m.materials.append(ma)
for po,i in zip(m.polygons,mi):po.material_index=i
uv=m.uv_layers.new(name='R04 source scale')
for f in m.polygons:
    sc=m.materials[f.material_index].get('source_uv_scale_per_in',[.025,.025]);n=f.normal
    for i in f.loop_indices:
        x,y,z=m.vertices[m.loops[i].vertex_index].co/IN;u,v=(x,y) if abs(n.z)>.6 else (y,z) if abs(n.x)>.6 else (x,z);uv.data[i].uv=(u*sc[0],v*sc[1])
old.data=m
old['source_basis']='A102 CAD line 148 + S-101 21E/224/2A1 (Nov23), extend existing void to inner wall at x732.7; R11 removes only remaining 552.74472 sq in.'
old['coordination_status']='Source-supported opening geometry; framing, landing, guard, headroom and actual threshold remain held.'
assert abs(top_area(old)-Q['rear']['new_slab_area_sq_in'])<.2
# Hidden edit-ready geometry witnesses, not construction components; no default render impact.
hold=next(c for c in S.collection.children if c.name.startswith('09 |'))
c=bpy.data.collections.new('R11 | Coordination witnesses - NOT installation');hold.children.link(c)
def wire(name,pts,edges,status):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(x*IN for x in p) for p in pts],edges,[]);mesh.update()
    o=bpy.data.objects.new(name,mesh);c.objects.link(o);o.display_type='WIRE';o.show_in_front=True;o['coordination_status']=status
    return o
def rect(name,r,z,status):
    a,b,d,e=r;return wire(name,[(a,b,z),(d,b,z),(d,e,z),(a,e,z)],[(0,1),(1,2),(2,3),(3,0)],status)
rect('R11 | C01 removed slab strip witness',Q['rear']['extension_rect_in'],64.05,'Actual removed slab area; A102 148 / S-101 21E, 224, 2A1.')
r=Q['rear']['landing_measurement'];y=r['section_y_in'];z=64.05
wire('R11 | C02 drawn landing 31.744in - HOLD',[(r['partition_face_x_in'],y,z),(r['top_riser_x_in'],y,z)],[(0,1)],'Measured CAD midwidth clear distance, not approved. Source note 36in, reconcile datum; no wall moved.')
w=Q['W206']['opening'];yp=w['fixed']+w['depth']+.05
for rec in Q['W206']['mirror_envelopes']:
    a,b=rec['mirror_x_in'];z0,z1=[190+v for v in rec['mirror_aff_in']]
    wire('R11 | C05 W206 mirror envelope %d - HOLD'%rec['index'],[(a,yp,z0),(b,yp,z0),(b,yp,z1),(a,yp,z1)],[(0,1),(1,2),(2,3),(3,0)],'MR-01 24x36 nominal at basin center; no verified mounting. '+json.dumps(rec))
rect('R11 | C08 shower substrate recess witness - HOLD',Q['shower']['drawn_bounds_in'],188.5,'S-102 1B0/20C calls -1.5in recess, but 72x42 source note differs from drawn footprint. Not actual structural cut or receptor.')
c.hide_render=True;c.hide_viewport=True
# Preserve all original current-scene mesh objects and materials except exact slab replacement.
after={ob.name:mesh_signature(ob) for ob in S.objects if ob.type=='MESH' and ob.name in before}
diff=[name for name,digest in before.items() if after.get(name)!=digest]
assert diff==[old.name], diff
S.name='01 | Phase1 Nov25 - R11 coordinated design development';S['revision']='BL-R11';S['scope']='Source-supported design development, rear slab opening corrected; unapproved installation/design options held. Not construction or procurement release.'
register=(O/'COORDINATION_REGISTER_R11.md').read_text(encoding='utf8')
T=bpy.data.texts.new('R11 | Consolidated coordination register');T.write(register)
S.camera=S.objects[N['cameras']['01_Exterior']];S.render.filepath='//inspection/'
bpy.context.view_layer.update()
dest=O/'Cullom_Phase1_Refined_R11.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
# Save a before/after signature baseline for independent reopen.
(O/'R11_mesh_signature_baseline.json').write_text(json.dumps({'unchanged_R10_mesh_signatures':{k:v for k,v in before.items() if k!=old.name},'R11_slab_signature':mesh_signature(old),'witness_names':sorted(o.name for o in c.objects)},indent=2),encoding='utf8')
changed_views=['01_Exterior','05_Living','10_1F_Cutaway','20_RearStair']
rd=O/'inspection';rd.mkdir(exist_ok=True)
for k in N['cameras']:
    if k not in changed_views:shutil.copy2(P/'delivery_R10'/'inspection'/(k+'.png'),rd/(k+'.png'))
R={'file':dest.name,'sha256':sha(dest),'source_R10_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'cameras':N['cameras'],'changes':[{'class':'source-supported slab void extension','object':old.name,'removed_area_sqft':Q['rear']['removed_area_sqft'],'wall_overlap_sq_in':Q['rear']['wall_overlap_sq_in']},{'class':'hidden coordination witnesses','names':sorted(o.name for o in c.objects)}],'remaining_holds':N['remaining_holds'],'render_updates':changed_views,'unchanged_current_meshes':len(before)-1,'pricing_preserved':17832,'default_scene_changes':'Only 1F slab mesh; five hidden wire witnesses and register metadata. No wall/fixture/level changes.'}
(O/'R11_refinement_receipt.json').write_text(json.dumps(R,indent=2),encoding='utf8')
print('R11 SAVED',dest.stat().st_size,R['sha256'],'unchanged meshes',len(before)-1,'top area',top_area(old),flush=True)

