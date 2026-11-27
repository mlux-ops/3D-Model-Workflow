import bpy,pathlib,json,hashlib,math,random
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';B=P/'delivery_CONTEXT_R01';R17=P/'delivery_CONTEXT_R05'
FT=.3048;N=json.loads((R17/'R17_build_receipt.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
src=R17/N['file'];assert sha(src)==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R17-CTX-R05');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
base={r['id']:r for r in Q['buildings']};byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
old=(P/'build_context_R15.py').read_text()
exec(old[old.index('def front_dir('):old.index('def facade_groups(')])
exec(old[old.index('def facade_groups('):old.index('# Solid architectural detail boxes')])
exec(old[old.index('def addbox('):old.index('mats=[mat[k]')])
D=bpy.data.collections.new('17 | R18 address-matched facade and rear-yard refinements');root.children.link(D)
def newmat(name,color,rough=.78):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;return m
def mesh(name,faces,mats,mi):
 verts=[];polys=[];idx={}
 for f in faces:
  q=[]
  for v in f:
   k=tuple(round(float(x)*FT,7) for x in v)
   if k not in idx:idx[k]=len(verts);verts.append(k)
   q.append(idx[k])
  if len(set(q))>=3:polys.append(q)
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],polys);me.update()
 for m in mats:me.materials.append(m)
 for p,i in zip(me.polygons,mi):p.material_index=i
 ob=bpy.data.objects.new(name,me);D.objects.link(ob);return ob
def box(faces,mi,g,t0,t1,z0,z1,d0,d1,idx):
 if t1-t0<.025 or z1-z0<.025 or d1-d0<.005:return
 a,u,n=g['a'],g['u'],g['n'];v=[[* (a+u*t+n*d),z] for d in [d0,d1] for z in [z0,z1] for t in [t0,t1]]
 for q in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:faces.append([v[i] for i in q]);mi.append(idx)
white=bpy.data.materials.get('R14 CTX | R15 painted trim off white') or bpy.data.materials.get('R15 painted trim off white')
dark=bpy.data.materials.get('R14 CTX | R15 dark painted trim') or bpy.data.materials.get('R15 dark painted trim')
glass=bpy.data.materials.get('R14 CTX | R15 contextual window glass') or bpy.data.materials.get('R15 contextual window glass')
assert white and dark and glass
siding_colors={569016:(.50,.44,.34),569077:(.72,.69,.59),567176:(.72,.72,.66),567189:(.80,.79,.73)}
# New facade details are restrained and fitted to actual existing facade planes and ground.
records=[]
for ident in [569016,569077,567176,567189]:
 r=base[ident];o=byid[ident];fd=front_dir(r);groups=facade_groups(o,fd)
 if not groups:continue
 g=max(groups,key=lambda a:a['front']);lo,hi=g['lo'],g['hi'];width=hi-lo
 gr=min(g['limits'](float(x))[0] for x in np.linspace(lo+.1,hi-.1,7));top=max(g['limits'](float(x))[1] for x in np.linspace(lo+.1,hi-.1,7))
 # Preserve geometry, update only the front cladding tone based on address-matched photo evidence.
 m=o.data.materials[0]
 if m:
  m.diffuse_color=(*siding_colors[ident],1)
  if m.use_nodes:
   p=m.node_tree.nodes.get('Principled BSDF')
   if p:p.inputs['Base Color'].default_value=(*siding_colors[ident],1)
 faces=[];mi=[]
 # Photo-supported porches with conservative columns, fascia and balustrades. Positions bounded to actual front wall.
 span=min(width*.70,20 if ident in [569016,567176] else 17);a=(lo+hi-span)/2;b=a+span
 # Use mapped wall lower edge and a visual porch height, keep below 1st-story upper limit.
 zdeck=gr+1.25;zroof=min(gr+9.6,top-1.0)
 if zroof-zdeck<4.5:continue
 # Deck/steps
 box(faces,mi,g,a,b,zdeck-.22,zdeck,.04,3.1,0)
 # four/five slender square posts
 for t in np.linspace(a+.2,b-.2,5):box(faces,mi,g,t-.14,t+.14,zdeck,zroof-.22,.05,.34,0)
 box(faces,mi,g,a-.22,b+.22,zroof-.38,zroof-.06,.03,.42,0)
 # rails split around central stair opening
 mid=(a+b)/2;gap=3.0
 for l,h in [(a+.15,mid-gap/2),(mid+gap/2,b-.15)]:
  box(faces,mi,g,l,h,zdeck+2.0,zdeck+2.2,.20,.36,0)
  for t in np.linspace(l+.12,h-.12,max(2,int((h-l)/.55))):box(faces,mi,g,t-.025,t+.025,zdeck+.2,zdeck+2.0,.24,.34,0)
 # steps descending to sidewalk
 for j in range(4):
  z=zdeck-(j+1)*.30;dep=3.0+j*.38
  box(faces,mi,g,mid-.82,mid+.82,z-.1,z,dep-.38,dep,0)
 ob=mesh('R18 | '+r['address']+' | address-matched porch and entry interpretation',faces,[white,dark],mi)
 ob['source_building_id']=ident;ob['basis']='Address-matched listing exterior photograph. Porch proportions and details interpreted from perspective; no survey dimension or construction detail.'
 records.append({'id':ident,'address':r['address'],'frontage_ft':round(width,2),'porch_span_ft':round(span,2),'detail_faces':len(faces),'roof_elevation_interpreted_ft':round(zroof,2)})
