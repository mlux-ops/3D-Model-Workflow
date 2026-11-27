import bpy,bmesh,pathlib,json,math,hashlib,collections,numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R05'; Q=json.loads((O/'correction_geometry.json').read_text()); G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text()); R=json.loads((P/'delivery_R04'/'R04_build_receipt.json').read_text())
S=bpy.data.scenes[R['new_scene']];L=bpy.data.scenes[R['legacy_scene']];bpy.context.window.scene=S; bpy.context.view_layer.update()
S.name='01 | Phase1 Nov25 - R05 refinement';IN=.0254;changes=[]
def getm(prefix):return next(m for m in bpy.data.materials if m.name.startswith(prefix))
white=getm('R04 | PT-01');ceil=getm('R04 | PT-02');ext=getm('R04 | FC warm');con=getm('R04 | Concrete');oak=getm('R04 | White oak');tile=getm('R04 | ID porcelain');metal=getm('R04 | Blackened');glass=getm('R04 | Clear glazing');porc=getm('R04 | Kohler white vitreous');mirror=getm('R04 | Neutral reflective')
def coll(prefix):return next(c for c in S.collection.children if c.name.startswith(prefix))
def sub(k,prefix):return next(c for c in S.collection.children if c.name.startswith({'P1_LL':'01 |','P1_1F':'02 |','P1_2F':'03 |','P1_RF':'04 |'}[k])).children.get(prefix+' | '+k)
def mesh(name,vs,fs,c,materials,mi=None,source=''):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update()
 ob=bpy.data.objects.new(name,m);c.objects.link(ob)
 for ma in materials:m.materials.append(ma)
 if mi is not None:
  for f,i in zip(m.polygons,mi):f.material_index=i
 uv=m.uv_layers.new(name='R04 source scale')
 for f in m.polygons:
  sc=m.materials[f.material_index].get('source_uv_scale_per_in',[.025,.025]);n=f.normal
  for i in f.loop_indices:
   x,y,z=m.vertices[m.loops[i].vertex_index].co/IN; a,b=(x,y) if abs(n.z)>.6 else (y,z) if abs(n.x)>.6 else (x,z);uv.data[i].uv=(a*sc[0],b*sc[1])
 ob['source_basis']=source;return ob
def prism(name,parts,z0,z1,c,ma,source=''):
 if not parts:return
 vs=[];fs=[];vmap={}
 def ix(x,y,z):
  a=tuple(round(v,7) for v in (x,y,z))
  if a not in vmap:vmap[a]=len(vs);vs.append(tuple(v*IN for v in a))
  return vmap[a]
 for p in parts:
  for t in p['triangles']:
   a,b,c0=t;cross=(b[0]-a[0])*(c0[1]-a[1])-(b[1]-a[1])*(c0[0]-a[0])
   if abs(cross)<1e-9:continue
   if cross<0:t=[a,c0,b]
   fs.append(tuple(ix(x,y,z1) for x,y in t));fs.append(tuple(ix(x,y,z0) for x,y in reversed(t)))
  for j,ring in enumerate([p['outer']]+p['holes']):
   a=sum(ring[i][0]*ring[(i+1)%len(ring)][1]-ring[(i+1)%len(ring)][0]*ring[i][1] for i in range(len(ring)))
   if (a>0)!=(j==0):ring=list(reversed(ring))
   for a,b in zip(ring,ring[1:]+ring[:1]):
    f=(ix(*a,z0),ix(*b,z0),ix(*b,z1),ix(*a,z1))
    if len(set(f))==4:fs.append(f)
 return mesh(name,vs,fs,c,[ma],source=source)
def rect(r):
 a,b,c,d=r;return [{'outer':[(a,b),(c,b),(c,d),(a,d)],'holes':[],'triangles':[[(a,b),(c,b),(c,d)],[(a,b),(c,d),(a,d)]]}]
def box(name,r,z0,z1,c,ma,source=''):return prism(name,rect(r),z0,z1,c,ma,source)
# Delete only geometrically degenerate polygons from the new CAD scene. Preserve R03, all valid faces, UVs and dimensions.
print('START mesh cleanup',flush=True)
for ob in list(S.objects):
 if ob.type!='MESH' or not ob.data.polygons:continue
 bad=[f.index for f in ob.data.polygons if f.area<1e-13 or len(set(f.vertices))<3]
 if not bad:continue
 if ob.data.users>1:ob.data=ob.data.copy()
 print('Cleaning',ob.name,len(bad),flush=True)
 # Reconstruct only the six affected CAD meshes with filtered polygon lists.
 # Preserve vertices, material slots and loop UV coordinates.
 src=ob.data
 keep=[f for f in src.polygons if f.index not in set(bad)]
 verts=[tuple(v.co) for v in src.vertices]
 faces=[tuple(f.vertices) for f in keep]
 dst=bpy.data.meshes.new(src.name+' R05 cleaned')
 dst.from_pydata(verts,[],faces);dst.update()
 for ma in src.materials:dst.materials.append(ma)
 for f,g in zip(dst.polygons,keep):f.material_index=g.material_index
 for layer in src.uv_layers:
  uv=dst.uv_layers.new(name=layer.name)
  for f,g in zip(dst.polygons,keep):
   for a,b in zip(f.loop_indices,g.loop_indices):uv.data[a].uv=layer.data[b].uv
 ob.data=dst
 changes.append({'type':'zero-area polygon removal','object':ob.name,'faces_removed':len(bad)})
