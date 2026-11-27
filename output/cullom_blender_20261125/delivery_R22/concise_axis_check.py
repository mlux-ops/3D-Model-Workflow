import bpy,json
from mathutils import Vector

def bb(o):
 p=[o.matrix_basis@Vector(v) for v in o.bound_box]; mn=[min(x[i] for x in p) for i in range(3)];mx=[max(x[i] for x in p) for i in range(3)];return [round(mx[i]-mn[i],4) for i in range(3)],[round((mx[i]+mn[i])/2,4) for i in range(3)]
for cn in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
 c=next(x for x in bpy.data.collections if x.name==cn)
 print('\n',cn)
 for o in c.objects:
  if o.type=='MESH' and ('floor slab' in o.name or 'roof assembly' in o.name or 'access apron' in o.name): print(o.name,'world_dims,center=',bb(o),'location=',tuple(round(x,4) for x in o.location),'rot=',tuple(round(x,4) for x in o.rotation_euler))
for cn in ['01 | Lower level -5ft2in','02 | First floor +5ft4in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in']:
 c=next(x for x in bpy.data.collections if x.name==cn)
 print('BUILDING',cn,[(o.name,bb(o)) for o in c.objects if o.type=='MESH' and ('wall assemblies - CAD profile' in o.name or 'floor slab' in o.name or 'roof deck' in o.name)])