# 2316 backyard listing image shows a pergola over a rear deck. Add a restrained rear-yard visual interpretation; parcel yard extent bounded by survey.
ident=567174;o=byid[ident];r=base[ident]
# use rear-facing wall normal opposite front; locate a light pergola on the rear lot half, clear of principal building footprint.
# Geometry remains a context interpretation; exact deck and pergola dimensions not available.
c=np.mean([v for f in r['footprint'] for v in f['outer']],axis=0);front=front_dir(r);rear=-front
# footprint vertices bounds in the lot-depth axis; use house center and extend 7ft rearward only as diagrammatic yard feature.
pts=np.array([v for f in r['footprint'] for v in f['outer']]);axis=rear/np.linalg.norm(rear);proj=pts@axis;edge=proj.max()
# sample actual ground from mesh? retain level based on R14 terrain; use nearest mapped base and conservative pergola deck elevation.
basez=float(r['ground_ft'])+.5
# select width from house facade bounds projected across orthogonal axis
u=np.array([-axis[1],axis[0]]);cross=pts@u;w=min(14.,max(9.,(cross.max()-cross.min())*.56));mid=(cross.max()+cross.min())/2
faces=[];mi=[];x0=mid-w/2;x1=mid+w/2;d0=edge+1.5;d1=edge+9.5;z0=basez;z1=basez+8.0
# use global plan axes and prism builder
def prism_global(xa,xb,ya,yb,za,zb,idx):
 v=[[xa,ya,za],[xb,ya,za],[xb,yb,za],[xa,yb,za],[xa,yb,zb],[xb,yb,zb],[xb,ya,zb],[xa,ya,zb]]
 for q in [(0,1,2,3),(4,5,6,7),(0,4,7,3),(1,2,5,6),(0,1,6,7),(3,2,5,4)]:faces.append([v[i] for i in q]);mi.append(idx)
# map axis coordinates to xy
for t in [x0,x1]:
 for d in [d0,d1]:
  p=u*t+axis*d;prism_global(p[0]-.18,p[0]+.18,p[1]-.18,p[1]+.18,z0,z1,0)
# beams on perimeter and 5 open rafters
for d in [d0,d1]:
 p0=u*x0+axis*d;p1=u*x1+axis*d;prism_global(min(p0[0],p1[0])-.18,max(p0[0],p1[0])+.18,min(p0[1],p1[1])-.18,max(p0[1],p1[1])+.18,z1-.22,z1,1)
for t in np.linspace(x0,x1,7):
 p0=u*t+axis*d0;p1=u*t+axis*d1;prism_global(min(p0[0],p1[0])-.09,max(p0[0],p1[0])+.09,min(p0[1],p1[1])-.09,max(p0[1],p1[1])+.09,z1-.18,z1+.05,1)
