import bpy,json
from mathutils import Vector
from pathlib import Path
out=Path('delivery_R20/R20_GARAGE_GEOMETRY_R01.json')
result={'file':bpy.data.filepath,'scenes':[]}
def bounds(o):
 pts=[o.matrix_basis@Vector(v) for v in o.bound_box]; mn=[min(p[i] for p in pts) for i in range(3)];mx=[max(p[i] for p in pts) for i in range(3)];return {'min':mn,'max':mx,'dims':[mx[i]-mn[i] for i in range(3)]}
for cn in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
 c=bpy.data.collections.get(cn)
 if not c: c=next((x for x in bpy.data.collections if x.name.startswith(cn.replace(' | NOT SELECTED',''))),None)
 if not c: continue
 objs=[]; pts=[]
 for o in c.objects:
  b=bounds(o) if o.type=='MESH' else None
  if b: pts.extend([Vector(b['min']),Vector(b['max'])])
  if o.type=='MESH':objs.append({'name':o.name,'bounds':b,'location':list(o.location),'rotation':list(o.rotation_euler),'dimensions':list(o.dimensions),'props':dict(o.items())})
 union={'min':[min(p[i] for p in pts) for i in range(3)],'max':[max(p[i] for p in pts) for i in range(3)]}
 union['dims']=[union['max'][i]-union['min'][i] for i in range(3)]
 result['scenes'].append({'collection':c.name,'count':len(c.objects),'union':union,'objects':objs})
out.write_text(json.dumps(result,indent=2,default=str),encoding='utf-8'); print(out); print(json.dumps([{'collection':s['collection'],'union':s['union'],'slab':next((o['bounds'] for o in s['objects'] if 'floor slab' in o['name']),None),'roof':next((o['bounds'] for o in s['objects'] if 'roof assembly' in o['name']),None),'apron':next((o['bounds'] for o in s['objects'] if 'access apron' in o['name']),None)} for s in result['scenes']],indent=2))
