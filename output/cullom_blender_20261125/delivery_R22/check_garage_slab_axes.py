import bpy,json
from mathutils import Vector
for cn in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
 c=next(x for x in bpy.data.collections if x.name==cn)
 o=next(x for x in c.objects if x.type=='MESH' and 'floor slab' in x.name)
 pts=[o.matrix_basis@Vector(v) for v in o.bound_box]; mn=[min(p[i] for p in pts) for i in range(3)];mx=[max(p[i] for p in pts) for i in range(3)]
 print(cn,{'slab_X_ft':round((mx[0]-mn[0])*3.280839895,3),'slab_Y_ft':round((mx[1]-mn[1])*3.280839895,3),'center_ft':[round((mx[i]+mn[i])/2*3.280839895,3) for i in range(2)],'status':c.get('R22_siting_status')})
