import bpy,json
from mathutils import Vector
from pathlib import Path
p=Path(bpy.data.filepath)
def bb(o,world=True):
    m=o.matrix_world if world else o.matrix_basis
    pts=[m@Vector(v) for v in o.bound_box]
    mn=[min(v[i] for v in pts) for i in range(3)]; mx=[max(v[i] for v in pts) for i in range(3)]
    return {'min':[round(x,4) for x in mn],'max':[round(x,4) for x in mx],'dims':[round(mx[i]-mn[i],4) for i in range(3)]}
for cn in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
    c=bpy.data.collections[cn]
    print('\n###',cn,'COLLECTION',dict(c.items()))
    for o in c.objects:
        print(json.dumps({'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'loc':list(o.location),'rot':list(o.rotation_euler),'scale':list(o.scale),'dim':list(o.dimensions),'local':bb(o,False),'world':bb(o,True),'data':o.data.name if o.data else None,'verts':len(o.data.vertices) if o.type=='MESH' else None,'props':dict(o.items())},default=str))
for sname in ['01 | Phase1 Nov25 - R18 extended adjacent context','R22 | Final property - Garage Option A axis corrected','R22 | Final property - Garage Option B axis corrected']:
 s=bpy.data.scenes[sname]
 print('SCENE',sname,'obj',len(s.objects),'collroot',[(c.name,len(c.all_objects)) for c in s.collection.children])