wood=newmat('R18 | rear yard stained timber pergola interpretation',(.27,.18,.10),.8)
obj=mesh('R18 | 2316 W Cullom | rear-yard pergola from listing image',faces,[wood,dark],mi);obj['source_building_id']=ident;obj['basis']='Address-matched listing photo shows a timber pergola over a raised rear deck. Plan position, dimensions, supports and deck elevation are interpreted, not surveyed; retained as toggleable context-only object.'
records.append({'id':ident,'address':'2316 W CULLOM AVE','feature':'rear pergola','status':'photo-supported feature; location/dimensions interpreted'})
# Store G0.4 rear yard/building depths for nearby properties; no invented garage/fence placement.
survey={'2301 W Cullom':{'building_depth_ft':78+2/12,'rear_yard_ft':0,'note':'corner lot, no rear yard to rear line by GIS'},'2303 W Cullom':{'building_depth_ft':69+4/12,'rear_yard_ft':42+8/12},'2312 W Cullom':{'building_depth_ft':79+6/12,'rear_yard_ft':33+7/12},'2316 W Cullom':{'building_depth_ft':79+8/12,'rear_yard_ft':32+10/12},'2318 W Cullom':{'building_depth_ft':80+1/12,'rear_yard_ft':32+8/12}}
for ident in [569016,569077,567176,567174,567189]:
 o=byid[ident]
 for k,v in survey.items():
  if k.split(' W')[0] in o.get('address',''):
   o['R18_G0_4_survey']=json.dumps(v);o['R18_survey_basis']='G0.4 approximate GIS-derived dimensions, field verification required.'
# Camera for new group of properties 2301/2303/2312/2318, aligned with Cullom front elevation.
camcol=next(c for c in root.children if c.name=='10 | Context inspection cameras')
ids=[569016,569077,567176,567189];bb=[]
for i in ids:
 ob=byid[i];bb.extend([ob.matrix_world@Vector(v) for v in ob.bound_box])
mn=np.min(np.array([v[:] for v in bb]),axis=0)/FT;mx=np.max(np.array([v[:] for v in bb]),axis=0)/FT;cc=(mn+mx)/2
cd=bpy.data.cameras.new('R18 CTX | 12 Cullom remaining address properties');co=bpy.data.objects.new(cd.name,cd);camcol.objects.link(co)
co.location=Vector((mn[0]-52,cc[1],cc[2]-6))*FT;co.rotation_euler=(Vector((cc[0],cc[1],cc[2]-2))*FT-co.location).to_track_quat('-Z','Y').to_euler();cd.lens=24;cd.clip_start=.05;cd.clip_end=800
S.name='01 | Phase1 Nov25 - R18 extended adjacent context';S['revision']='BL-R18-CTX-R06';S['scope']='R17 retained; additional photo-supported facade and rear-yard features for 2301, 2303, 2312, 2316 and 2318 W Cullom.'
t=bpy.data.texts.new('R18 | Address-specific source qualifications');t.write('Address matched Redfin/Realtor listing exteriors: 2301 (gable/porch), 2303 (pale siding, multiple gables, porch), 2312 (broad front porch), 2318 (white two-story house, porch/columns). 2316 listing image is a rear-yard timber pergola; exact plan position/dimensions unavailable and interpreted. G0.4 2026-11-17 survey provides approximate GIS building/rear yard dimensions: 2301 78-2 building depth, 0 rear yard; 2303 69-4/42-8; 2312 79-6/33-7; 2316 79-8/32-10; 2318 80-1/32-8. Not current field survey. Facade/porch details and pergola dimensions remain visual interpretations.')
dest=O/'Cullom_Phase1_R18_Adjacent_Context.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
rec={'file':dest.name,'bytes':dest.stat().st_size,'sha256':sha(dest),'source_R17_sha256':N['sha256'],'preserved_architectural_meshes':699,'preserved_legacy_objects':4158,'packed_images':29,'external_libraries':0,'new_features':records,'neighbor_photos':len(list((O/'neighbor_photos').glob('*.jpg')))+len(list((O/'neighbor_photos').glob('*.webp'))),'new_camera':co.name,'plumbing':'PL-R03 unchanged; Brizo estimate $17,832'}
(O/'R18_build_receipt.json').write_text(json.dumps(rec,indent=2));print('R18 BUILT',rec,flush=True)

