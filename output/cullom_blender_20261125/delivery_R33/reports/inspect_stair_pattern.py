import bpy,json,math
from mathutils import Vector
out=[]
for n in ['2F to roof | tread 15','2F to roof | tread 16','2F to roof | tread 17','2F to roof | riser 16','2F to roof | riser 17']:
 o=bpy.data.objects.get(n)
 if not o: continue
 pts=[o.matrix_world@Vector(c) for c in o.bound_box]
 cen=sum((p for p in pts),Vector())/len(pts)
 out.append({'name':n,'centroid':[round(v,6) for v in cen],'bounds':[[min(p[i] for p in pts),max(p[i] for p in pts)] for i in range(3)],'vertices':[[round(v,6) for v in (o.matrix_world@v.co)] for v in o.data.vertices] if o.type=='MESH' else []})
print(json.dumps(out,indent=2))