# Grade is a site context plane, not a surveyed solid; remove the entire lower footprint from it.
print('START grade',flush=True)
old=S.objects.get('Grade datum | presentation plane')
if old:
 old.hide_render=True;old.hide_set(True);old['superseded']='R05 footprint-cut grade'
prism('R05 | Grade datum with basement void',Q['grade'],-2,0,coll('06 |'),con,'R04 grade rectangle minus exact A101 lower level extents; no survey or excavation claim')
changes.append({'type':'grade interference','removed_footprint':G['lower_level_extent_in']})
# Continuous cladding face material on slab perimeter and roof band; no added thickness or changed footprint.
for k in ['P1_1F','P1_2F']:
 ob=S.objects[k+' | finished slab and underside'];m=ob.data
 idx=next((i for i,x in enumerate(m.materials) if x==ext),None)
 if idx is None:m.materials.append(ext);idx=len(m.materials)-1
 count=0
 # Classify perimeter vertical faces by midpoint against the source body polygon segments.
 ring=G['body'][0]['outer']
 def dist(x,y,a,b):
  dx=b[0]-a[0];dy=b[1]-a[1];t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/max(dx*dx+dy*dy,1e-10)));return math.hypot(x-a[0]-t*dx,y-a[1]-t*dy)
 for f in m.polygons:
  if abs(f.normal.z)>.1:continue
  x,y,z=f.center/IN
  if min(dist(x,y,a,b) for a,b in zip(ring,ring[1:]+ring[:1]))<.03:
   f.material_index=idx;count+=1
   uv=m.uv_layers.get('R04 source scale')
   for l in f.loop_indices:
    vx,vy,vz=m.vertices[m.loops[l].vertex_index].co/IN
    uv.data[l].uv=((vy if abs(f.normal.x)>.6 else vx)*.03125,vz*.03125)
 changes.append({'type':'cladding continuity','object':ob.name,'faces':count})
# Wet-zone finish studies are clipped to drawing-derived room bounds, preserving structural slabs.
def wetmat(tex):
 if tex==156:return tile
 ma=tile.copy();ma.name='R05 | Native finish study %d'%tex
 im=next((i for i in bpy.data.images if i.name.startswith('SU %03d |'%tex)),None)
 if im:
  for n in ma.node_tree.nodes:
   if n.type=='TEX_IMAGE':n.image=im
  ma['source_material_id']=tex
 return ma
for w in Q['wet']:
 k=w['level'];z=G['levels'][k]['elev'][0]
 ob=prism('R05 | '+w['name']+' wet floor',w['parts'],z+.005,z+.035,sub(k,'Slabs and finishes'),wetmat(w['tex']),'CAD room outline clipped to source slab and wall contours; finish visualization only, tile SKU/assembly/threshold held')
 if ob:changes.append({'type':'wet finish','room':w['name'],'area_sf':w['area_sf'],'source_material_id':w['tex']})
# Full-height window guard intent expressly called out in A103. Thin transparent planar studies only.
for w in G['levels']['P1_2F']['windows']:
 if w['mark'] not in ('W203','W207'):continue
 a,b=w['start'],w['end'];f=w['fixed'];axis=w['axis'];z=w['sill'];dep=w['depth']
 if axis=='y':rr=[f+dep+.1,a+.8,f+dep+.48,b-.8]
 else:rr=[a+.8,f+dep+.1,b-.8,f+dep+.48]
 ob=box('R05 | '+w['mark']+' fall protection study',rr,z,z+42,sub('P1_2F','Walls and openings'),glass,'A103 explicit guard / opening limiter hold. 42in visual study; no attachment, rail engineering or approved type.')
 ob['coordination_status']='Guard design and window operation held; not code certification.'
# Add visible millwork reveals without changing source outline: narrow recessed visual seams, no production dimensions.
for rec in G['cabinetry']:
 if not rec['centers']:continue
 k=rec['level'];r=rec['rect'];z=G['levels'][k]['elev'][0]; c=sub(k,'Cabinetry and fixtures')
 # Front face away from adjacent wall per source symbol orientation.
 y=r[3]+.015 if k=='P1_2F' and 'Bath 2' in rec['name'] else r[1]-.04
 if 'Primary' in rec['name']:y=r[3]+.015
 if 'Lower' in rec['name']:y=r[1]-.04
 for x in [r[0]+(r[2]-r[0])*i/len(rec['centers']) for i in range(1,len(rec['centers']))]:
  box('R05 | '+rec['name']+' cabinet reveal',[x-.035,y,x+.035,y+.025],z+4,z+25,c,metal,'Visual seam on source-based cabinet, not fabrication')
