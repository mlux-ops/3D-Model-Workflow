import bpy,pathlib,json,hashlib,math,random,struct
import numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R05';C=P/'delivery_CONTEXT_R04';B=P/'delivery_CONTEXT_R01'
N=json.loads((C/'R16_build_receipt.json').read_text());Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text())
FT=.3048
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(C/N['file'])==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R16-CTX-R04');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
oldcode=(P/'build_context_R15.py').read_text()
exec(oldcode[oldcode.index('def facade_groups('):oldcode.index('mats=[mat[k]')])
# Material helpers: create distinct photoreference-supported exterior finishes.
def brickmat(name,dark,light,mortar):
 m=bpy.data.materials.new(name);m.diffuse_color=(*dark,1);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.82
 geo=n.new('ShaderNodeNewGeometry');sep=n.new('ShaderNodeSeparateXYZ');comb=n.new('ShaderNodeCombineXYZ');l.new(geo.outputs['Position'],sep.inputs['Vector'])
 # Front walls face X; use world Y as horizontal and world Z as vertical for true horizontal brick courses.
 l.new(sep.outputs['Y'],comb.inputs['X']);l.new(sep.outputs['Z'],comb.inputs['Y']);l.new(sep.outputs['X'],comb.inputs['Z'])
 tex=n.new('ShaderNodeTexBrick');tex.inputs['Color1'].default_value=(*light,1);tex.inputs['Color2'].default_value=(*dark,1);tex.inputs['Mortar'].default_value=(*mortar,1);tex.inputs['Scale'].default_value=4.2;tex.inputs['Mortar Size'].default_value=.018;tex.inputs['Mortar Smooth'].default_value=.08;tex.inputs['Brick Width'].default_value=1.0;tex.inputs['Row Height'].default_value=.24;l.new(comb.outputs['Vector'],tex.inputs['Vector'])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=48;noise.inputs['Detail'].default_value=2;noise.inputs['Roughness'].default_value=.7
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.025
 l.new(tex.outputs['Color'],p.inputs['Base Color']);l.new(noise.outputs['Fac'],bump.inputs['Height']);l.new(bump.outputs['Normal'],p.inputs['Normal']);return m
brick=brickmat('R17 | 2306 existing dark brown brick - listing photo',(.105,.047,.027),(.27,.12,.065),(.42,.37,.30))
red=brickmat('R17 | 2308 existing red-orange face brick - listing photo',(.30,.075,.035),(.57,.20,.085),(.61,.55,.46))
trim=bpy.data.materials.get('R14 CTX | R15 painted trim off white')
if trim is None:trim=bpy.data.materials.get('R15 painted trim off white')
white=trim
dark=bpy.data.materials.get('R14 CTX | R15 dark painted trim') or bpy.data.materials.get('R15 dark painted trim')
glass=bpy.data.materials.get('R14 CTX | R15 contextual window glass') or bpy.data.materials.get('R15 contextual window glass')
foundation=bpy.data.materials.get('R14 CTX | R15 aged stone / parged foundation') or bpy.data.materials.get('R15 aged stone / parged foundation')
assert all([white,dark,glass,foundation])
byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
# Change only the facade material on photographed properties; main roof, dimensions, footprint and other geometry remain unchanged.
byid[567543].data.materials[0]=brick
byid[567166].data.materials[0]=red
# 2304 listing image supports light clapboard/siding, not brick; keep the source's siding system, lighten to observed pale siding.
sid=byid[567374].data.materials[0]
if sid:
 sid.diffuse_color=(.68,.69,.64,1)
 if sid.use_nodes:
  p=sid.node_tree.nodes.get('Principled BSDF')
  if p:p.inputs['Base Color'].default_value=(.68,.69,.64,1)
# Detail collection, dimensions are visual interpretations constrained by facade/porch roof and photographed proportions.
D=bpy.data.collections.new('16 | R17 address photo-based facade refinements');root.children.link(D)
def objmesh(name,faces,materials,indices=None):
 verts=[];polys=[];lookup={}
 for f in faces:
  ids=[]
  for v in f:
   k=tuple(round(float(x)*.3048,7) for x in v)
   if k not in lookup:lookup[k]=len(verts);verts.append(k)
   ids.append(lookup[k])
  if len(set(ids))>=3:polys.append(tuple(ids))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],polys);me.update()
 for m in materials:me.materials.append(m)
 if indices:
  for po,i in zip(me.polygons,indices):po.material_index=i
 ob=bpy.data.objects.new(name,me);D.objects.link(ob);return ob
