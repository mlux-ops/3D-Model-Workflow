import bpy,json
from mathutils import Vector
ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']
def rows(c):
 out=[]
 for o in c.objects:
  if o.type=='MESH':
   pts=[o.matrix_basis@Vector(v) for v in o.bound_box]; mn=[min(v[i] for v in pts) for i in range(3)]; mx=[max(v[i] for v in pts) for i in range(3)];
   out.append({'name':o.name,'dims_m':[round(mx[i]-mn[i],3) for i in range(3)],'center_m':[round((mx[i]+mn[i])/2,3) for i in range(3)],'parent':o.parent.name if o.parent else None})
 return out
print(json.dumps({'A':rows(ca),'B':rows(cb)},indent=2))
