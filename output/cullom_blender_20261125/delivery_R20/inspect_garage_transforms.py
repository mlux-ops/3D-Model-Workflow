import bpy,json
from mathutils import Vector
out={}
for cn in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
 c=bpy.data.collections.get(cn); rows=[]
 for o in c.objects:
  rows.append({'name':o.name,'location':list(o.location),'matrix_translation':list(o.matrix_world.translation),'dimensions':list(o.dimensions),'type':o.type})
 out[cn]=rows
for s in bpy.data.scenes:
 if s.name.startswith('R20 |'):
  out[s.name]={'camera':s.camera.name if s.camera else None,'cam_loc':list(s.camera.location) if s.camera else None}
print(json.dumps(out,indent=2))
