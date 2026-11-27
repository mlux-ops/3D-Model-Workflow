import bpy
import os
import json
import hashlib
import datetime
import re

blend_path = bpy.data.filepath
root = os.path.dirname(blend_path)
reports_dir = os.path.join(root, "reports")
renders_dir = os.path.join(root, "renders")
os.makedirs(reports_dir, exist_ok=True)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def file_record(path):
    exists = bool(path and os.path.isfile(path))
    rec = {"path": path, "exists": exists}
    if exists:
        rec["bytes"] = os.path.getsize(path)
    return rec

scenes = list(bpy.data.scenes)
r33_scenes = [s for s in scenes if s.name.startswith("R33 |")]
scene_records = []
for s in scenes:
    scene_records.append({
        "name": s.name,
        "objects": len(s.objects),
        "camera": s.camera.name if s.camera else None,
        "engine": s.render.engine,
        "resolution": [int(s.render.resolution_x), int(s.render.resolution_y)],
        "filepath": s.render.filepath,
    })

image_records = []
missing_images = []
for im in bpy.data.images:
    rec = {"name": im.name, "source": im.source, "packed": bool(im.packed_file)}
    if im.source not in {"GENERATED", "VIEWER"} and im.filepath:
        resolved = bpy.path.abspath(im.filepath, library=im.library)
        rec["filepath"] = im.filepath
        rec["resolved_path"] = resolved
        rec["exists"] = os.path.isfile(resolved)
        if not rec["exists"] and not im.packed_file:
            missing_images.append(rec)
    image_records.append(rec)

font_records = []
missing_fonts = []
for font in bpy.data.fonts:
    if font.filepath:
        builtin = font.filepath == "<builtin>"
        resolved = None if builtin else bpy.path.abspath(font.filepath, library=font.library)
        rec = {"name": font.name, "filepath": font.filepath, "resolved_path": resolved,
               "builtin": builtin,
               "packed": bool(getattr(font, "packed_file", None)),
               "exists": builtin or os.path.isfile(resolved)}
        font_records.append(rec)
        if not rec["exists"] and not rec["packed"]:
            missing_fonts.append(rec)

library_records = []
missing_libraries = []
for lib in bpy.data.libraries:
    resolved = bpy.path.abspath(lib.filepath)
    rec = {"filepath": lib.filepath, "resolved_path": resolved, "exists": os.path.isfile(resolved)}
    library_records.append(rec)
    if not rec["exists"]:
        missing_libraries.append(rec)

stair_pattern = re.compile(r"(?i)^2F to roof \| (?:tread|riser) 18(?:\.\d+)?$")
stair_objects = []
for obj in bpy.data.objects:
    if stair_pattern.search(obj.name):
        from mathutils import Vector
        world_corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        world_bounds = [[round(min(v[i] for v in world_corners), 6), round(max(v[i] for v in world_corners), 6)] for i in range(3)]
        stair_objects.append({
            "name": obj.name,
            "type": obj.type,
            "location": [round(float(v), 6) for v in obj.matrix_world.translation],
            "dimensions": [round(float(v), 6) for v in obj.dimensions],
            "world_bounds": world_bounds,
            "collections": sorted(c.name for c in obj.users_collection),
        })

render_register_path = os.path.join(reports_dir, "R33_FINAL_RENDER_REGISTER.json")
render_register = []
if os.path.isfile(render_register_path):
    with open(render_register_path, "r", encoding="utf-8-sig") as f:
        render_register = json.load(f)
render_records = []
for item in render_register:
    path = os.path.join(renders_dir, item.get("file", ""))
    rec = dict(item)
    rec.update(file_record(path))
    render_records.append(rec)

blend_exists = os.path.isfile(blend_path)
baseline_path = os.path.normpath(os.path.join(root, "..", "delivery_R32", "Cullom_Phase1_R32_Interior_Exterior_Presentation.blend"))
baseline = file_record(baseline_path)
if baseline.get("exists"):
    baseline["sha256"] = sha256_file(baseline_path)

report = {
    "project": "2300 W Cullom Avenue",
    "job": "26-030",
    "release": "BL-R33",
    "validation_time_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "blender_version": bpy.app.version_string,
    "blender_build_hash": bpy.app.build_hash.decode("utf-8", "replace") if isinstance(bpy.app.build_hash, bytes) else str(bpy.app.build_hash),
    "blend": {**file_record(blend_path), "sha256": sha256_file(blend_path) if blend_exists else None},
    "baseline_R32": baseline,
    "counts": {
        "scenes": len(scenes),
        "r33_scenes": len(r33_scenes),
        "objects": len(bpy.data.objects),
        "meshes": sum(1 for o in bpy.data.objects if o.type == "MESH"),
        "mesh_datablocks": len(bpy.data.meshes),
        "materials": len(bpy.data.materials),
        "images": len(bpy.data.images),
        "collections": len(bpy.data.collections),
        "cameras": len(bpy.data.cameras),
        "fonts": len(bpy.data.fonts),
        "libraries": len(bpy.data.libraries),
    },
    "r33_scenes_without_camera": [s.name for s in r33_scenes if s.camera is None],
    "r33_scenes": [s.name for s in r33_scenes],
    "scene_records": scene_records,
    "images": image_records,
    "missing_unpacked_images": missing_images,
    "fonts": font_records,
    "missing_fonts": missing_fonts,
    "libraries": library_records,
    "missing_libraries": missing_libraries,
    "stair_18_objects": stair_objects,
    "render_register": {
        "path": render_register_path,
        "entries": len(render_records),
        "missing_files": [r for r in render_records if not r.get("exists")],
        "files": render_records,
    },
}

out = os.path.join(reports_dir, "R33_NATIVE_QA_R01.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("R33_NATIVE_QA_WRITTEN", out)
print("COUNTS", json.dumps(report["counts"], sort_keys=True))
print("R33_SCENES_WITHOUT_CAMERA", json.dumps(report["r33_scenes_without_camera"]))
print("MISSING_IMAGES", len(missing_images), "MISSING_FONTS", len(missing_fonts), "MISSING_LIBRARIES", len(missing_libraries))
print("STAIR_18_OBJECTS", json.dumps(stair_objects))
print("RENDER_ENTRIES", len(render_records), "MISSING_RENDER_FILES", len(report["render_register"]["missing_files"]))
