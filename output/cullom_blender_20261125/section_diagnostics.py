import bpy, json, pathlib, math, numpy as np, collections
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R01'
S=bpy.context.scene;V=bpy.context.view_layer;V.update()
R=json.loads((O/'conversion_receipt.json').read_text(encoding='utf8'))
levels={'LL':-0.5,'1F':10.5,'2F':21.0,'ROOF':29.5}
slices={k:[] for k in levels};objs=[];mats=collections.Counter()
for r in R['mesh_instances']:
 if r['disposition']!='core':continue
 ob=bpy.data.objects[r['object']]; co=np.empty(len(ob.data.vertices)*3);ob.data.vertices.foreach_get('co',co);t=np.array(ob.matrix_world);q=(co.reshape(-1,3)@t[:3,:3].T+t[:3,3])/.3048
 b=np.array([q.min(0),q.max(0)]);nm=ob['source_instance_name'];cat=ob.users_collection[0].name
 material=collections.Counter({m.name:0 for m in ob.data.materials if m})
 for f in ob.data.polygons:
  if len(f.vertices)!=3:continue
  x=q[list(f.vertices)];mn=x[:,2].min();mx=x[:,2].max();material[ob.data.materials[f.material_index].name]+=f.area
  for k,z in levels.items():
   if mn>z or mx<z or mx-mn<1e-8:continue
   ps=[]
   for i in range(3):
    a,b2=x[i],x[(i+1)%3]
    if (a[2]-z)*(b2[2]-z)<=0 and abs(a[2]-b2[2])>1e-8:
     pp=a+(b2-a)*(z-a[2])/(b2[2]-a[2]);ps.append(pp[:2].tolist())
   if len(ps)==2 and math.dist(*ps)>.02:slices[k].append([*ps,nm,cat])
 dom=material.most_common(1)[0][0] if material else ''
 objs.append({'name':ob.name,'source':nm,'category':cat,'path':ob['source_path'],'bounds_ft':b.tolist(),'material':dom})
for k,v in slices.items(): print('SLICE',k,len(v),flush=True)
(P/'section_diagnostics.json').write_text(json.dumps({'slices':slices,'objects':objs},separators=(',',':')),encoding='utf8')
print('MATERIALS',[(m.name,m.get('source_name'),m.get('source_color_srgb'),m.get('source_texture')) for m in bpy.data.materials if m.get('source_texture')],flush=True)
print('ROOT CORE',[(o['source'],o['bounds_ft'],o['material']) for o in objs if any(q in o['source'].lower() for q in ['kitchen','shower','bath','stairs','stair','living','floor','ceiling','roof','guard','door','garage'])][:90],flush=True)