# Source furniture carried as rigid, scale-preserving assemblies only when the target CAD symbol envelope can be checked.
# Bedroom furnishing blocks from R03 retained in legacy scene; do not blindly transplant into revised rooms.
# Light and cameras: fix blocked basement viewpoint and give all inspection views meaningful compositions.
cams=R['cameras'].copy()
def cam(k,pos,target,lens=24):
 ob=S.objects[cams[k]];ob.location=Vector(pos)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.lens=lens
cam('01_Exterior',(-300,-435,320),(440,195,168),35)
cam('02_Roof',(890,-145,815),(455,197,330),37)
cam('03_Kitchen',(387,179,128),(277,277,104),23)
cam('04_Stair',(479,183,127),(489,291,125),24)
cam('05_Living',(674,113,130),(459,227,105),23)
cam('06_PrimaryBath',(282,227,251),(231,257,221),19)
cam('07_HallBath',(530,116,247),(510,67,220),18)
cam('08_LL_Bath',(625,246,0),(619,283,-25),18)
cam('09_LL_Rec',(330,112,0),(515,205,-16),24)
# Add primary suite and powder cameras inside the room footprints.
def extra(k,name,pos,target,lens):
 ca=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,ca);coll('07 |').objects.link(ob);ob.location=Vector(pos)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ca.lens=lens;ca.clip_start=.015;ca.clip_end=300;cams[k]=ob.name
extra('13_PrimaryBedroom','13 | Primary bedroom CAD coordination',(302,137,252),(216,112,221),23)
extra('14_Powder','14 | Powder CAD coordination',(576,302,126),(572,265,99),17)
extra('15_PrimaryVanity','15 | Primary vanity exact Kohler',(244,250,250),(242,211,220),20)
def light(name,loc,target,power,size):
 ca=bpy.data.lights.new(name,'AREA');ca.energy=power;ca.size=size*IN;ca.shape='DISK';ca.color=(1,.96,.91);ob=bpy.data.objects.new(name,ca);coll('07 |').objects.link(ob);ob.location=Vector(loc)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ob['purpose']='Temporary inspection illumination, not lighting fixture layout'
light('R05 | Primary bedroom fill',(245,128,294),(245,108,202),145,60)
light('R05 | Powder fill',(575,302,174),(575,280,83),75,28)
light('R05 | Primary vanity fill',(241,231,291),(240,210,216),85,42)
# Install no unverified TOTO or Brizo meshes. Keep the verified drawing envelopes and source hold metadata.
hold=coll('09 |')
for w in Q['wc']:
 ob=bpy.data.objects.new('R05 | '+w['name']+' - fixture coordination',None);hold.objects.link(ob);ob.empty_display_type='CUBE';ob.empty_display_size=.1;ob.location=Vector((*w['anchor'],G['levels'][w['level']]['elev'][0]))*IN;ob['nominal_envelope_in']=json.dumps([w['width'],w['depth']]);ob['fit_study']=json.dumps(w);ob['status']='2D envelope check only. Actual TOTO geometry and carrier/rough-in held.'
S['inspection_cameras']=json.dumps(cams);S.camera=S.objects[cams['01_Exterior']]
S.render.resolution_x=1600;S.render.resolution_y=1080;S.cycles.samples=32;S.cycles.use_denoising=True;S.render.filepath='//inspection/'
S['revision']='BL-R05';S['scope']='Reduced Nov25 CAD-derived schematic design-development scene; not construction, complete interiors or verified installation. R03 legacy retained. PL-R03 unchanged.'
t=bpy.data.texts.new('R05 | Corrections and hold record');t.write(json.dumps({'changes':changes,'wc_fit_studies':Q['wc'],'remaining_holds':R['holds'],'additional_holds':['Roof opening and threshold: A104 continuous cut and unresolved H3 threshold; do not invent bifold opening.','Rear stair landing width explicitly owner/A hold.','A103 guards are visual studies, not engineered.','TOTO native family extraction pending; no 2D DXF represented as 3D.','Unverified Brizo placement and geometry held.']},indent=2))
print('START pack and save',flush=True)
bpy.context.view_layer.update();bpy.ops.file.pack_all()
dest=O/'Cullom_Phase1_Refined_R05.blend';bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
receipt={'revision':'R05','file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R04_sha256':hashlib.sha256((P/'delivery_R04'/R['file']).read_bytes()).hexdigest(),'scene':S.name,'legacy':L.name,'changes':changes,'wc':Q['wc'],'cameras':cams,'source_holds':R['holds']}
(O/'R05_refinement_receipt.json').write_text(json.dumps(receipt,indent=2));print('R05 SAVED',dest.stat().st_size,receipt['sha256'],changes,flush=True)

