# 2300 W Cullom | native SketchUp-to-Blender conversion, 2026-11-25
import bpy, json, gzip, pathlib, hashlib, math, collections, re, sys, time
import numpy as np
from mathutils import Matrix, Vector
from array import array
P=pathlib.Path(__file__).resolve().parent
SRC=P/'native_geometry_R01.json.gz'
ASSETS=P/'recovered_assets'
OUT=P/'delivery_R01'; OUT.mkdir(exist_ok=True)
A=json.load(gzip.open(SRC,'rt',encoding='utf8'))
D={d['id']:d for d in A['definitions']}; M={m['id']:m for m in A['materials']}
assert len(D)==1833 and len(M)==158
assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='e3632e623f983a2915af56c65bad04ef9d008ffefa80c66ad9be91516f6ba1b7'
assert all((ASSETS/m['texture']).is_file() for m in M.values() if m.get('texture'))
IN=.0254; FT=.3048
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; scene.name='Cullom | Native model + Phase 1 coordination'
scene.unit_settings.system='IMPERIAL';scene.unit_settings.scale_length=1.0;scene.unit_settings.length_unit='FEET'
scene['source_skp_sha256']=A['meta']['source_sha256'];scene['source_extraction_sha256']=hashlib.sha256(SRC.read_bytes()).hexdigest()
scene['model_authority']='Nov 22 2026 saved ID Rev C SketchUp geometry. Nov 25 reduced Phase 1 schematic controls scope, but native footprint, stair/core and roof dimensions are not yet coordinated. No geometric scaling to force a schematic match.'
scene['finish_authority']='Original native material and UV evidence preserved. C.02 Sensori upgrade selection is in live finish database; no invented fixture mounting geometry.'
scene['live_finish_database']='https://app.smartsheet.com/sheets/M9qJcjMp4wcwRH73gcG43FcHg4RM9jj3rVGhxJq1'
def coll(name,parent=None):
 c=bpy.data.collections.new(name);(parent or scene.collection).children.link(c);return c
hier=coll('00 | Source component hierarchy')
core=coll('01 | House + site - Nov22 native geometry')
review=coll('02 | Phase 2 + unresolved options - excluded in working view')
archive=coll('03 | Native hidden and superseded - preserved')
refs=coll('04 | Nov25 schematic targets - reference only')
camcol=coll('05 | Inspection cameras and lighting')
grp={}; stats=collections.Counter(); report=[]; excluded=[]
def sub(parent,name):
 k=(parent.name,name)
 if k not in grp:grp[k]=coll(name,parent)
 return grp[k]
def linear(x):
 x=max(0,min(1,x));return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
images={}
for i,m in M.items():
 if m.get('texture'):
  img=bpy.data.images.load(str(ASSETS/m['texture']),check_existing=False)
  img.name=f"SU {i:03d} | {m['name'].strip()}"
  img.pack(); images[i]=img
  assert img.size[0]>0 and img.size[1]>0 and img.packed_file
def pbr(m):
 name=m['name'].lower()
 if 'glass' in name or 'glaz' in name or name=='verre': return (0.,.10,True)
 if any(x in name for x in ['bronze','chrome','stainless','metal','aluminum','aluminium','brass','titanium','steel','kohler - cp','faucet - chrome']):
  if 'paint' in name or 'powder coat' in name:return (.08,.46,False)
  return (.82,.28,False)
 if any(x in name for x in ['linen','boucle','fabric','leather','paper','carpet','rubber']):return (0,.84,False)
 if any(x in name for x in ['wood','oak','cedar','walnut','birch','cherry','lumber','pine']):return (0,.47,False)
 if any(x in name for x in ['marble','quartzite','porcelain','tile','stone','limestone','countertop']):return (0,.36,False)
 if 'concrete' in name or 'masonry' in name or 'asphalt' in name:return (0,.75,False)
 return (0,.61,False)
