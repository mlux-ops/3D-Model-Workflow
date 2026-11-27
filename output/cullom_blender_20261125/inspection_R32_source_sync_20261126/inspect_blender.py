import bpy, json, os, math
from mathutils import Vector
out={"blender":bpy.app.version_string,"file":bpy.data.filepath,"scenes":[],"objects":[],"materials":[],"images":[]}
for s in bpy.data.scenes:
    out['scenes'].append({"name":s.name,"objects":len(s.objects),"camera":s.camera.name if s.camera else None,"render": [s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],"engine":s.render.engine,"world":s.world.name if s.world else None})
for o in bpy.data.objects:
    if o.type in {'MESH','CURVE','FONT','EMPTY','CAMERA','LIGHT'}:
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box] if o.type=='MESH' else []
        dims=[round(v,4) for v in o.dimensions]
        loc=[round(v,4) for v in o.matrix_world.translation]
        out['objects'].append({"name":o.name,"type":o.type,"dims":dims,"loc":loc,"collections":[c.name for c in o.users_collection],"material_slots":[m.material.name if m.material else None for m in o.material_slots],"hide_render":o.hide_render,"hide_viewport":o.hide_viewport})
for m in bpy.data.materials:
    out['materials'].append({"name":m.name,"nodes":m.use_nodes,"diffuse":list(m.diffuse_color)})
for i in bpy.data.images:
    out['images'].append({"name":i.name,"packed":bool(i.packed_file),"size":list(i.size),"filepath":i.filepath})
p=os.environ.get('CULLom_INSPECT_OUT',r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\inspection_R32_source_sync_20261126\R32_BLEND_INSPECTION.json')
with open(p,'w',encoding='utf-8') as f: json.dump(out,f,indent=2)
print('INSPECTED',len(out['scenes']),'scenes',len(out['objects']),'objects',len(out['materials']),'materials',len(out['images']),'images')
