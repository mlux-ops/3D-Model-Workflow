import bpy
import json
import os
import re
from mathutils import Vector

root = os.path.dirname(bpy.data.filepath)
reports = os.path.join(root, "reports")
os.makedirs(reports, exist_ok=True)

def bounds(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    return [[round(min(p[i] for p in pts), 5), round(max(p[i] for p in pts), 5)] for i in range(3)]

def props(obj):
    out = {}
    for k in obj.keys():
        if k == "_RNA_UI":
            continue
        try:
            v = obj[k]
            if isinstance(v, (str, int, float, bool)) or v is None:
                out[k] = v
            elif hasattr(v, "to_list"):
                out[k] = v.to_list()
            else:
                out[k] = str(v)
        except Exception:
            out[k] = "<unreadable>"
    return out

def collection_tree(c, depth=0):
    objs = list(c.objects)
    return {
        "name": c.name,
        "depth": depth,
        "objects": len(objs),
        "hide_render": bool(c.hide_render),
        "hide_viewport": bool(c.hide_viewport),
        "object_names": [o.name for o in objs[:40]],
        "children": [collection_tree(ch, depth + 1) for ch in c.children],
    }

def flatten(t):
    a = [t]
    for c in t["children"]:
        a.extend(flatten(c))
    return a

terms = re.compile(r"(?i)(garage|open.?space|15.?ft|225.?sf|driveway|curb|oakley|foundation|footing|lintel|cmu|fire.?separation|waterproof|roof.?drain|scupper|downspout|doghouse|stair|riser|tread|landing|guard|handrail|mechanical|boiler|water.?heater|dryer.?exhaust|W206|bath.?2|sensori)")
object_records = []
for o in bpy.data.objects:
    if terms.search(o.name) or any(terms.search(c.name) for c in o.users_collection):
        object_records.append({
            "name": o.name,
            "type": o.type,
            "location": [round(float(v), 5) for v in o.matrix_world.translation],
            "dimensions": [round(float(v), 5) for v in o.dimensions],
            "bounds": bounds(o),
            "collections": sorted(c.name for c in o.users_collection),
            "hide_render": bool(o.hide_render),
            "hide_viewport": bool(o.hide_viewport),
            "props": props(o),
        })

scene_records = []
for s in bpy.data.scenes:
    cam = s.camera
    scene_records.append({
        "name": s.name,
        "objects": len(s.objects),
        "camera": None if not cam else {
            "name": cam.name,
            "location": [round(float(v), 5) for v in cam.matrix_world.translation],
            "rotation": [round(float(v), 5) for v in cam.rotation_euler],
            "lens": float(cam.data.lens),
            "ortho": float(cam.data.ortho_scale) if cam.data.type == "ORTHO" else None,
        },
        "props": props(s),
    })

roots = [collection_tree(c) for c in bpy.data.collections if c.name in [x.name for x in bpy.context.scene.collection.children]]
all_collections = [collection_tree(c) for c in bpy.data.collections if c.users == 0]
top = [collection_tree(c) for c in bpy.context.scene.collection.children]

stair_records = [o for o in object_records if re.search(r"(?i)2F to roof|rear stair|tread 1[4-8]|riser 1[4-8]", o["name"])]
garage_scenes = [s for s in scene_records if re.search(r"(?i)garage|open.space|Phase 2|site plan|site aerial", s["name"])]

report = {
    "blend": bpy.data.filepath,
    "blender_version": bpy.app.version_string,
    "scene_count": len(bpy.data.scenes),
    "object_count": len(bpy.data.objects),
    "mesh_objects": sum(1 for o in bpy.data.objects if o.type == "MESH"),
    "mesh_datablocks": len(bpy.data.meshes),
    "materials": len(bpy.data.materials),
    "images": len(bpy.data.images),
    "collections": len(bpy.data.collections),
    "scenes": scene_records,
    "garage_and_phase2_scenes": garage_scenes,
    "top_level_collections_current_scene": top,
    "objects_matching_coordination_terms": object_records,
    "stair_objects": stair_records,
}

out = os.path.join(reports, "R34_BASELINE_INSPECTION_R01.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("WROTE", out)
print("COUNTS", json.dumps({k: report[k] for k in ["scene_count", "object_count", "mesh_objects", "mesh_datablocks", "materials", "images", "collections"]}))
print("SCENES")
for s in scene_records:
    print("SCENE", s["name"], "OBJECTS", s["objects"], "CAM", None if not s["camera"] else s["camera"]["name"])
print("GARAGE_PHASE2_SCENES")
for s in garage_scenes:
    print("OPTION", s["name"], s["objects"])
print("KEY_OBJECTS", len(object_records), "STAIR_OBJECTS", len(stair_records))
for o in stair_records:
    print("STAIR", o["name"], o["dimensions"], o["bounds"], o["collections"], o["hide_render"])
