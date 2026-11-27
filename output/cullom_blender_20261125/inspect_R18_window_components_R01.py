import bpy
import json
from mathutils import Vector
from pathlib import Path

ROOT = Path(bpy.path.abspath("//"))
OUT = ROOT / "R18_WINDOW_COMPONENTS_R01.json"

def bounds_world(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    mins = [min(p[i] for p in pts) for i in range(3)]
    maxs = [max(p[i] for p in pts) for i in range(3)]
    return {"min_m": mins, "max_m": maxs,
            "size_in": [(maxs[i] - mins[i]) * 39.37007874015748 for i in range(3)]}

def obj_record(o):
    props = {}
    for k in o.keys():
        if k == "_RNA_UI":
            continue
        try:
            v = o[k]
            if hasattr(v, "to_list"):
                v = v.to_list()
            elif not isinstance(v, (str, int, float, bool, list, tuple, dict)):
                v = str(v)
            props[k] = v
        except Exception:
            props[k] = "<unreadable>"
    return {
        "name": o.name,
        "type": o.type,
        "collections": sorted(c.name for c in o.users_collection),
        "location_m": list(o.location),
        "rotation_euler": list(o.rotation_euler),
        "scale": list(o.scale),
        "dimensions_m": list(o.dimensions),
        "bounds": bounds_world(o),
        "verts": len(o.data.vertices) if o.type == "MESH" else None,
        "faces": len(o.data.polygons) if o.type == "MESH" else None,
        "materials": [m.name if m else None for m in o.data.materials] if o.type == "MESH" else [],
        "parent": o.parent.name if o.parent else None,
        "props": props,
    }

records = []
for o in bpy.data.objects:
    name = o.name.upper()
    mark = str(o.get("window_mark", "")).upper()
    if mark in {"W104", "W108", "W113"} or any(t in name for t in ("W104", "W108", "W113")):
        records.append(obj_record(o))

wall_objects = []
roof_objects = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    if "P1_1F" in o.name and ("wall" in o.name.lower() or "opening" in o.name.lower()):
        wall_objects.append(obj_record(o))
    if "A104" in o.name or "roof deck" in o.name.lower() or "condenser screen" in o.name.lower():
        roof_objects.append(obj_record(o))

data = {
    "blend_file": bpy.data.filepath,
    "scene": bpy.context.scene.name,
    "object_count": len(bpy.data.objects),
    "window_objects": records,
    "wall_objects": wall_objects,
    "roof_objects": roof_objects,
}
OUT.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
print(json.dumps({"output": str(OUT), "window_objects": len(records),
                  "wall_objects": len(wall_objects), "roof_objects": len(roof_objects)}, indent=2))
