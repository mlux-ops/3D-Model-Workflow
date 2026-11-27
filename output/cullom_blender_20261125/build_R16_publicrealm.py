import bpy,pathlib,json,hashlib,struct,math
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';C=P/'delivery_CONTEXT_R03';O=P/'delivery_CONTEXT_R04'
N=json.loads((C/'R15_final_receipt.json').read_text());G=json.loads((O/'R16_HARDSCAPE_GEOMETRY.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(C/N['file'])==N['sha256']
S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
cols={c.name:c for c in root.children}
FT=.3048
# Existing materials are reused; no architecture/material or interior edits.
side=next(o for o in root.all_objects if o.name=='CTX sidewalks | aerial-derived outline')
curb=next(o for o in root.all_objects if o.name=='CTX curbs | aerial-derived outline')
park=next(o for o in root.all_objects if o.name=='CTX parkways | aerial-derived outline')
side.hide_render=True;side.hide_viewport=True;side['R16_disposition']='Superseded by City of Chicago 2011 draft sidewalk polygon data, clipped to 190ft site focus and cross-checked against 2025 ortho.'
curb.hide_render=True;curb.hide_viewport=True;curb['R16_disposition']='Superseded by City of Chicago 2011 curb-face line geometry; visualization strip section is interpreted, line location is source geometry.'
co=bpy.data.collections.new('15 | Municipal sidewalk and curb geometry - 2011 source');root.children.link(co)
sm=side.data.materials[0];cm=curb.data.materials[0]
def mesh(name,faces,mat,curbwall=False):
 verts=[];polys=[];seen={}
 for f in faces:
  ids=[]
  for v in f:
   k=tuple(round(float(x),6) for x in v)
   if k not in seen:seen[k]=len(verts);verts.append(tuple(x*FT for x in k))
   ids.append(seen[k])
  if len(set(ids))==3:polys.append(tuple(ids))
 if curbwall:
  edges={}
  for f in polys:
   for a,b in zip(f,f[1:]+f[:1]):
    k=tuple(sorted((a,b)));edges[k]=edges.get(k,0)+1
  for (a,b),count in edges.items():
   if count!=1:continue
   va=np.array(verts[a])/FT;vb=np.array(verts[b])/FT
   if math.dist(va[:2],vb[:2])<.08:continue
   lo=len(verts);verts.extend([(va[0]*FT,va[1]*FT,(va[2]-.16)*FT),(vb[0]*FT,vb[1]*FT,(vb[2]-.16)*FT)])
   polys.append((a,b,lo+1,lo))
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],polys);m.update();m.materials.append(mat)
 o=bpy.data.objects.new(name,m);co.objects.link(o);o['source']=G['curb_source'] if curbwall else G['sidewalk_source'];o['basis']='Georeferenced municipal GIS geometry; sidewalk data is a 2011 draft and curb source is 2011. Compared with 2025 aerial; draped to DTM visualization terrain; not current survey or construction detail.'
 return o
so=mesh('R16 | City sidewalk polygons 2011 draft - DTM draped',G['sidewalk_faces'],sm)
cu=mesh('R16 | City curb-face lines 2011 - interpreted section',G['curb_faces'],cm,True)
# A separate street/sidewalk inspection camera; preserve all original nine cameras.
camcol=cols['10 | Context inspection cameras'];d=bpy.data.cameras.new('R16 CTX | 10 sidewalk and curb transition');cam=bpy.data.objects.new(d.name,d);camcol.objects.link(cam)
cam.location=Vector((37,-25,8))*FT;cam.rotation_euler=(Vector((12,4,1.5))*FT-cam.location).to_track_quat('-Z','Y').to_euler();d.lens=34;d.clip_start=.05;d.clip_end=1000
N['cameras']['CTX10_Sidewalk_Curb_Transition']=cam.name
S.name='01 | Phase1 Nov25 - R16 municipal public realm refinement';S['revision']='BL-R16-CTX-R04';S['scope']='R15 retained; City of Chicago mapped 2011 sidewalks and curb lines replace approximate immediate public-realm outlines; DTM-draped. Existing architecture and neighborhood objects preserved.'
t=bpy.data.texts.new('R16 | Municipal public realm source qualifications');t.write('Sidewalks: City of Chicago Sidewalks dataset 77cn-6x4c, Dec 2011 draft; 101 local polygons clipped to 190ft focus. Curbs: City of Chicago Boundaries - Curb Lines dataset 5gv8-ktcg, published 2011; 44 local lines. Original shapefile CRS NAD83 Illinois East State Plane US survey feet; transformed into established project local frame, cross-checked with 2025 orthophoto. DTM 2022 surface interpolation used for rendering only. Sidewalk/curb datasets may be stale and are not surveyed construction conditions. Curb cross-section 0.36ft width/0.16ft relief is a visualization interpretation. Existing parkways, roads, paths, building, trees, architecture and interiors retained. Subject property no alley access unchanged.')
dest=O/'Cullom_Phase1_R16_PublicRealm_Refined.blend';assert not dest.exists()
S.camera=S.objects[N['cameras']['CTX02_Corner']];bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
N['file']=dest.name;N['sha256']=sha(dest);N['source_R15_sha256']=json.loads((C/'R15_final_receipt.json').read_text())['sha256'];N['sidewalk_faces']=len(G['sidewalk_faces']);N['curb_faces']=len(G['curb_faces']);N['municipal_sources']=G['sidewalk_source']+' | '+G['curb_source']
(O/'R16_build_receipt.json').write_text(json.dumps(N,indent=2))
print('R16 SAVED',dest.stat().st_size,N['sha256'],'faces',len(G['sidewalk_faces']),len(G['curb_faces']),flush=True)

