import bpy, json, re
from mathutils import Vector
from pathlib import Path

out=Path(bpy.data.filepath).resolve().parent/'R19_SITE_GEOMETRY_INSPECTION_R01.json'
def bb(o):
    pts=[o.matrix_world @ Vector(v) for v in o.bound_box]
    return [[min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]]
terms=re.compile(r'parcel|lot|property|survey|drive|apron|garage|fence|alley|curb|sidewalk|parkway|2300|site datum|grade|boundary|building footprint|roof|P1_',re.I)
rows=[]
for o in bpy.data.objects:
    if terms.search(o.name) or any(terms.search(c.name) for c in o.users_collection):
        rows.append({'name':o.name,'type':o.type,'collections':[c.name for c in o.users_collection], 'bounds_m':bb(o),'dimensions_m':list(o.dimensions),'hide_viewport':o.hide_viewport,'hide_render':o.hide_render,'props':{k:o[k] for k in o.keys() if k!='_RNA_UI'}})
data={'file':bpy.data.filepath,'scene':bpy.context.scene.name,'count':len(rows),'objects':rows}
out.write_text(json.dumps(data,indent=2,default=str),encoding='utf-8')
print(json.dumps({'output':str(out),'count':len(rows),'sample':rows[:30]},indent=2,default=str))
