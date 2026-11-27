import bpy,bmesh,pathlib,json,hashlib,math,random,struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';C=P/'delivery_CONTEXT_R02';O=P/'delivery_CONTEXT_R03'
N=json.loads((C/'R14_final_receipt.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());G=json.loads((O/'R15_IMPLEMENTATION_GEOMETRY.json').read_text());F=json.loads((C/'R14_CONFORMED.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(C/N['file'])==N['sha256']==G['base_native_sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S
root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
FT=.3048
oldcode=(P/'build_context_R14.py').read_text()
exec(oldcode[oldcode.index('def sig(o):'):oldcode.index('ctxnames=')])
ctxnames={o.name for o in root.all_objects};preserved={o.name:sig(o) for o in S.objects if o.name not in ctxnames};legacy={o.name:sig(o) for o in bpy.data.scenes[N['legacy']].objects}
assert sum(S.objects[n].type=='MESH' for n in preserved)==699
base={r['id']:r for r in Q['buildings']};matches={r['id']:r for r in G['city_matches']};byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None};assert set(byid)==set(base)
# Hash accepted R14 building mesh geometry/material assignments, terrain and tree positions before R15.
accepted={r['id'] for r in F['accepted']};accepted_sig={i:sig(byid[i]) for i in accepted};assert len(accepted_sig)==87
terrain=next(o for o in root.all_objects if o.name.startswith('CTX terrain'));terrain_sig=sig(terrain)
treebase={i+1:r for i,r in enumerate(Q['trees'])}
tree_objects={int(o.name.split('canopy ')[1].split(' ')[0]):o for o in root.all_objects if o.name.startswith('CTX tree canopy ')}
assert len(tree_objects)==65
tree_evidence={i:(o.get('R14_height_ft'),o.get('R14_ground_ft'),treebase[i]['x'],treebase[i]['y']) for i,o in tree_objects.items()}
ctx_before={o.name:sig(o) for o in root.all_objects if o.type=='MESH'}
R=Q['registration'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);ex=R['extent_epsg3435']
def aerialuv(v):
 p=org+nu*v[0]+wu*v[1];return ((p[0]-ex['xmin'])/(ex['xmax']-ex['xmin']),(p[1]-ex['ymin'])/(ex['ymax']-ex['ymin']))
# Reuse tested R14 mesh utilities without invoking its modeling operations.
exec(oldcode[oldcode.index('def mesh_data('):oldcode.index('terrain=next(')])
exec(oldcode[oldcode.index('def overlay_faces('):oldcode.index('pathcoll=bpy')])
exec(oldcode[oldcode.index('def inside('):oldcode.index('material_updates=')])
exec(oldcode[oldcode.index('def make_mat('):oldcode.index('siding=[')])
tv=[v.co.copy() for v in terrain.data.vertices];tp=[tuple(p.vertices) for p in terrain.data.polygons];tb=BVHTree.FromPolygons(tv,tp,all_triangles=True)
def ground(x,y):
 hit=tb.ray_cast(Vector((x*FT,y*FT,120)),Vector((0,0,-1)),240)
 return hit[0].z/FT if hit[0] is not None else 0.0
def col(name):
 c=bpy.data.collections.new(name);root.children.link(c);return c
D=col('12 | R15 address-specific facade articulation - interpreted');H=col('13 | R15 observed road markings and curb transitions')
mat={}
mat['trim_light']=make_mat('R15 painted trim off white',(.66,.65,.58),.70)
mat['trim_dark']=make_mat('R15 dark painted trim',(.12,.145,.145),.70)
mat['trim_warm']=make_mat('R15 warm neutral trim',(.43,.37,.28),.78)
mat['glass']=make_mat('R15 contextual window glass',(.055,.080,.097),.19,.15)
mat['glass2']=make_mat('R15 shaded glass',(.028,.044,.056),.25,.10)
mat['door']=make_mat('R15 painted wood entry',(.15,.095,.055),.76)
mat['door_dark']=make_mat('R15 dark entry door',(.075,.095,.092),.72)
mat['foundation']=noise_mat('R15 aged stone / parged foundation',(.23,.22,.19),(.43,.41,.37),18,.015)
mat['stone']=noise_mat('R15 limestone lintel / sill interpretation',(.48,.46,.41),(.68,.66,.60),24,.006)
mat['porchroof']=noise_mat('R15 low roof weathered gray',(.055,.053,.049),(.15,.145,.13),32,.006)
mat['marking']=make_mat('R15 weathered road marking',(.67,.66,.57),.92)
mat['metal']=make_mat('R15 painted railing',(.045,.048,.044),.60,.28)
# New source-supported pavement placement; original terrain untouched.
changed_surf=[]
for k in ['roads','curbs','sidewalks','parkways','2304 W Cullom front walk','2306 W Cullom front walk','2308 W Cullom front walk','2310 W Cullom front walk']:
 faces=G['surfaces'][k];assert faces
 o=next((o for o in root.all_objects if o.name.startswith('CTX '+k+' | aerial-derived outline') or o.name=='R14 CTX | '+k),None)
 assert o is not None,k
 ma=o.data.materials[0];skirt=.16 if k=='curbs' else .05 if k=='sidewalks' or 'walk' in k else 0
 replace(o,overlay_faces(faces,skirt),[ma],uvfun=lambda v,i,j:(v[0]*FT,v[1]*FT))
 o['R15_basis']=G['street_trace']['basis'];changed_surf.append(o.name)
cross=add('R15 | visible Cullom crosswalk trace', [up(f) for f in G['surfaces']['crosswalk']],H,[mat['marking']]);cross['basis']='Approximate trace of two pale road marking lines visible in 2025 ortho west of Oakley; no traffic engineering approval'
# Separate low projections without modifying 87 accepted R14 roof fits. The full mapped plan and main maximum are retained.
porchmap={r['id']:r for r in G['porches']}
for id,p in porchmap.items():
 o=byid[id];r=base[id];oldm=list(o.data.materials);walls=[]
 for w0 in p['walls']:
  w=[list(x) for x in w0['vertices']]
  if w0['part']!='step':
   w[0][2]=min(w[0][2],ground(*w[0][:2])-.06);w[1][2]=min(w[1][2],ground(*w[1][:2])-.06)
   n=outward(w,r)
  else:n=np.array([-p['front_sign'],0.])
  a,b,c=np.asarray(w[:3]);cr=np.cross(b-a,c-a)[:2]
  if np.dot(n,cr)<0:w=list(reversed(w))
  walls.append(w)
 rt=[up(f) for f in p['main_roof_tris']];pr=[up(f) for f in p['lower_roof_tris']]
 def uvf(v,i,j):
  if i>=len(walls):return (v[0]*FT,v[1]*FT)
  pts=np.array(walls[i]);a=pts[0,:2];b=pts[1,:2];dd=b-a
  if np.linalg.norm(dd)<.001:dd=pts[2,:2]-a
  dd/=max(.0001,np.linalg.norm(dd));return (float(np.dot(np.array([v[0],v[1]])-a,dd))*FT,v[2]*FT)
 replace(o,walls+rt+pr,[oldm[0],oldm[1],mat['porchroof']],[0]*len(walls)+[1]*len(rt)+[2]*len(pr),uvf)
 o['R15_projection_basis']=p['basis'];o['R15_projection_area_sqft']=p['area_sqft'];o['R15_main_max_preserved_ft']=p['max_preserved_ft']
# Collect exterior facade planes from the actual mesh. Group nearly coplanar segments sharing endpoints.
def front_dir(r):
 c=np.mean([v for f in r['footprint'] for v in f['outer']],axis=0)
 return np.array([-1 if c[0]>0 else 1,0.]) if 'CULLOM' in r['address'] else np.array([0.,-1 if c[1]>0 else 1])
def facade_groups(o,fd):
 seg=[]
 for po in o.data.polygons:
  if po.material_index!=0 or abs(po.normal.z)>.08:continue
  n=np.array(po.normal[:2]);norm=np.linalg.norm(n)
  if norm<.001:continue
  n/=norm
  if n@fd<.75:continue
  pts=np.array([tuple(o.data.vertices[v].co/FT) for v in po.vertices])
  if len(pts)<4:continue
  q=np.unique(np.round(pts[:,:2],5),axis=0)
  if len(q)!=2:continue
  a,b=q;d=b-a;le=np.linalg.norm(d)
  if le<.1:continue
  z0=[];z1=[]
  for c in [a,b]:
   z=pts[np.linalg.norm(pts[:,:2]-c,axis=1)<.001,2]
   if not len(z):break
   z0.append(float(z.min()));z1.append(float(z.max()))
  if len(z0)!=2:continue
  seg.append({'a':a,'b':b,'n':n,'bottom':z0,'top':z1,'front':float(((a+b)/2)@fd)})
 if not seg:return []
 front=max(q['front'] for q in seg)
 # Front planes and lower porch/upper-main step wall; exclude recessed rear projections.
 seg=[s for s in seg if s['front']>=front-10]
 groups=[]
 for s in seg:
  found=None
  for g in groups:
   if np.dot(g['n'],s['n'])>.997 and abs((s['a']-g['a'])@g['n'])<.16 and abs((s['b']-g['a'])@g['n'])<.16:
    found=g;break
  if found is None:found={'a':s['a'],'n':s['n'],'segments':[]};groups.append(found)
  found['segments'].append(s)
 ans=[]
 for g in groups:
  n=g['n'];u=np.array([-n[1],n[0]]);a=g['a'];edges=[]
  for s in g['segments']:
   x0=(s['a']-a)@u;x1=(s['b']-a)@u;b=s['bottom'];t=s['top']
   if x1<x0:x0,x1=x1,x0;b=b[::-1];t=t[::-1]
   edges.append((float(x0),float(x1),b,t))
  edges.sort();clusters=[]
  for e in edges:
   if not clusters or e[0]>max(x[1] for x in clusters[-1])+.25:clusters.append([e])
   else:clusters[-1].append(e)
  for ed in clusters:
   lo=min(x[0] for x in ed);hi=max(x[1] for x in ed)
   if hi-lo<4:continue
   def limits(t,ed=ed):
    for x0,x1,b,z in ed:
     if x0-.025<=t<=x1+.025:
      f=min(1,max(0,(t-x0)/max(.001,x1-x0)));return b[0]+f*(b[1]-b[0]),z[0]+f*(z[1]-z[0])
    return None
   ans.append({'a':a,'u':u,'n':n,'lo':lo,'hi':hi,'limits':limits,'front':float((a+u*(lo+hi)/2)@fd)})
 return ans
# Solid architectural detail boxes are explicitly interpretations; no fabrication dimensions asserted.
def addbox(faces,mi,g,t0,t1,z0,z1,d0,d1,material):
 if t1-t0<.025 or z1-z0<.025 or d1-d0<.005:return
 a,u,n=g['a'],g['u'],g['n']
 v=[[* (a+u*t+n*d),z] for d in [d0,d1] for z in [z0,z1] for t in [t0,t1]]
 # indices: back lower L/R, back upper L/R, front lower L/R, front upper L/R
 for q in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
  faces.append([v[i] for i in q]);mi.append(material)
def ok(g,t0,t1,z0,z1):
 for t in np.linspace(t0,t1,7):
  z=g['limits'](float(t))
  if z is None or z0<z[0]+.06 or z1>z[1]-.10:return False
 return True
mats=[mat[k] for k in ['trim_light','trim_dark','trim_warm','glass','glass2','door','door_dark','foundation','stone','metal']]
facade_records=[]
for id,m in matches.items():
 o=byid[id];r=base[id];fd=front_dir(r);groups=facade_groups(o,fd);rng=random.Random(id*5+15)
 if not groups:continue
 stories=max(1,min(3,int(m['city_stories'] or 1)))
 if m['city_stories']=='0':stories=2 # City value unspecified: contextual two-level interpretation, not source count.
 ctype=o.get('parcel_construction','unknown');is_masonry='Masonry' in ctype
 faces=[];mi=[];count=0;doors=0;entrymade=False
 frontmax=max(g['front'] for g in groups)
 # Remove only front-facing generic planar panels, and any upper panels now on lower projection.
 old=next((d for d in root.all_objects if d.name.startswith('CTX facade study %d |'%id)),None)
 if old:
  keep=[];ks=[]
  for po in old.data.polygons:
   v=[list(old.data.vertices[i].co/FT) for i in po.vertices];center=np.mean(v,axis=0);n=np.asarray(po.normal[:2]);frontplane=abs(n@fd)>.74 and center[:2]@fd>frontmax-11
   lowzone=id in porchmap and center[0]*porchmap[id]['front_sign']<porchmap[id]['cut_x_ft']*porchmap[id]['front_sign']+.1 and center[2]>porchmap[id]['porch_roof_elevation_ft']+.2
   if frontplane or lowzone:continue
   keep.append(v);ks.append(po.material_index)
  if keep:replace(old,keep,list(old.data.materials),ks)
  else:old.hide_render=True;old.hide_viewport=True
  old['R15_basis']='R14 schematic side/rear panels retained, incompatible front/low-roof panels removed'
 # Main front and porch face entries. Use source story count, frontage envelope, age/construction to differentiate.
 for g in sorted(groups,key=lambda a:(-a['front'],-(a['hi']-a['lo']))):
  lo,hi=g['lo'],g['hi'];w=hi-lo;center=(lo+hi)/2;lim=g['limits'](center)
  if lim is None:continue
  zbase,ztop=lim;xy=g['a']+g['u']*center;gr=ground(*xy);lowwall=zbase<gr+2.0;topface=g['front']>=frontmax-1.5
  # Keep contextual base and sill as modest facade details where wall starts near grade.
  trimidx=0 if id%4!=1 else 2;gidx=3+id%2
  if lowwall and w>5:
   a0=max(zbase+.10,gr+.03);a1=min(gr+(1.4 if is_masonry else .95),ztop-.7)
   if ok(g,lo+.2,hi-.2,a0,a1):addbox(faces,mi,g,lo+.2,hi-.2,a0,a1,.007,.035,7)
  # Candidate floor rows. Actual count/position of openings not known: source story count and envelope determine visual bands.
  if id in porchmap and topface:
   rows=[(gr+4.0,min(gr+9.7,ztop-1.0),'porch')]
  elif zbase>gr+4:
   rows=[(max(zbase+.8,gr+13.0),min(gr+20.8,ztop-1),'upper')]
  else:
   rows=[(gr+4.2,gr+9.4,'first')]
   if stories>=2:rows.append((gr+13.5,gr+19.0,'second'))
   if stories>=3:rows.append((gr+22.5,gr+27.5,'third'))
  for z0,z1,kind in rows:
   if z1-z0<2.4:continue
   # Individual varied layout. Door on one end of most prominent grade-level front, windows clustered otherwise.
   start,end=lo+.75,hi-.75
   if end-start<2.5:continue
   doorlo=doorhi=None
   if lowwall and topface and kind in ('first','porch') and not entrymade and w>7:
    dw=min(3.0,w*.22);dc=lo+1.0+dw/2 if id%2==0 else hi-1.0-dw/2;doorlo=dc-dw/2;doorhi=dc+dw/2
    dz0=max(gr+1.05,zbase+.18);dz1=dz0+6.65
    if ok(g,doorlo-.12,doorhi+.12,dz0,dz1+.16):
     addbox(faces,mi,g,doorlo-.12,doorhi+.12,dz0,dz1+.16,.025,.16,trimidx);addbox(faces,mi,g,doorlo+.10,doorhi-.10,dz0+.08,dz1-.10,.17,.20,5+id%2)
     # Door upper light and panel, visual approximation.
     if id%3!=0:addbox(faces,mi,g,doorlo+.34,doorhi-.34,dz1-2.25,dz1-.36,.205,.23,gidx)
     addbox(faces,mi,g,doorlo+.16,doorlo+.28,dz0+2.9,dz0+3.2,.20,.30,9)
     doors+=1;entrymade=True
    else:doorlo=doorhi=None
   intervals=[(start,end)]
   if doorlo is not None:intervals=[(start,doorlo-.50),(doorhi+.50,end)]
   for l,h in intervals:
    avail=h-l
    if avail<2.4:continue
    # Window width and mullion count vary with historic housing scale and actual wall width.
    nwin=max(1,min(4,int(avail/(4.5 if kind=='porch' else (5.0 if id%3 else 5.8)))))
    for j in range(nwin):
     cc=l+(j+.5)*avail/nwin;ww=min((2.65 if is_masonry else 3.20)+(0.22 if id%3==0 else 0),avail/nwin*.70)
     if ww<1.4:continue
     a,b=cc-ww/2,cc+ww/2;za=z0;zb=z1
     # adapt upper window to actual roof boundary without exceeding it.
     tops=[g['limits'](float(x)) for x in np.linspace(a-.15,b+.15,7)]
     if any(t is None for t in tops):continue
     za=max(za,max(t[0] for t in tops)+.25);zb=min(zb,min(t[1] for t in tops)-.28)
     if zb-za<2.25 or not ok(g,a-.16,b+.16,za-.12,zb+.12):continue
     addbox(faces,mi,g,a-.13,b+.13,za-.10,zb+.10,.022,.16,8 if is_masonry else trimidx)
     addbox(faces,mi,g,a+.045,b-.045,za+.06,zb-.06,.162,.188,gidx)
     # double hung sash and mullion rails; porch glazing divided lightly.
     midz=za+(zb-za)*(.52 if id%2 else .48)
     addbox(faces,mi,g,a+.035,b-.035,midz-.045,midz+.055,.19,.235,trimidx)
     if kind=='porch' or (id+j)%4==0:addbox(faces,mi,g,cc-.038,cc+.038,za+.08,zb-.08,.19,.235,trimidx)
     addbox(faces,mi,g,a-.20,b+.20,za-.14,za-.035,.026,.26,8 if is_masonry else trimidx)
     count+=1
  # Add restrained fascia at straight eaves only, within vertical wall extent; no unverified dormer/chimney.
  samples=[g['limits'](float(x)) for x in np.linspace(lo+.2,hi-.2,9)]
  if all(t is not None for t in samples):
   tops=[t[1] for t in samples]
   if max(tops)-min(tops)<.55:
    z=min(tops)-.23
    if ok(g,lo+.15,hi-.15,z-.18,z+.06):addbox(faces,mi,g,lo+.15,hi-.15,z-.18,z+.06,.025,.10,trimidx)
 if not faces:continue
 d=add('R15 | '+r['address']+' | front elevation study',faces,D,mats,mi)
 d['source_building_id']=id;d['city_footprint_id']=m['city_id'];d['city_year_built']=m['city_year'];d['city_stories_record']=m['city_stories'];d['basis']='Address and story/year attributes: City footprint record matched to Cook County. Exact fenestration, door count, trim, color and foundations are restrained architectural interpretations, not photo verified.'
 facade_records.append({'id':id,'address':r['address'],'city_id':m['city_id'],'stories':m['city_stories'],'year':m['city_year'],'interpreted_windows':count,'interpreted_entries':doors})
# Improve visible deciduous crowns with smaller irregular clusters and leaf silhouettes; do not move trees or alter height attributes.
leafm=[]
for i,(a,b) in enumerate([((.035,.082,.016),(.14,.205,.05)),((.055,.111,.023),(.20,.28,.075)),((.028,.071,.014),(.105,.185,.045)),((.07,.125,.03),(.24,.31,.084))]):
 m=noise_mat('R15 fine deciduous crown '+str(i),a,b,28,.012,.80)
 p=m.node_tree.nodes.get('Principled BSDF')
 if 'Subsurface Weight' in p.inputs:p.inputs['Subsurface Weight'].default_value=.05
 leafm.append(m)
bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bm.verts.index_update();bm.verts.ensure_lookup_table();iv=np.array([v.co[:] for v in bm.verts]);ifaces=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free()
tree_updates=[]
for i,r in treebase.items():
 x,y=r['x'],r['y']
 if math.hypot(x-40,y-15)>160:continue
 o=tree_objects[i];hh=float(o['R14_height_ft']);z=float(o['R14_ground_ft']);rad=r['radius_ft'];rng=random.Random(151225+i)
 old=list(o.data.materials);faces=[];mi=[]
 for po in o.data.polygons:
  if po.material_index==0:
   faces.append([list(o.data.vertices[j].co/FT) for j in po.vertices]);mi.append(0)
 # Broadleaf forms varied by measured aspect ratio, not species identification.
 aspect=hh/(2*rad);cbase=.52 if aspect<1.65 else .56;rx=rad*(.87+.07*(i%3));ry=rad*(.91+.045*(i%2));rz=hh*(1-cbase)/2;cz=z+hh-rz
 count=125 if math.hypot(x-40,y-15)<105 else 88
 # fine compound clusters within existing inferred radial envelope and accepted maximum-height envelope.
 for j in range(count):
  phi=rng.uniform(0,math.tau);q=rng.uniform(-.91,.94);rho=(rng.random()**.36)*math.sqrt(max(.02,1-q*q))
  lr=rad*rng.uniform(.13,.23);lz=min(rz*.34,rad*rng.uniform(.17,.26))
  cx=x+math.cos(phi)*rho*(rx-lr);cy=y+math.sin(phi)*rho*(ry-lr);zz=cz+q*(rz-lz)
  arr=(iv*np.array([lr,lr*rng.uniform(.72,1.10),lz]))*np.array([rng.uniform(.78,1.11) for v in iv])[:,None]+np.array([cx,cy,zz])
  arr[:,2]=np.minimum(arr[:,2],z+hh);d=arr[:,:2]-[x,y];length=np.linalg.norm(d,axis=1);scale=np.minimum(1,rad/np.maximum(.001,length));arr[:,:2]=[x,y]+d*scale[:,None]
  for f in ifaces:faces.append([arr[k].tolist() for k in f]);mi.append(1+j%4)
  # Thin, irregular small leaf silhouettes on outer clusters, not alpha textures; geometry remains editable.
  for k in range(9):
   a=rng.uniform(0,math.tau);q2=rng.uniform(-1,1);s=math.sqrt(max(0,1-q2*q2));p=np.array([cx+math.cos(a)*lr*s*1.04,cy+math.sin(a)*lr*s*1.04,zz+q2*lz*1.02]);size=rng.uniform(.22,.48)
   if np.linalg.norm(p[:2]-[x,y])+size>rad or p[2]+size>z+hh:continue
   n=np.array([math.cos(a)*s,math.sin(a)*s,q2]);u=np.cross(n,np.array([0,0,1.]))
   if np.linalg.norm(u)<.01:u=np.array([1.,0.,0.])
   u/=np.linalg.norm(u);v=np.cross(n,u);v/=np.linalg.norm(v);v*=size;u*=size*.55
   faces.append([(p-u).tolist(),(p+v).tolist(),(p+u).tolist(),(p-v).tolist()]);mi.append(1+(j+k)%4)
 # small final top witness to retain accepted canopy maximum (within measured uncertainty).
 sc=min(rad*.18,rz*.26);arr=iv*np.array([sc,sc,sc])+np.array([x,y,z+hh-sc]);arr[:,2]=np.minimum(arr[:,2],z+hh)
 for f in ifaces:faces.append([arr[k].tolist() for k in f]);mi.append(2)
 replace(o,faces,[old[0],*leafm],mi,smooth=True);o['R15_basis']='Smaller irregular broadleaf canopy clusters within R14 center/radius/height; species not known. Existing trunk and branch mesh retained.'
 tree_updates.append(i)
# Verify accepted buildings, DTM, and all prior architectural/legacy objects unchanged.
assert all(sig(byid[i])==h for i,h in accepted_sig.items())
assert sig(terrain)==terrain_sig
assert all(sig(S.objects[n])==h for n,h in preserved.items())
assert all(sig(bpy.data.scenes[N['legacy']].objects[n])==h for n,h in legacy.items())
assert all((o.get('R14_height_ft'),o.get('R14_ground_ft'),treebase[i]['x'],treebase[i]['y'])==tree_evidence[i] for i,o in tree_objects.items())
assert len([i for i in bpy.data.images if i.source=='FILE'])==29 and all(i.packed_file for i in bpy.data.images if i.source=='FILE') and not bpy.data.libraries
S.name='01 | Phase1 Nov25 - R15 address-specific neighborhood';S['revision']='BL-R15-CTX-R03';S['scope']='R14 project and accepted GIS/DSM geometry retained; four low roofed front projections, address-specific facade interpretations, aerial-refined streetscape and detailed near-tree crowns.'
t=bpy.data.texts.new('R15 | Source qualifications');t.write('G0.4 2026-11-17, City of Chicago syp8-uezg (2015 footprint record), Cook County 2022 GIS and ISGS DTM/DSM, 2025 ortho. 21 address matches; four lower projection roofs are source-supported interpretations, not measured roof assemblies. Fenestration, trims, entry doors and tree species remain interpreted. Cullom pavement lines locally traced; no survey/civil design. No subject alley access. All prior architectural/installation holds unchanged.')
S.camera=S.objects[N['cameras']['CTX02_Corner']]
dest=O/'Cullom_Phase1_R15_Context_Release.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
(O/'R15_preservation.json').write_text(json.dumps({'architecture_and_noncontext':preserved,'legacy':legacy,'accepted_roofs':accepted_sig,'terrain':terrain_sig,'tree_evidence':tree_evidence,'base_context_meshes':ctx_before},indent=2))
receipt={'file':dest.name,'sha256':sha(dest),'source_R14_sha256':N['sha256'],'scene':S.name,'legacy':N['legacy'],'cameras':N['cameras'],'preserved_architectural_meshes':699,'preserved_noncontext_objects':len(preserved),'preserved_legacy_objects':len(legacy),'accepted_R14_roofs_preserved':87,'building_count':len(byid),'context_meshes':sum(o.type=='MESH' for o in root.all_objects),'context_collections':len(root.children),'address_matches':len(matches),'facade_records':facade_records,'porches':[{k:v for k,v in p.items() if k not in ('walls','main_roof_tris','lower_roof_tris','lower_rings')} for p in G['porches']],'tree_updates':tree_updates,'tree_positions_heights_preserved':65,'surfaces_changed':changed_surf,'packed_images':29,'external_libraries':0,'architectural_changes':'None; prior source/installation holds remain. PL-R03 unchanged.'}
(O/'R15_build_receipt.json').write_text(json.dumps(receipt,indent=2));print('SAVED R15',dest.stat().st_size,receipt['sha256'],'facades',len(facade_records),'windows',sum(r['interpreted_windows'] for r in facade_records),'entries',sum(r['interpreted_entries'] for r in facade_records),'trees',len(tree_updates),flush=True)