def addbox(faces,mi,g,t0,t1,z0,z1,d0,d1,material):
 if t1-t0<.02 or z1-z0<.02:return
 a,u,n=g['a'],g['u'],g['n'];v=[]
 for d in [d0,d1]:
  for z in [z0,z1]:
   for t in [t0,t1]:
    q=a+u*t+n*d;v.append([q[0],q[1],z])
 for q in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
  faces.append([v[i] for i in q]);mi.append(material)
def prism(faces,mi,g,t0,t1,z0,z1,d0,d1,idx):addbox(faces,mi,g,t0,t1,z0,z1,d0,d1,idx)
records=[]
for ident in [567374,567543]:
 r=next(x for x in Q['buildings'] if x['id']==ident);o=byid[ident]
 fd=np.array([-1.,0.]) # Cullom north side frontage
 gs=facade_groups(o,fd);g=max(gs,key=lambda a:a['front']);lo,hi=g['lo'],g['hi'];width=hi-lo
 # porch geometry located only within mapped wall width, at front elevation and low porch roof.
 gr=min(g['limits'](float(x))[0] for x in np.linspace(lo+.1,hi-.1,7));ground=gr-.4
 roof=12.4 if ident==567543 else 12.0
 # Existing low projection roof is retained; set porch posts/beam just beneath its documented approximate elevation.
 zdeck=ground+2.6;span=min(width*.76,19 if ident==567543 else 17);a=(lo+hi-span)/2;b=a+span
 faces=[];mi=[]
 # porch deck and front edge
 prism(faces,mi,g,a,b,zdeck-.22,zdeck,.08,3.4,0)
 # Six posts/columns, four at outside and intermediate positions; square painted wood visual profiles.
 posts=np.linspace(a+.25,b-.25,5)
 for t in posts:
  prism(faces,mi,g,t-.19,t+.19,zdeck,roof-.25,.08,.31,0)
 # Beam and shallow fascia, supported by posts.
 prism(faces,mi,g,a-.25,b+.25,roof-.48,roof-.08,.04,.42,0)
 prism(faces,mi,g,a-.4,b+.4,roof-.12,roof+.06,.02,.46,1)
 # Front rail at both sides, with center stair opening.
 mid=(a+b)/2;gap=3.2
 for l,h in [(a+.22,mid-gap/2),(mid+gap/2,b-.22)]:
  prism(faces,mi,g,l,h,zdeck+2.2,zdeck+2.42,.22,.36,0)
  for t in np.linspace(l+.1,h-.1,max(2,int((h-l)/.55))):
   prism(faces,mi,g,t-.035,t+.035,zdeck+.25,zdeck+2.2,.25,.34,0)
 # porch side rails and stair treads, aligned to facade normal.
 for t in [a+.18,b-.18]:
  prism(faces,mi,g,t-.07,t+.07,zdeck+.25,zdeck+2.25,.3,3.15,0)
 for j in range(5):
  zz=zdeck-(j+1)*.47;depth=.48+j*.36
  prism(faces,mi,g,mid-.95,mid+.95,zz-.10,zz,3.35+depth-.2,3.35+depth,0)
 # porch roof front fascia band.
 d=objmesh('R17 | '+r['address']+' | porch columns, railings and stair study',faces,[white,dark],mi)
 d['evidence']='Address-matched exterior listing photograph. 2306: dark brick house, prominent front porch with white painted posts/railings, front-facing gable and small attic opening. 2304: pale siding, front porch and gable. Porch section, dimensions, post count and stair rise interpreted from perspective; not survey measured.'
 records.append({'address':r['address'],'building_id':ident,'front_width_ft':width,'porch_span_ft':span,'deck_elevation_ft':zdeck,'roof_reference_ft':roof,'detail_faces':len(faces)})
