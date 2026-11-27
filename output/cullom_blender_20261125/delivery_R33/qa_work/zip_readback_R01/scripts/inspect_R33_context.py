import bpy
import json
import os
from mathutils import Vector

blend_path = bpy.data.filepath
root = os.path.dirname(blend_path)
out_path = os.path.join(root, "reports", "R33_CONTEXT_VISIBILITY_AUDIT.json")

def walk_layer(layer, depth=0):
    c = layer.collection
    return {
        "name": c.name,
        "depth": depth,
        "objects": len(c.objects),
        "exclude": bool(layer.exclude),
        "hide_viewport": bool(layer.hide_viewport),
        "hide_render": bool(layer.collection.hide_render),
        "hide_viewport_collection": bool(layer.collection.hide_viewport),
        "children": [walk_layer(ch, depth + 1) for ch in layer.children],
    }

def flatten(tree):
    out = [tree]
    for ch in tree["children"]:
        out.extend(flatten(ch))
    return out

records = []
for scene in bpy.data.scenes:
    if not scene.name.startswith("R33 |"):
        continue
    cam = scene.camera
    camrec = None
    if cam:
        camrec = {
            "name": cam.name,
            "location": [round(float(v), 5) for v in cam.matrix_world.translation],
            "rotation_euler": [round(float(v), 5) for v in cam.rotation_euler],
            "lens": float(cam.data.lens),
        }
    layer_records = []
    for layer in scene.view_layers:
        tree = walk_layer(layer.layer_collection)
        flat = flatten(tree)
        layer_records.append({
            "name": layer.name,
            "collection_tree": tree,
            "excluded_collections": [x["name"] for x in flat if x["exclude"]],
            "hidden_render_collections": [x["name"] for x in flat if x["hide_render"]],
            "hidden_viewport_collections": [x["name"] for x in flat if x["hide_viewport"] or x["hide_viewport_collection"]],
        })
    context_objects = []
    for obj in scene.objects:
        if obj.name.startswith("CTX BLDG") or obj.name.startswith("CTX tree") or "facade study" in obj.name.lower():
            context_objects.append({
                "name": obj.name,
                "collections": sorted(c.name for c in obj.users_collection),
                "hidden_render": bool(obj.hide_render),
                "hide_viewport": bool(obj.hide_viewport),
            })
    records.append({
        "scene": scene.name,
        "object_count": len(scene.objects),
        "camera": camrec,
        "view_layers": layer_records,
        "context_objects_in_scene": len(context_objects),
        "context_objects": context_objects,
    })

os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)
print("WROTE", out_path)
for r in records:
    print(r["scene"], "objects", r["object_count"], "camera", r["camera"],
          "ctx", r["context_objects_in_scene"])
    for l in r["view_layers"]:
        print("  LAYER", l["name"], "EXCLUDED", l["excluded_collections"],
              "HIDDEN_RENDER", l["hidden_render_collections"])
