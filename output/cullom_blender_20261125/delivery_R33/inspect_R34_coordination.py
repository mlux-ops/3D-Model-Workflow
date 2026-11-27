import bpy
import json
import os
import re
from mathutils import Vector

root = os.path.dirname(bpy.data.filepath)
out_path = os.path.join(root, "reports", "R34_COORDINATION_EVIDENCE_R01.json")
terms = re.compile(r"(?i)(garage|open.?space|15.?ft|225.?sf|driveway|curb|oakley|foundation|footing|lintel|cmu|fire.?separation|waterproof|roof.?drain|scupper|downspout|doghouse|mechanical|boiler|water.?heater|dryer.?exhaust|W206|bath.?2|sensori|rear stair|headroom|landing|guard|handrail)")

def bounds(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [[round(min(p[i] for p in pts), 5), round(max(p[i] for p in pts), 5)] for i in range(3)]

def props(o):
    d = {}
    for k in o.keys():
        if k == "_RNA_UI": continue
        try:
            v = o[k]
            d[k] = v if isinstance(v, (str, int, float, bool)) or v is None else str(v)
        except Exception:
            d[k] = "<unreadable>"
    return d

scene_records = []
for s in bpy.data.scenes:
    if not re.search(r"(?i)(Phase1 Nov25|R20|R21|R22|R23|R26|R33 \| Source|R33 \| Upper stair)", s.name):
        continue
    hits = []
    for o in s.objects:
        if terms.search(o.name) or any(terms.search(c.name) for c in o.users_collection):
            hits.append({
                "name": o.name,
                "type": o.type,
                "bounds": bounds(o),
                "collections": sorted(c.name for c in o.users_collection),
                "hide_render": bool(o.hide_render),
                "props": props(o),
            })
    cam = s.camera
    scene_records.append({
        "scene": s.name,
        "objects": len(s.objects),
        "camera": None if not cam else {"name": cam.name, "location": [round(float(v),5) for v in cam.matrix_world.translation], "rotation": [round(float(v),5) for v in cam.rotation_euler], "lens": float(cam.data.lens), "ortho_scale": float(cam.data.ortho_scale) if cam.data.type == "ORTHO" else None},
        "matching_objects": len(hits),
        "objects_of_interest": hits,
    })

dupe = []
for o in bpy.data.objects:
    if o.name.endswith(".001") and terms.search(o.name):
        base = bpy.data.objects.get(o.name[:-4])
        if base and base.type == o.type:
            dupe.append({"name": o.name, "base": base.name, "same_data": o.data == base.data, "same_bounds": bounds(o) == bounds(base), "collections": sorted(c.name for c in o.users_collection)})

report = {"blend": bpy.data.filepath, "scenes": scene_records, "matching_duplicate_objects": dupe}
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("WROTE", out_path)
for s in scene_records:
    print("SCENE", s["scene"], "OBJECTS", s["objects"], "MATCHES", s["matching_objects"], "CAM", None if not s["camera"] else s["camera"]["name"])
    for o in s["objects_of_interest"]:
        if re.search(r"(?i)(garage|open.?space|15.?ft|225.?sf|driveway|curb|oakley|foundation|footing|lintel|cmu|fire.?separation|waterproof|roof.?drain|scupper|downspout|doghouse)", o["name"]):
            print("  OBJ", o["name"], o["bounds"], o["collections"], o["props"])
print("DUPLICATE_NAMED_OBJECTS", len(dupe))
for d in dupe[:100]: print("  DUP", d)
