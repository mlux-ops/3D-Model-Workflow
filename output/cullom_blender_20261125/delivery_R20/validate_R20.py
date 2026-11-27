import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
root=Path(bpy.data.filepath).resolve().parent
def walk(l,name):
    if l is None:return None
    if l.collection.name==name:return l.exclude
    for c in l.children:
        v=walk(c,name)
        if v is not None:return v
    return None
def bounds(o):
    p=[o.matrix_world @ Vector(v) for v in o.bound_box]
    return [[min(x[i] for x in p) for i in range(3)],[max(x[i] for x in p) for i in range(3)]]
scenes={}
for s in bpy.data.scenes:
    if s.name.startswith('R20 |'):
        vl=s.view_layers[0]
        scenes[s.name]={'camera':s.camera.name if s.camera else None,
          'option_A_excluded':walk(vl.layer_collection,'PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'),
          'option_B_excluded':walk(vl.layer_collection,'PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'),
          'scene_objects':len(s.objects)}
images=[{'name':i.name,'packed':bool(i.packed_file),'size':list(i.size)} for i in bpy.data.images]
new=[o for o in bpy.data.objects if o.name.startswith('R20 |')]
garageA=[o for o in bpy.data.objects if any(c.name=='PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED' for c in o.users_collection)]
garageB=[o for o in bpy.data.objects if any(c.name=='PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED' for c in o.users_collection)]
report={'file':bpy.data.filepath,'blender_version':bpy.app.version_string,'active_scene':bpy.context.scene.name,'scene_count':len(bpy.data.scenes),'scenes':scenes,'objects':len(bpy.data.objects),'meshes':sum(o.type=='MESH' for o in bpy.data.objects),'cameras':sum(o.type=='CAMERA' for o in bpy.data.objects),'lights':sum(o.type=='LIGHT' for o in bpy.data.objects),'collections':len(bpy.data.collections),'materials':len(bpy.data.materials),'images':images,'unpacked_images':[i['name'] for i in images if not i['packed']],'external_libraries':[x.filepath for x in bpy.data.libraries],'unlinked_objects':[o.name for o in bpy.data.objects if not o.users_collection],'R20_objects':len(new),'garage_A_objects':len(garageA),'garage_B_objects':len(garageB),'garage_A_bounds':[bounds(o) for o in garageA if o.type=='MESH'],'garage_B_bounds':[bounds(o) for o in garageB if o.type=='MESH'],'R19_window_dimensions':{m:{s:((bounds(bpy.data.objects[m+' | '+s])[1][0 if m!='W104' else 1]-bounds(bpy.data.objects[m+' | '+s])[0][0 if m!='W104' else 1])*39.37007874) for s in ['head','head wall']} for m in ['W104','W108','W113']}}
(root/'R20_VALIDATION.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k not in ('images','garage_A_bounds','garage_B_bounds')},indent=2))
