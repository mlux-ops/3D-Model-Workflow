"""Read-only room-face and wall-sightline probe on the staged corrected r01 model."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import json
import runpy
import sys
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
PRIOR = PROJECT / "output/wieland_bathroom_continuation_20261122/native"
unit = sys.argv[sys.argv.index("--") + 1]
assert unit in ("North", "South") and "--disable-autoexec" in sys.argv
path = Path(bpy.data.filepath).resolve()
assert path == (ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend").resolve()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


reference = runpy.run_path(str(PRIOR / "native_signatures.py"))
file_digest = reference["file_digest"]
source = next(row for row in read(ROOT / "evidence/r01/baseline-sources.json") if row["unit"] == unit)
native = read(ROOT / "evidence/r01" / f"{unit}-native-baseline.json")
assert file_digest(path) == source["sha256"]
assert reference["object_states"]() == native["objectStates"]
rooms = [room for room in read(PRIOR / "checks/room-geometry-inputs.json")[unit] if "primary" not in room["name"].lower()]


def bbox(points):
    return [[min(p[k] for p in points), max(p[k] for p in points)] for k in range(3)]


def intersects(a, b):
    return all(a[k][1] >= b[k][0] and a[k][0] <= b[k][1] for k in range(3))


def clip_polygon(vertices, box):
    result = vertices
    for axis in range(3):
        for threshold, keep_greater in ((box[axis][0], True), (box[axis][1], False)):
            if not result:
                return []
            clipped = []
            a = result[-1]
            a_inside = a[axis] >= threshold if keep_greater else a[axis] <= threshold
            for b in result:
                b_inside = b[axis] >= threshold if keep_greater else b[axis] <= threshold
                if a_inside != b_inside:
                    t = (threshold-a[axis])/(b[axis]-a[axis])
                    clipped.append([a[k]+t*(b[k]-a[k]) for k in range(3)])
                if b_inside:
                    clipped.append(list(b))
                a, a_inside = b, b_inside
            result = clipped
    return result


eligible = set()
def collect(layer, allowed=True):
    allowed = allowed and not layer.exclude and not layer.collection.hide_render
    if allowed:
        eligible.update(o.name for o in layer.collection.objects if not o.hide_render)
    for child in layer.children:
        collect(child, allowed)
collect(bpy.context.view_layer.layer_collection)

search_boxes = {room["id"]: [[room["bounds"][2*k]-.15, room["bounds"][2*k+1]+.15] for k in range(3)] for room in rooms}
wall_cache = []
for obj in bpy.context.scene.objects:
    if obj.type != "MESH" or obj.name not in eligible:
        continue
    if not any(token in obj.name.lower() for token in ("wall", "shower")):
        continue
    object_bounds = bbox([list(obj.matrix_world @ Vector(v)) for v in obj.bound_box])
    if not any(intersects(object_bounds, box) for box in search_boxes.values()):
        continue
    vertices = [list(obj.matrix_world @ v.co) for v in obj.data.vertices]
    normal_matrix = obj.matrix_world.to_3x3().inverted().transposed()
    polygons = []
    for polygon in obj.data.polygons:
        verts = [vertices[index] for index in polygon.vertices]
        polygons.append({"index": polygon.index, "materialSlot": polygon.material_index,
                         "material": obj.material_slots[polygon.material_index].material.name if polygon.material_index < len(obj.material_slots) and obj.material_slots[polygon.material_index].material else None,
                         "worldNormal": list((normal_matrix @ polygon.normal).normalized()),
                         "worldVertices": verts, "worldBounds": bbox(verts)})
    wall_cache.append({"object": obj.name, "data": obj.data.name, "worldBounds": object_bounds,
                       "polygons": polygons, "modifiers": [modifier.name for modifier in obj.modifiers],
                       "tree": BVHTree.FromPolygons(vertices, [list(p.vertices) for p in obj.data.polygons], all_triangles=False)})

room_records = []
for room in rooms:
    box = search_boxes[room["id"]]
    surfaces = []
    for wall in wall_cache:
        if not intersects(wall["worldBounds"], box):
            continue
        polygons = []
        for polygon in wall["polygons"]:
            if not intersects(polygon["worldBounds"], box):
                continue
            clipped = clip_polygon(polygon["worldVertices"], box)
            if len(clipped) >= 3:
                polygons.append({**polygon, "searchClippedVertices": clipped})
        if polygons:
            surfaces.append({key: value for key, value in wall.items() if key != "tree" and key != "polygons"} | {"polygons": polygons})
    statics = []
    for old in room["static"]:
        obj = bpy.context.scene.objects.get(old["name"])
        entry = {"name": old["name"], "kind": old["kind"], "present": obj is not None}
        if obj is not None:
            entry.update({"eligibleInActiveViewLayer": obj.name in eligible, "worldBounds": bbox([list(obj.matrix_world @ Vector(v)) for v in obj.bound_box]),
                          "materials": [slot.material.name if slot.material else None for slot in obj.material_slots]})
        statics.append(entry)
    room_records.append({"id": room["id"], "name": room["name"], "planningBounds": room["bounds"],
                         "searchEnvelopeMetres": box, "searchMarginMetres": .15,
                         "surfaces": surfaces, "freshNamedStaticObjects": statics,
                         "qualification": "Candidate source faces in a planning search envelope, not an accepted finish boundary. Full original polygons and search-clipped vertices are distinct."})

camera_manifest = read(ROOT / "evidence/r01/camera-parity-manifest.json")
sightlines = []
for view in camera_manifest["views"]:
    if view["unit"] != unit or "Primary" in view["label"] or "Correction" in view["label"] or "detail" in view["label"]:
        continue
    camera = view["camera"]
    settings = camera["settings"]
    matrix = Matrix(camera["matrixWorld"])
    rotation = matrix.to_3x3()
    camera_location = matrix.translation
    aspect = 800/600
    if settings["type"] == "PERSP":
        if settings["sensor_fit"] == "VERTICAL":
            half_y = settings["sensor_height"]/(2*settings["lens"])
            half_x = half_y*aspect
            shift_scale = 2*half_y
        else:
            half_x = settings["sensor_width"]/(2*settings["lens"])
            half_y = half_x/aspect
            shift_scale = 2*half_x
    elif settings["type"] == "ORTHO":
        half_x = settings["ortho_scale"]/2
        half_y = half_x/aspect
        shift_scale = 2*half_x
    else:
        sightlines.append({"view": view["label"], "status": "UNSUPPORTED_CAMERA_TYPE", "type": settings["type"]})
        continue
    samples = []
    for sy in (-.8, -.4, 0.0, .4, .8):
        for sx in (-.8, -.4, 0.0, .4, .8):
            x = sx*half_x + settings["shift_x"]*shift_scale
            y = sy*half_y + settings["shift_y"]*shift_scale
            if settings["type"] == "PERSP":
                origin = camera_location
                direction = (rotation @ Vector((x, y, -1))).normalized()
            else:
                origin = camera_location + rotation @ Vector((x, y, 0))
                direction = (rotation @ Vector((0, 0, -1))).normalized()
            nearest = None
            for wall in wall_cache:
                location, normal, polygon_index, distance = wall["tree"].ray_cast(origin, direction, 12.0)
                if location is not None and (nearest is None or distance < nearest["distanceMetres"]):
                    polygon = wall["polygons"][polygon_index]
                    nearest = {"object": wall["object"], "polygonIndex": polygon_index,
                               "materialSlot": polygon["materialSlot"], "material": polygon["material"],
                               "point": list(location), "worldNormal": list(normal), "distanceMetres": distance,
                               "modifiers": wall["modifiers"]}
            samples.append({"normalizedFrameSample": [sx, sy], "hit": nearest})
    sightlines.append({"view": view["label"], "cameraManifestSha256": view["cameraAndFillSha256"],
                       "projection": settings["type"], "aspect": aspect, "samples": samples,
                       "qualification": "Wall/shower host meshes only. Separate fixture, mirror, glass and other object meshes are omitted, but integrated glazing or non-wall polygons inside a selected shower host remain in the ray results and must be excluded by their actual slots before finish assignment. Rays can pass through omitted occluders or openings. Original mesh polygons before modifiers; not an image visibility proof."})

assert reference["object_states"]() == native["objectStates"]
assert reference["geometry_digest"]() == native["summary"]["geometryUvCurveFingerprint"]
assert reference["material_digest"]() == native["summary"]["materialGraphFingerprint"]
assert file_digest(path) == source["sha256"] and file_digest(Path(source["path"])) == source["sha256"]
result = {"dateUtc": datetime.now(timezone.utc).isoformat(), "unit": unit,
          "status": "READ_ONLY_ROOM_FACE_PROBE_PASS", "sourceSha256": source["sha256"],
          "scriptSha256": file_digest(Path(__file__)), "rooms": room_records, "wallSightlines": sightlines,
          "wallObjectsExamined": len(wall_cache), "activeViewLayer": bpy.context.view_layer.name,
          "sceneSaved": False, "rendered": False, "sourceAndStagedBytesUnchanged": True,
          "geometryAndMaterialFingerprintsUnchanged": True}
output = (ROOT / "evidence/r01" / f"{unit}-room-face-probe.json").resolve()
assert ROOT in output.parents and not output.exists()
output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
summary = {"unit": unit, "wallObjectsExamined": len(wall_cache),
           "rooms": [{"name": row["name"], "candidateWallObjects": len(row["surfaces"]),
                      "polygons": sum(len(wall["polygons"]) for wall in row["surfaces"])} for row in room_records],
           "viewWallHits": [{"view": row["view"], "objects": dict(Counter(sample["hit"]["object"] for sample in row.get("samples", []) if sample["hit"]))} for row in sightlines],
           "unchanged": True, "saved": False, "rendered": False}
print("ROOM_FACE_PROBE_PASS " + json.dumps(summary, ensure_ascii=False), flush=True)