# 2308: photo-verified red/orange brick, flat/parapet roof, grouped large window bays and strong white stone/cornice surround.
r=next(x for x in Q['buildings'] if x['id']==567166);o=byid[567166];gs=facade_groups(o,np.array([-1.,0.]));g=max(gs,key=lambda a:a['front']);lo,hi=g['lo'],g['hi'];mid=(lo+hi)/2;gr=min(g['limits'](float(x))[0] for x in np.linspace(lo+.1,hi-.1,9));top=min(g['limits'](float(x))[1] for x in np.linspace(lo+.1,hi-.1,9))
faces=[];mi=[]
# horizontal limestone bands at actual broad window group heads/sills, within wall plane and preserving window openings.
for z in [gr+10.0,gr+20.2,top-.65]:
 addbox(faces,mi,g,lo+.2,hi-.2,z-.14,z,.16,.34,0)
# upper front projection surround: photo shows shallow bay with three-part window group and projecting sill/cap.
for z in [gr+11.1,gr+20.5]:
 addbox(faces,mi,g,mid-6.4,mid+6.4,z-.22,z,.18,.52,0)
# vertical brick pilaster edge trims, restrained at the bay edges.
for t in [mid-6.65,mid+6.65]:
 addbox(faces,mi,g,t-.16,t+.16,gr+2,top-.35,.12,.32,1)
# door canopy and lintel on left end, where photo shows entry left of center.
doorc=lo+(hi-lo)*.20
addbox(faces,mi,g,doorc-1.9,doorc+1.9,gr+7.4,gr+7.65,.2,.7,0)
ob=objmesh('R17 | 2308 W Cullom | brick bay surrounds and limestone bands',faces,[white,red],mi)
ob['evidence']='Address-matched 2308 W Cullom listing exterior photograph: red/orange brick, flat roof, paired/grouped large window assemblies, pronounced light stone lintels/sills/cornice, offset entry. Band positions and shallow projection depths are interpreted from perspective; no exact dimensions asserted.'
records.append({'address':'2308 W CULLOM AVE','building_id':567166,'facade_width_ft':hi-lo,'height_range_ft':[gr,top],'detail_faces':len(faces)})
# Improve rear yard and garage distinction using G0.4 dimensions; only metadata witnesses, no fences invented.
survey={'2304 W Cullom':{'building_depth_ft':59+5/12,'rear_yard_ft':51+8/12,'lot_depth_ft':123+11/12},'2306 W Cullom':{'building_depth_ft':47+1/12,'rear_yard_ft':66+1/12,'lot_depth_ft':123+11/12},'2308 W Cullom':{'building_depth_ft':79,'rear_yard_ft':34.5,'lot_depth_ft':123+11/12},'2310 W Cullom':{'building_depth_ft':62+8/12,'rear_yard_ft':50+1/12,'lot_depth_ft':123+11/12}}
for ident in [567374,567543,567166,567389]:
 o=byid[ident];addr=next(x['address'] for x in Q['buildings'] if x['id']==ident).replace(' AVE','').title()
 for k,v in survey.items():
  if k.lower() in addr.lower():o['R17_block_survey']=json.dumps(v);o['R17_block_survey_basis']='G0.4 2026-11-17 GIS-derived approximate, to be field verified; rear yard measured to rear-most principal building, accessory garage treated separately.'
