import bpy,json,re
from mathutils import Vector
out={'objects':[],'collections':[],'scenes':[]}
for s in bpy.data.scenes:
 out['scenes'].append({'name':s.name,'objects':len(s.objects)})
for c in bpy.data.collections:
 if any(k in c.name.lower() for k in ['phase1','interior','roof','stair','opening','window','door']): out['collections'].append({'name':c.name,'objects':len(c.objects)})
keys=re.compile(r'floor|slab|roof|doghouse|helix|stair|tread|riser|landing|W101|W104|W108|W113|G01|door|window|powder|passage|shower|sauna|laundry|WH-1|water heater',re.I)
for o in bpy.data.objects:
 if keys.search(o.name):
  bb=[o.matrix_world@Vector(c) for c in o.bound_box] if o.type=='MESH' else []
  if bb:
   mn=[min(p[i] for p in bb) for i in range(3)]; mx=[max(p[i] for p in bb) for i in range(3)]
  else: mn=mx=None
  out['objects'].append({'name':o.name,'type':o.type,'dims':[round(x,4) for x in o.dimensions],'loc':[round(x,4) for x in o.matrix_world.translation],'min':mn,'max':mx,'collections':[c.name for c in o.users_collection],'hide_render':o.hide_render,'hide_viewport':o.hide_viewport})
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\reports\R32_DXF_TARGET_OBJECTS.json';open(p,'w').write(json.dumps(out,indent=2));print('scenes',len(out['scenes']),'collections',len(out['collections']),'objects',len(out['objects']));
for o in out['objects']:
 if any(k in o['name'].lower() for k in ['doghouse','helix','2f to roof','W104','W108','W113','floor','slab']):print(o['name'],o['dims'],o['min'],o['max'],o['collections'])