def surface(nt,mid,uvname,x=0,y=0):
 m=M.get(mid,{'name':'Default','color':[204,204,204,255],'opacity':1.,'use_opacity':False})
 nodes=nt.nodes; links=nt.links
 b=nodes.new('ShaderNodeBsdfPrincipled');b.location=(x,y)
 color=tuple(linear(c/255.) for c in m.get('color',[204,204,204])[:3])
 b.inputs['Base Color'].default_value=(*color,1)
 met,rough,glass=pbr(m);b.inputs['Metallic'].default_value=met;b.inputs['Roughness'].default_value=rough
 if mid in images:
  u=nodes.new('ShaderNodeUVMap');u.uv_map=uvname;u.location=(x-520,y)
  t=nodes.new('ShaderNodeTexImage');t.image=images[mid];t.extension='REPEAT';t.location=(x-280,y)
  links.new(u.outputs['UV'],t.inputs['Vector']);links.new(t.outputs['Color'],b.inputs['Base Color'])
 if glass:
  b.inputs['Transmission Weight'].default_value=.75;b.inputs['IOR'].default_value=1.45
  op=float(m.get('opacity',.35)) if m.get('use_opacity') or m.get('opacity',1)<.99 else .5
  tr=nodes.new('ShaderNodeBsdfTransparent');tr.location=(x,y-240)
  mix=nodes.new('ShaderNodeMixShader');mix.location=(x+220,y);mix.inputs[0].default_value=max(.08,min(.98,op))
  links.new(tr.outputs[0],mix.inputs[1]);links.new(b.outputs[0],mix.inputs[2]);return mix.outputs[0]
 return b.outputs[0]
materials={}
def getmat(f,b=None):
 if b is None or b==f:b=f
 key=(f,b)
 if key in materials:return materials[key]
 def name(i):
  if i is None:return 'Default'
  n=M[i]['name'].strip()
  if i==20:n='Finish White Oak Herringbone (source Chevron)'
  return f'SU {i:03d} | {n}'
 nm=name(f) if f==b else f'SU face {f if f is not None else -1}/{b if b is not None else -1} | {name(f).split(" | ")[-1]}'
 ma=bpy.data.materials.new(nm[:60]); ma.use_nodes=True
 ma['source_front_material_id']=f if f is not None else -1;ma['source_back_material_id']=b if b is not None else -1
 if f in M:
  m=M[f];ma['source_name']=m['name'];ma['source_color_srgb']=m['color'];ma['source_opacity']=m['opacity'];ma['source_texture']=m.get('texture') or '';ma['shading_basis']='Source color/texture + visualization roughness/metallic interpretation'
  col=tuple(linear(v/255.) for v in m['color'][:3]);ma.diffuse_color=(*col,1)
 else:ma.diffuse_color=(.61,.61,.61,1)
 nt=ma.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');o.location=(650,0)
 fs=surface(nt,f,'SU Front UV',0,100)
 if b!=f:
  bs=surface(nt,b,'SU Back UV',0,-520);geo=nt.nodes.new('ShaderNodeNewGeometry');geo.location=(260,330)
  mx=nt.nodes.new('ShaderNodeMixShader');mx.location=(480,0);nt.links.new(geo.outputs['Backfacing'],mx.inputs[0]);nt.links.new(fs,mx.inputs[1]);nt.links.new(bs,mx.inputs[2]);fs=mx.outputs[0]
 nt.links.new(fs,o.inputs['Surface']);materials[key]=ma
 ma.use_fake_user=True
 return ma
for mid in M:getmat(mid,mid)
getmat(None,None)
tags=sorted({f['tag'] for d in list(D.values())+[A['root']] for f in d['faces']})
tag_index={t:i for i,t in enumerate(tags)}
scene['source_face_tag_index_json']=json.dumps(tags,ensure_ascii=False)
def transform(t):
 m=Matrix([list(t[r::4]) for r in range(4)])
 for j in range(3):m[j][3]*=IN
 return m
