import bpy,re
from mathutils import Vector
for s in bpy.data.scenes:
 print('SCENE',s.name,'objects',len(s.objects))
 for o in s.objects:
  if re.search(r'(?i)(garage|option a|option b|cmu|lintel|door|foundation|footing|deck|pergola)',o.name):
   bb=[o.matrix_world @ Vector(v) for v in o.bound_box]
   bounds=[[round(min(p[i] for p in bb),4),round(max(p[i] for p in bb),4)] for i in range(3)]
   print('OBJ',o.name,o.type,'bounds',bounds,'dim',[round(v,4) for v in o.dimensions],'coll',[c.name for c in o.users_collection])
