import bpy, json, hashlib
from pathlib import Path
from mathutils import Vector

root=Path(bpy.data.filepath).resolve().parent
scene=bpy.context.scene
def bb(o):
    ps=[o.matrix_world @ Vector(v) for v in o.bound_box]
    return [[min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]]

objects=list(bpy.data.objects)
types={}
for o in objects: types[o.type]=types.get(o.type,0)+1
images=[]
for im in bpy.data.images:
    images.append({"name":im.name,"packed":bool(im.packed_file),"size":list(im.size)})
libraries=[x.filepath for x in bpy.data.libraries]
unlinked=[o.name for o in objects if not o.users_collection]
doors=[o for o in objects if o.name.startswith("R19 |") and "door_mark" in o]
door_marks=sorted(set(str(o.get("door_mark")) for o in doors))
window_marks={}
for mark in ("W104","W108","W113"):
    head=bpy.data.objects.get(mark+" | head")
    wall=bpy.data.objects.get(mark+" | head wall")
    if head and wall:
        def size(o,axis):
            p=[o.matrix_world @ Vector(v) for v in o.bound_box]
            return (max(x[axis] for x in p)-min(x[axis] for x in p))*39.37007874015748
        axis=1 if mark=="W104" else 0
        window_marks[mark]={"frame_width_in":size(head,axis),"opening_width_in":size(wall,axis)}
roof_pavers=bpy.data.objects.get("R19 | Roof pavers - pattern extended")
roof_cover=bpy.data.objects.get("R19 | Main roof cover envelope - design intent")
new=[o for o in objects if o.name.startswith("R19 |")]
cam_names=[o.name for o in objects if o.type=="CAMERA"]
report={"file":str(bpy.data.filepath),"scene":scene.name,"object_count":len(objects),"object_types":types,
        "collection_count":len(bpy.data.collections),"material_count":len(bpy.data.materials),"images":images,
        "unpacked_images":[x["name"] for x in images if not x["packed"]],"external_libraries":libraries,"unlinked_objects":unlinked,
        "new_R19_objects":len(new),"door_objects":len(doors),"door_marks":door_marks,"window_marks":window_marks,
        "roof_paver_faces":len(roof_pavers.data.polygons) if roof_pavers else None,
        "roof_cover_bounds_m":bb(roof_cover) if roof_cover else None,"cameras":cam_names,
        "scene_frame":scene.frame_current}
(root/"R19_VALIDATION.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