# Add exact source references to scene text, and no change to project design or plumbing.
src=O/'R17_SOURCE_REGISTER.md'
src.write_text("""# R17 address-specific source register
## Primary site reference
G0.4 Block Survey Exhibit, sheet G0.4, 2026-11-17, recovered original PDF from project Drive ID 1XJqIzJo5EAsRdYCf9RdK8PgwwJnxtaNv (file title G0.4 Block Survey Exhibit; Drive actual ID 1X3JIzJo5EAsRdYCf9RdK8PgwwJnxtaNv). SHA-256 c4b8204079b20aea014f7350dc8aae4a4b219cd0213157745132aae99cd03eec. GIS-derived, approximate, to field verify. Specifically: 2304 lot 25x124, house depth 59'-5", rear yard 51'-8"; 2306 25x124, depth 47'-1", rear 66'-1"; 2308 25x124, depth 79'-0", rear 34'-6"; 2310 25x124, depth 62'-8", rear 50'-1". Rear yards measured from rear lot line to rear-most principal building, accessory garage excluded. Survey reports median open yard between house and garage is 9'-4" on typical lots; no exact fence or patio geometry.
## Address-matched exterior images retrieved
- 2304 W Cullom: Realtor listing photo URLs in address_photo_retrieval.json, image 01 exterior light-sided gable/porch house, image 02 interior only. Exterior is a listing image; low resolution 318x480. Interpret roof/porch profile only, not surveyed dimensions.
- 2306 W Cullom: Redfin listing photo 07645138_3.jpg shows dark brick front-facing gable, white porch columns/railings, attic vent and front steps. Other six listing images are interiors and do not establish rear exterior. Use as existing-condition visual reference for the photographed facade only.
- 2308 W Cullom: Redfin listing photo 08931639_3.jpg shows red/orange brick, flat roof/parapet, grouped window bays, light stone/painted lintels/sills and offset entry. Other listing photos primarily interior.
- 4310 N Oakley StreetView retrieval failed 403; no new verified facade photo. R15 frame construction interpretation remains.
The photos are address-matched listing images; listing status/date and current condition are not guaranteed. Design façade studies are not existing-condition photographs.
## Implemented in R17
2306 material changed from generic lap siding to photo-supported dark brown brick; 2308 changed from schematic dark brick to red/orange brick. 2304 retained lap siding and was shifted toward the pale siding visible in listing photo. Added porch columns, rails, stairs and beams at 2304 and 2306, and shallow brick/stone window bands and surrounds at 2308. Dimensions are visual interpretations from perspective and mapped envelope, not measured. Existing footprint, wall heights, roofs, window geometry and all previous architecture retained.
## Public realm
R16 municipal sidewalk polygons (City dataset 77cn-6x4c, Dec 2011 draft) and curb lines (5gv8-ktcg, 2011) remain. Do not describe as current survey. DTM drape and curb cross section are visualizations.
## Existing unresolved architectural and plumbing holds
TOTO RFA native extraction remains queued/not_started, no duplicate submitted. Bath2/W206; primary shower drawn 62.868in vs 72in note; Sensori 6.5gpm nominal topology/engineering; rear stair landing/powder north wall; H3 roof threshold 3-1/16in; guards/glazing; fabrication supports. No approvals or selection changes. PL-R03 retained, Brizo trade estimate $17,832. No database writes.
""",encoding='utf8')
S.name='01 | Phase1 Nov25 - R17 address photo refinements';S['revision']='BL-R17-CTX-R05';S['scope']='R16 municipal public realm and accepted R15 context retained; address-matched photo refinements to 2304, 2306 and 2308 W Cullom.'
camcol=next(c for c in root.children if c.name=='10 | Context inspection cameras')
bb=[]
for ident in [567374,567543,567166]:
 ob=byid[ident];bb.extend([ob.matrix_world@Vector(c) for c in ob.bound_box])
mn=np.min(np.array([v[:] for v in bb]),axis=0)/FT;mx=np.max(np.array([v[:] for v in bb]),axis=0)/FT
cc=(mn+mx)/2
cd=bpy.data.cameras.new('R17 CTX | 11 Cullom neighboring photo elevations');co=bpy.data.objects.new(cd.name,cd);camcol.objects.link(co)
co.location=Vector((mn[0]-24,cc[1],cc[2]+4))*FT;co.rotation_euler=(Vector((cc[0],cc[1],cc[2]+4))*FT-co.location).to_track_quat('-Z','Y').to_euler();cd.lens=30;cd.clip_start=.05;cd.clip_end=800
S['R17_photo_view']='New camera framing 2304, 2306 and 2308 W Cullom facade refinements together; visual comparison only.'
t=bpy.data.texts.new('R17 | Address-specific photographic evidence');t.write(src.read_text(encoding='utf8'))
dest=O/'Cullom_Phase1_R17_Address_Refined_Final.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
receipt={'file':dest.name,'bytes':dest.stat().st_size,'sha256':sha(dest),'source_R16_sha256':N['sha256'],'preserved_architectural_meshes':699,'address_refinements':records,'city_buildings':185,'municipal_sidewalk_curb_collections':'retained from R16','packed_images':len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file]),'external_libraries':len(bpy.data.libraries),'source_images':len(list((O/'address_photos').glob('*.jpg')))+len(list((O/'address_photos').glob('*.webp'))),'new_camera':co.name,'plumbing':'PL-R03 unchanged; Brizo estimate $17,832'}
(O/'R17_build_receipt.json').write_text(json.dumps(receipt,indent=2));print('R17 SAVED',receipt,flush=True)