def uv_at(q,idx,default=(0.,0.)):
 if not q or idx>=len(q):return default
 v=q[idx];z=v[2] if len(v)>2 else 1
 if abs(z)<1e-15:return default
 return (v[0]/z,v[1]/z)
def make_mesh(did,part,fs,inherit):
 key=(did,part,inherit)
 if key in meshcache:return meshcache[key]
 vs=[];vd={};polys=[];uv1=[];uv2=[];nr=[];fids=[];fronts=[];backs=[];tagids=[];slots=[];slotmap={};mi=[];flips=0;dropped=0
 for f in fs:
  front=f['fm'] if f['fm'] is not None else inherit
  back=f['bm'] if f['bm'] is not None else front
  pair=(front,back)
  if pair not in slotmap:slotmap[pair]=len(slots);slots.append(getmat(front,back))
  ids=[]
  for v in f['v']:
   co=tuple(float(x)*IN for x in v)
   if co not in vd:vd[co]=len(vs);vs.append(co)
   ids.append(vd[co])
  for j in range(0,len(f['i']),3):
   ix=list(f['i'][j:j+3]);v0,v1,v2=(Vector(vs[ids[q]]) for q in ix)
   cr=(v1-v0).cross(v2-v0)
   if len(set(ids[q] for q in ix))<3 or cr.length_squared<1e-24:dropped+=1;continue
   vn=[Vector(f['n'][q]) if f.get('n') and q<len(f['n']) else cr.normalized() for q in ix]
   avg=vn[0]+vn[1]+vn[2]
   if avg.length_squared>1e-16 and cr.dot(avg)<-1e-12:ix[1],ix[2]=ix[2],ix[1];vn[1],vn[2]=vn[2],vn[1];flips+=1
   polys.append(tuple(ids[q] for q in ix));mi.append(slotmap[pair]);fids.append(int(f['pid']));fronts.append(-1 if front is None else front);backs.append(-1 if back is None else back);tagids.append(tag_index[f['tag']])
   for q,v in zip(ix,vn):
    u=uv_at(f.get('uv'),q);u2=uv_at(f.get('buv'),q,u)
    uv1.extend(u);uv2.extend(u2);nr.append(tuple(v.normalized()) if v.length_squared>1e-16 else tuple(cr.normalized()))
 if not polys:
  meshcache[key]=(None,{'drop':dropped,'flip':flips,'count':0,'source':sum(len(f['i'])//3 for f in fs)})
  return meshcache[key]
 dname=D[did]['name'] if did in D else 'Root'
 me=bpy.data.meshes.new(f'D{did} | {dname[:35]} | {part[:12]}')
 me.from_pydata(vs,[],polys);me.update()
 if len(me.polygons)!=len(polys) or len(me.loops)!=len(uv1)//2:raise RuntimeError('unexpected topology from '+str(key))
 for s in slots:me.materials.append(s)
 me.polygons.foreach_set('material_index',mi)
 for attr,values in [('SU_Face_PID',fids),('SU_Front_Mat_ID',fronts),('SU_Back_Mat_ID',backs),('SU_Tag_Index',tagids)]:
  at=me.attributes.new(attr,'INT','FACE');at.data.foreach_set('value',values)
 for nm,values in [('SU Front UV',uv1),('SU Back UV',uv2)]:
  lay=me.uv_layers.new(name=nm)
  try:lay.uv.foreach_set('vector',values)
  except (AttributeError,TypeError):lay.data.foreach_set('uv',values)
 me.uv_layers.active_index=0
 try:
  me.polygons.foreach_set('use_smooth',[True]*len(polys))
  me.normals_split_custom_set(nr)
 except Exception as e:stats['normal_api_fallback_meshes']+=1;print('NORMAL WARN',me.name,str(e),flush=True)
 me['source_definition_id']=did;me['source_face_group']=part;me['source_triangles']=sum(len(f['i'])//3 for f in fs);me['removed_degenerate_triangles']=dropped;me['reoriented_triangles']=flips;me['source_front_back_uv_preserved']=True
 record={'drop':dropped,'flip':flips,'count':len(polys),'source':me['source_triangles']}
 meshcache[key]=(me,record)
 stats['unique_meshes']+=1;stats['unique_triangles']+=len(polys)
 return meshcache[key]
meshcache={}
garage_pids={6097345,6097346,6095701,10022226,10022258,10022290,10022322,10022354,10022386,10022418,10022450,10022482}
roof_pids={6097588,6097589,6097590,6097591,6097592,6097593,6097594}
explicit_options={7304658:'Unapproved library wall study',6098098:'Nonarchitectural scale figure'}
def disposition(path,pid,tag,visible,parentstatus):
 if not visible:return 'archive','Source-hidden tag/entity or ancestor'
 if parentstatus=='review':return 'review','Ancestor excluded for Phase 1 working view'
 if pid in garage_pids:return 'review','Nov25 Phase 1 excludes garage / grade-link construction'
 if pid in roof_pids:return 'review','Earlier roof furniture / deck study not Phase 1 design authority'
 if pid in explicit_options:return 'review',explicit_options[pid]
 return 'core','Source-visible native geometry; phase and dimensional coordination outstanding'
def level(b):
 lo,hi=b[0][2]/FT,b[1][2]/FT
 if hi-lo>12.1:return '00 Multi-level'
 if (lo+hi)/2<4.35:return '01 Lower level / grade'
 if (lo+hi)/2<15.65:return '02 First floor'
 if (lo+hi)/2<26.15:return '03 Second floor'
 return '04 Roof'
def category(n,t,b,rootpid,me):
 n=(n+' '+t).lower()
 if rootpid==6934208 or any(x in n for x in ['stair','helix','handrail','top rail','tread','riser']):return 'Stairs and guards'
 if any(x in n for x in ['plumbing','toilet',' wc','tub','faucet','sink','shower','basin','vanity','lavatory']):return 'Plumbing and bath elements'
 if 'window' in n or 'door' in n or 'glazing' in n:return 'Openings and glazing'
 if any(x in n for x in ['cabinet','millwork','kitchen','pantry','vanity','wardrobe','closet','shelf','shelv','casework']):return 'Millwork and cabinetry'
 if 'wall' in n or rootpid==6098103 or 'facade' in n:return 'Walls and enclosure'
 if 'floor' in n or 'slab' in n or 'roof' in n or 'ceiling' in n:return 'Slabs roofs and ceilings'
 if any(x in n for x in ['furniture','chair','table','sofa','bed','dining','book']):return 'Furniture and interior objects'
 if 'site' in n or rootpid in [5608203,5731942,6098100]:return 'Site and exterior features'
 dominant=collections.Counter()
 for pp in me.polygons:
  ma=me.materials[pp.material_index];dominant[ma.get('source_name','').lower()]+=pp.area
 dm=dominant.most_common(1)[0][0] if dominant else ''
 dims=(np.array(b[1])-np.array(b[0]))/FT
 if any(x in dm for x in ['glass','glaz','verre']):return 'Openings and glazing'
 if dims[2]<.9 and max(dims[0],dims[1])>4:return 'Slabs roofs and ceilings'
 if dims[2]>5.5 and min(dims[0],dims[1])<1.7:return 'Walls and enclosure'
 if 'millwork' in dm:return 'Millwork and cabinetry'
 return 'Other architectural and interior elements'
def bnd(me,w):
 coords=np.empty(len(me.vertices)*3,dtype=np.float64)
 me.vertices.foreach_get('co',coords)
 xyz=coords.reshape(-1,3); t=np.array(w,dtype=float);q=xyz@t[:3,:3].T+t[:3,3]
 return [q.min(0).tolist(),q.max(0).tolist()]
def nice(n,pid,cat):
 n=re.sub(r'\s+',' ',n).strip()
 if re.match(r'^Group(?:#|\d|$)',n,re.I):n=cat.split(' and ')[0]+' | '+n
 return f'{n[:43]} | SU {pid}'
def walk(d,par,world,path,inherit,visible,status,why,rootpid,ownername,ownertag,pid):
 did=d['id'] if 'id' in d else -1
 parts=collections.defaultdict(list)
 for f in d['faces']:
  own=bool(f['tag_visible']) and not f['hidden']
  parts[('visible' if own else 'hidden')+' | '+f['tag']].append(f)
 for part,fs in parts.items():
  me,rr=make_mesh(did,part,fs,inherit)
  stats['expanded_source_triangles']+=rr['source'];stats['expanded_degenerate_removed']+=rr['drop'];stats['expanded_winding_corrections']+=rr['flip']
  if me is None:continue
  own=part.startswith('visible | ')
  native_vis=visible and own
  st,rs=(status,why) if native_vis else ('archive','Source-hidden face or ancestor')
  bb=bnd(me,world)
  # Separate detached older garage components only when fully beyond the native rear plane;
  # do not delete site grades or mixed house geometry.
  if st=='core' and rootpid in [6098100,6098101,6098099] and bb[0][0]/FT>=61.3 and bb[1][2]/FT>4.0:
   st,rs='review','Detached rear geometry beyond native house rear; Phase 1 excludes garage'
  parentcol={'core':core,'review':review,'archive':archive}[st]
  lev=level(bb);cat=category(ownername,ownertag,bb,rootpid,me)
  if rootpid in [5608203,5731942]:lev='05 Site / context'
  dest=sub(sub(parentcol,lev),cat+' | '+lev.split(' ',1)[0]+' | '+st)
  ob=bpy.data.objects.new(nice(ownername,pid,cat),me);dest.objects.link(ob)
  if par:ob.parent=par
  ob.matrix_basis=Matrix.Identity(4)
  ob['source_path']=path;ob['source_instance_pid']=int(pid);ob['source_definition_id']=did;ob['source_part']=part;ob['source_instance_name']=ownername;ob['source_tag']=ownertag;ob['source_visible']=native_vis;ob['review_disposition']=st;ob['review_reason']=rs
  ob['source_expected_matrix_json']=json.dumps([list(row) for row in world],separators=(',',':'))
  ob['source_bounds_m_json']=json.dumps(bb,separators=(',',':'))
  stats['mesh_objects']+=1;stats[st+'_triangles']+=rr['count'];stats[st+'_mesh_objects']+=1
  if native_vis:stats['visible_source_triangles']+=rr['count']
  if st=='review':excluded.append({'path':path,'pid':pid,'name':ownername,'part':part,'reason':rs,'bounds_m':bb,'triangles':rr['count']})
  report.append({'object':ob.name,'path':path,'definition':did,'part':part,'disposition':st,'source_visible':native_vis,'triangles':rr['count'],'source_triangles':rr['source'],'dropped':rr['drop'],'matrix':[list(row) for row in world],'bounds_m':bb})
 for c in d['children']:
  pp=path+'/'+str(c['pid']); rrpid=c['pid'] if rootpid==0 else rootpid
  cv=visible and c['tag_visible'] and not c['hidden'];cs,cr=disposition(pp,c['pid'],c['tag'],cv,status)
  local=transform(c['transform']);cw=world@local
  name=c['name'] or D[c['def']]['name'] or f"Component {c['def']}"
  e=bpy.data.objects.new(f'{name[:44]} | SU {c["pid"]}',None);hier.objects.link(e);e.empty_display_type='PLAIN_AXES';e.empty_display_size=.025
  if par:e.parent=par
  e.matrix_basis=local;e.hide_render=True
  e['source_path']=pp;e['source_pid']=int(c['pid']);e['source_definition_id']=c['def'];e['source_tag']=c['tag'];e['source_instance_name']=name;e['source_visible']=cv;e['source_transform_inches_json']=json.dumps(c['transform'],separators=(',',':'))
  stats['component_instances']+=1
  walk(D[c['def']],e,cw,pp,c['mat'] if c['mat'] is not None else inherit,cv,cs,cr,rrpid,name,c['tag'],c['pid'])
walk(A['root'],None,Matrix.Identity(4),'root',None,True,'core','Root source',0,'Root geometry','Layer0',0)
print('CONVERSION',dict(stats),flush=True)
assert stats['component_instances']==2092
assert stats['expanded_source_triangles']==174166
assert stats['visible_source_triangles']+sum(r['dropped'] for r in report if r['source_visible'])==62667
assert stats['expanded_source_triangles']==stats['expanded_degenerate_removed']+sum(stats[k+'_triangles'] for k in ('core','review','archive'))
# Datum reference only: stated schematic dimensions/setbacks; no replacement building surfaces.
def wire_rect(name,x0,y0,x1,y1,z):
 v=[(x*FT,y*FT,z*FT) for x,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
 me=bpy.data.meshes.new(name);me.from_pydata(v,[(0,1),(1,2),(2,3),(3,0)],[])
 ob=bpy.data.objects.new(name,me);refs.objects.link(ob);ob.display_type='WIRE';ob.show_in_front=True;ob.hide_render=True;ob['authority']='Nov25 schematic cover; schematic reference datum assumed x from Cullom and y from Oakley. Survey and registration remain unverified.'
 return ob
wire_rect('P1 body target | 46ft4in x 25ft7in',15.5,3.75,15.5+46+4/12,3.75+25+7/12,5.68)
wire_rect('P1 roof enclosure target | 15ft5-3/8in x 12ft9-3/4in',21+11/12,13,21+11/12+15+5.375/12,13+12+9.75/12,26.68)
# Explicit note that roof offset orientation/datum and building elevation are reference-only.
refs['authority']='Nov25 cover, not for permit; stated plan dimensions; no final datum registration. Do not use as construction geometry.'
# Architectural inspection cameras (source coordinates in feet).
def camera(name,pos,target,lens=28):
 c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);camcol.objects.link(o);o.location=Vector(pos)*FT;o.rotation_euler=(Vector(target)*FT-o.location).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.clip_start=.025;c.clip_end=250;o['purpose']='Inspection viewpoint, not designed fixture location';return o
cams={}
cams['01_Exterior_Corner']=camera('01 Exterior | Cullom and Oakley',(-24,-37,19),(30,15,16),31)
cams['02_Exterior_Oakley']=camera('02 Exterior | Oakley elevation',(35,-52,17),(34,15,15),38)
cams['03_Kitchen']=camera('03 Interior | Kitchen and dining',(32,13,10.65),(18,23,9.7),21)
cams['04_Stair']=camera('04 Interior | Helix stair',(32.5,15.8,10.8),(41.5,23.4,14.4),19)
cams['05_Living']=camera('05 Interior | Living / gallery',(55,9.2,10.7),(39,16.5,10.3),22)
cams['06_Lower_Level']=camera('06 Interior | Lower-level rec room',(55,12.2,.15),(44,13.5,-.25),22)
# Camera candidates based on model positions, subject to inspection and adjustment.
def area(name,loc,target,power,size):
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);camcol.objects.link(o);o.location=Vector(loc)*FT;o.rotation_euler=(Vector(target)*FT-o.location).to_track_quat('-Z','Y').to_euler();o['purpose']='Temporary visualization light; not a scheduled fixture';return o
sun=bpy.data.lights.new('Inspection daylight','SUN');sun.energy=2.2;sun.angle=math.radians(10);so=bpy.data.objects.new('Inspection daylight',sun);camcol.objects.link(so);so.rotation_euler=(math.radians(27),math.radians(-30),math.radians(-38))
area('Daylight fill - temporary',(-12,-18,36),(28,15,12),3000,12)
area('Kitchen inspection fill',(25,16,13.8),(21,21,8.7),190,2.2)
area('Stair inspection fill',(34,17,14.1),(41,23,9.8),180,1.8)
area('Living inspection fill',(53,11,14.1),(46,14,9.5),200,2.3)
area('Lower-level inspection fill',(53,12,3.35),(46,12,-3),150,2.0)
scene.world=bpy.data.worlds.new('Neutral daylight environment');scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.74,.81,1,1);bg.inputs['Strength'].default_value=.35
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.view_settings.view_transform='AgX';scene.camera=cams['01_Exterior_Corner']
# Different view layers preserve original saved source visibility and Phase1 focus independently.
vl=scene.view_layers[0];vl.name='01 Phase 1 coordination - NOT final geometry'
native=scene.view_layers.new('02 Native Nov22 visibility')
for v in [vl,native]:
 for lc in v.layer_collection.children:
  if lc.collection in [archive,refs]:lc.exclude=True
  if lc.collection==review:lc.exclude=(v==vl)
native.use=False
# Set workspace initial view to architectural corner and clean material viewport.
bpy.context.window.view_layer=vl
bpy.context.view_layer.update()
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_distance=30;sp.region_3d.view_location=Vector((30,15,15))*FT
   sp.region_3d.view_rotation=cams['01_Exterior_Corner'].rotation_euler.to_quaternion()
   sp.region_3d.view_perspective='PERSP';sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.overlay.show_extras=False
# Embedded usage and authority notes.
t=bpy.data.texts.new('READ ME | 2300 W Cullom model authority')
t.write("""2300 W Cullom | 26-030 | Native conversion R01 | 2026-11-25
Actual source: Nov22 ID Rev C id_source.skp, exact extracted geometry; no new building geometry substituted.
Default view layer = Phase 1 coordination, NOT approved final Phase 1 geometry.
Second view layer retains source-visible older garage, roof study and design alternatives.
Archive collection preserves native hidden/superseded geometry, not intended for simultaneous display.
Reference-only outline collection contains Nov25 body and roof enclosure dimensions; unregistered and excluded from rendering.
Source dimensions, openings, stair geometry, component transformations and material face assignments retained. Known source/model disagreement remains (Nov25 schematic smaller footprint, roof enclosure 198 SF, no garage). Do not scale furniture/walls to force plan match.
Source-material textures packed. PBR roughness and metallic parameters interpreted for visualization, not manufacturer-certified finishes.
Sensori and other PL-R03 selections are procurement coordination records; existing modeled plumbing specimens are legacy source geometry, not exact installed products. No speculative fixture mounting geometry.
Inspection lighting is temporary, not a lighting design or circuit specification.
Finish database: https://app.smartsheet.com/sheets/M9qJcjMp4wcwRH73gcG43FcHg4RM9jj3rVGhxJq1
""")
bpy.ops.file.pack_all()
scene['inspection_camera_names']=json.dumps({k:o.name for k,o in cams.items()})
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Cullom_Native_Design_R01.blend'),compress=True)
data={'revision':'BL-R01','source':A['meta'],'source_archive_sha256':hashlib.sha256(SRC.read_bytes()).hexdigest(),'stats':dict(stats),'source_materials':len(M),'packed_textures':len(images),'mesh_instances':report,'phase1_exclusions':excluded,'camera_names':{k:o.name for k,o in cams.items()},'collections':[(c.name,len(c.objects)) for c in bpy.data.collections]}
(OUT/'conversion_receipt.json').write_text(json.dumps(data,indent=2),encoding='utf8')
print('SAVED',OUT/'Cullom_Native_Design_R01.blend',dict(stats),flush=True)

