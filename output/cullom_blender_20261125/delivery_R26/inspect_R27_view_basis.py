import bpy,json
from mathutils import Vector
s=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
for o in s.objects:
 if o.type=='CAMERA' and ('CTX' in o.name or 'Cullom' in o.name or 'Oakley' in o.name or 'rear' in o.name.lower()):
  print(json.dumps({'name':o.name,'loc':[round(x,3) for x in o.location],'rot':[round(x,3) for x in o.rotation_euler],'lens':o.data.lens,'ortho':o.data.ortho_scale,'type':o.data.type,'props':dict(o.items())},default=str))
for cn in ['01 | Lower level -5ft2in','02 | First floor +5ft4in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']:
 c=bpy.data.collections[cn]
 print('\nCOLLECTION',cn,'count',len(c.all_objects))
 for sub in c.children:
  print('SUB',sub.name,'count',len(sub.objects))
  for o in sub.objects:
   if o.type=='MESH':
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]; mn=[min(p[i] for p in pts) for i in range(3)];mx=[max(p[i] for p in pts) for i in range(3)]
    print(o.name,'dims_ft',[round((mx[i]-mn[i])*3.28084,2) for i in range(3)],'center_ft',[round((mx[i]+mn[i])/2*3.28084,2) for i in range(3)],'props',dict(o.items()))
