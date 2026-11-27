"""Read evaluated r01 architecture and current contacts; no save, render or scene mutation."""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
import json
import math
import runpy
import sys
import time
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
PRIOR = ROOT.parents[3] / "output/wieland_bathroom_continuation_20261122/native"
EVIDENCE = ROOT / "evidence/r01"
OUTPUT = ROOT / "evidence/interfaces_r01"
unit = sys.argv[sys.argv.index("--")+1]
assert unit in ("North", "South")
assert "--disable-autoexec" in sys.argv and "--factory-startup" in sys.argv
assert bpy.app.version[:2] == (5, 3)
path = Path(bpy.data.filepath).resolve()
assert path == (ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend").resolve()
destination = OUTPUT / f"{unit}-interface-probe.json"
assert not destination.exists()
started = time.time()

def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

reference = runpy.run_path(str(PRIOR / "native_signatures.py"))
sha = reference["file_digest"]
digest = reference["digest"]
source = next(row for row in read(EVIDENCE / "baseline-sources.json") if row["unit"] == unit)
native = read(EVIDENCE / f"{unit}-native-baseline.json")
locks = read(EVIDENCE / "fixture-locks.json")[unit]
old_probe = read(EVIDENCE / f"{unit}-room-face-probe.json")
assert sha(path) == source["sha256"]
assert reference["object_states"]() == native["objectStates"]
rooms = [row for row in old_probe["rooms"]]
room_names = {room["name"] for room in rooms}
room_by_name = {room["name"]: room for room in rooms}
search_boxes = {room["name"]: [[room["planningBounds"][0]-.3, room["planningBounds"][1]+.3],
                                  [room["planningBounds"][2]-.3, room["planningBounds"][3]+.3],
                                  [room["planningBounds"][4]-.4, room["planningBounds"][5]+1.2]] for room in rooms}

def bounds(points):
    return [[min(p[k] for p in points), max(p[k] for p in points)] for k in range(3)]

def overlaps(a, b):
    return all(a[k][1] >= b[k][0] and a[k][0] <= b[k][1] for k in range(3))

def arch_kind(name):
    lower = name.lower()
    if lower.startswith("ceilings_") or "ceiling infill" in lower:
        return "ceiling"
    if lower.startswith("floors_"):
        return "floor"
    if lower.startswith("roofs_"):
        return "roof"
    if lower.startswith("ifc | ifcwall") or lower.startswith("walls_"):
        return "wall"
    if lower.startswith("generic_models_shower_"):
        return "shower_host"
    if lower.startswith("doors_"):
        return "door"
    if lower.startswith("windows_"):
        return "window"
    if "baseboard" in lower:
        return "baseboard"
    return None

eligible = set()
def collect(layer, allowed=True):
    allowed = allowed and not layer.exclude and not layer.collection.hide_render
    if allowed:
        eligible.update(obj.name for obj in layer.collection.objects if not obj.hide_render)
    for child in layer.children:
        collect(child, allowed)
collect(bpy.context.view_layer.layer_collection)
depsgraph = bpy.context.evaluated_depsgraph_get()
cache = {}

def geometry(obj):
    if obj.name in cache:
        return cache[obj.name]
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    if mesh is None or not len(mesh.vertices):
        if mesh is not None:
            evaluated.to_mesh_clear()
        return None
    matrix = evaluated.matrix_world
    normal_matrix = matrix.to_3x3().inverted().transposed()
    vertices = [list(matrix @ vertex.co) for vertex in mesh.vertices]
    faces = [list(polygon.vertices) for polygon in mesh.polygons]
    polygons = []
    for polygon in mesh.polygons:
        points = [vertices[i] for i in polygon.vertices]
        polygons.append({"evaluatedPolygonIndex": polygon.index, "materialSlot": polygon.material_index,
                         "material": obj.material_slots[polygon.material_index].material.name if polygon.material_index < len(obj.material_slots) and obj.material_slots[polygon.material_index].material else None,
                         "worldNormal": list((normal_matrix @ polygon.normal).normalized()),
                         "worldVertices": points, "worldBounds": bounds(points)})
    row = {"object": obj.name, "type": obj.type, "data": getattr(obj.data, "name", None),
           "matrixWorld": [list(line) for line in matrix], "worldBounds": bounds(vertices),
           "vertices": vertices, "faces": faces, "polygons": polygons,
           "modifiers": [modifier.name for modifier in obj.modifiers],
           "eligibleInActiveViewLayer": obj.name in eligible,
           "originalPolygonIndicesCorrespond": obj.type == "MESH" and not obj.modifiers and len(obj.data.polygons) == len(polygons),
           "tree": BVHTree.FromPolygons(vertices, faces, all_triangles=False) if faces else None}
    evaluated.to_mesh_clear()
    cache[obj.name] = row
    return row

architecture = []
for obj in bpy.context.scene.objects:
    if obj.type != "MESH" or obj.name not in eligible or arch_kind(obj.name) is None:
        continue
    box = bounds([list(obj.matrix_world @ Vector(vertex)) for vertex in obj.bound_box])
    if any(overlaps(box, search_box) for search_box in search_boxes.values()):
        row = geometry(obj)
        if row is not None:
            row["kind"] = arch_kind(obj.name)
            architecture.append(row)
print("INTERFACE_ARCHITECTURE_LOADED " + json.dumps({"unit": unit, "objects": len(architecture)}), flush=True)

def ray_hit(origin, direction, candidates, maximum):
    nearest = None
    for row in candidates:
        if row["tree"] is None:
            continue
        point, normal, index, distance = row["tree"].ray_cast(Vector(origin), Vector(direction), maximum)
        if point is not None and (nearest is None or distance < nearest["distanceMetres"]):
            polygon = row["polygons"][index]
            nearest = {"object": row["object"], "kind": row["kind"], "evaluatedPolygonIndex": index,
                       "materialSlot": polygon["materialSlot"], "material": polygon["material"],
                       "point": list(point), "worldNormal": list(normal), "distanceMetres": distance}
    return nearest

# Reuse existing exact planes; add source tile-bearing planes without accepting their extents.
targets = []
for target in read(EVIDENCE / "finish-scope-targets.json")["targets"]:
    if target["unit"] == unit and target["axis"] in ("X", "Y"):
        targets.append({key: target[key] for key in ("id", "room", "object", "axis", "planeCoordinateMetres", "normalSign", "originalPolygonBoundsMetres")})
seen = {(row["room"], row["object"], row["axis"], round(row["planeCoordinateMetres"], 5), row["normalSign"]) for row in targets}
for room in rooms:
    center = [(room["planningBounds"][2*k]+room["planningBounds"][2*k+1])/2 for k in range(3)]
    groups = {}
    for wall in room["surfaces"]:
        for polygon in wall["polygons"]:
            material = (polygon["material"] or "").lower()
            if not any(token in material for token in ("tones", "cortar", "camel and wheat", "indigo edge", "earth lines")):
                continue
            normal = polygon["worldNormal"]
            axis = max(range(3), key=lambda k: abs(normal[k]))
            if axis == 2 or abs(normal[axis]) < .99999:
                continue
            points = polygon["worldVertices"]
            coordinate = sum(point[axis] for point in points)/len(points)
            sign = 1 if normal[axis] > 0 else -1
            if sign*(center[axis]-coordinate) < -.02:
                continue
            key = (room["name"], wall["object"], "XYZ"[axis], round(coordinate, 5), sign)
            groups.setdefault(key, []).extend(points)
    for key, points in groups.items():
        if key not in seen:
            targets.append({"id": "source_tile_plane_"+str(len(targets)+1), "room": key[0], "object": key[1], "axis": key[2],
                            "planeCoordinateMetres": sum(point["XYZ".index(key[2])] for point in points)/len(points),
                            "normalSign": key[4], "originalPolygonBoundsMetres": bounds(points)})
            seen.add(key)

def plane_intersection(points, axis, coordinate):
    found = []
    previous = points[-1]
    before = previous[axis]-coordinate
    for point in points:
        after = point[axis]-coordinate
        if abs(after) < 0.000002:
            found.append(point)
        if before*after < 0:
            t = before/(before-after)
            found.append([previous[k]+t*(point[k]-previous[k]) for k in range(3)])
        previous, before = point, after
    unique = []
    for point in found:
        if not any(sum((point[k]-old[k])**2 for k in range(3)) < 1e-14 for old in unique):
            unique.append(point)
    return unique

target_records = []
for target in targets:
    axis = "XYZ".index(target["axis"])
    plane = target["planeCoordinateMetres"]
    sample_plane = plane+target["normalSign"]*0.0001
    box = [list(interval) for interval in target["originalPolygonBoundsMetres"]]
    room_box = search_boxes[target["room"]]
    for k in range(3):
        if k != axis:
            box[k] = [max(box[k][0]-.02, room_box[k][0]), min(box[k][1]+.02, room_box[k][1])]
    box[axis] = [sample_plane-.000005, sample_plane+.000005]
    sections = []
    for row in architecture:
        if row["object"] == target["object"] or not overlaps(row["worldBounds"], box):
            continue
        for polygon in row["polygons"]:
            if not overlaps(polygon["worldBounds"], box):
                continue
            points = plane_intersection(polygon["worldVertices"], axis, sample_plane)
            if len(points) >= 2:
                sections.append({"object": row["object"], "kind": row["kind"], "evaluatedPolygonIndex": polygon["evaluatedPolygonIndex"],
                                 "worldNormal": polygon["worldNormal"], "intersectionWorldPoints": points,
                                 "material": polygon["material"]})
    target_records.append({**target, "sectionPlaneOffsetIntoRoomMetres": .0001,
                           "sectionSearchBoundsMetres": box, "architecturalSections": sections,
                           "qualification": "Exact polygon/plane intersections at 0.1 mm into the room side, within a planning search envelope. These identify candidate occlusion/corner/floor/ceiling boundaries; they do not alone certify visible finish extents or assembly depth."})

room_records = []
for room in rooms:
    name = room["name"]
    local = [row for row in architecture if overlaps(row["worldBounds"], search_boxes[name])]
    p = room["planningBounds"]
    samples = []
    for iy in range(5):
        for ix in range(5):
            origin = [p[0]+.04+(p[1]-p[0]-.08)*ix/4, p[2]+.04+(p[3]-p[2]-.04*2)*iy/4, p[4]+1.4]
            up = ray_hit(origin, [0, 0, 1], [row for row in local if row["kind"] in ("ceiling", "floor", "roof")], 4.0)
            down = ray_hit(origin, [0, 0, -1], [row for row in local if row["kind"] in ("floor", "shower_host")], 2.0)
            samples.append({"origin": origin, "overheadArchitecture": up, "floorOrShowerHost": down})
    floor_faces = []
    for row in local:
        if row["kind"] not in ("floor", "shower_host"):
            continue
        for polygon in row["polygons"]:
            if polygon["worldNormal"][2] > .1 and overlaps(polygon["worldBounds"], [[p[0]-.03,p[1]+.03],[p[2]-.03,p[3]+.03],[p[4]-.15,p[4]+.35]]):
                floor_faces.append({"object": row["object"], "kind": row["kind"], **polygon})
    fixed_names = {row["name"] for row in next(row for row in locks["rooms"] if row["name"] == name)["static"]}
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and obj.name in eligible and ("mirror" in obj.name.lower()):
            box = bounds([list(obj.matrix_world @ Vector(vertex)) for vertex in obj.bound_box])
            if overlaps(box, search_boxes[name]):
                fixed_names.add(obj.name)
    statics = []
    for object_name in sorted(fixed_names):
        obj = bpy.context.scene.objects.get(object_name)
        if obj is None or obj.type not in ("MESH", "CURVE", "SURFACE", "FONT"):
            statics.append({"object": object_name, "geometryAvailable": False})
            continue
        row = geometry(obj)
        if row is None:
            continue
        selected_faces = [polygon for polygon in row["polygons"] if abs(polygon["worldNormal"][2]) > .9999 or "mirror" in object_name.lower()]
        statics.append({key: row[key] for key in ("object", "type", "data", "matrixWorld", "worldBounds", "eligibleInActiveViewLayer", "originalPolygonIndicesCorrespond")} |
                       {"horizontalOrMirrorFaces": selected_faces, "vertexCount": len(row["vertices"]), "polygonCount": len(row["faces"]),
                        "qualification": "Current evaluated geometry. Whole-object bounds and horizontal faces do not independently identify a tub rim, counter cut profile or physical mounting assembly."})
    room_records.append({"name": name, "planningBounds": p, "architectureObjects": [row["object"] for row in local],
                         "verticalClosureSamples": samples, "candidateFloorPolygons": floor_faces, "fixedObjects": statics,
                         "qualification": "Planning sample grid; architecture-only vertical rays omit furniture/fixtures and include real ceiling/floor/shower-host polygons. No quantity or visibility acceptance is implied."})

fixture_records = []
directions = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
for assembly in locks["assemblies"]:
    if assembly["room"] not in room_names:
        continue
    local = [row for row in architecture if overlaps(row["worldBounds"], search_boxes[assembly["room"]])]
    parts = []
    for name in assembly["expectedObjects"]:
        obj = bpy.context.scene.objects[name]
        if obj.type not in ("MESH", "CURVE", "SURFACE", "FONT"):
            parts.append({"object": name, "type": obj.type, "geometryAvailable": False})
            continue
        row = geometry(obj)
        if row is None:
            continue
        center = [(interval[0]+interval[1])/2 for interval in row["worldBounds"]]
        contact_candidates = []
        for target in targets:
            if target["room"] != assembly["room"]:
                continue
            axis = "XYZ".index(target["axis"])
            other_axes = [k for k in range(3) if k != axis]
            if not all(row["worldBounds"][k][1] >= target["originalPolygonBoundsMetres"][k][0]-.1 and row["worldBounds"][k][0] <= target["originalPolygonBoundsMetres"][k][1]+.1 for k in other_axes):
                continue
            distances = [target["normalSign"]*(vertex[axis]-target["planeCoordinateMetres"]) for vertex in row["vertices"]]
            near, far = min(distances), max(distances)
            if abs(near) > .04 and not (near < 0 < far):
                continue
            points = [vertex for vertex, distance in zip(row["vertices"], distances) if abs(distance-near) <= .00002]
            contact_candidates.append({"targetId": target["id"], "object": target["object"], "axis": target["axis"],
                                       "planeCoordinateMetres": target["planeCoordinateMetres"], "normalSign": target["normalSign"],
                                       "signedRangeMetres": [near, far], "nearestVertexToleranceMetres": .00002,
                                       "nearestWorldVertices": points,
                                       "qualification": "Closest mesh vertices relative to an existing infinite source plane, filtered by projected bounds. Not a guaranteed contact surface, backing support, clearance or construction detail."})
        parts.append({key: row[key] for key in ("object", "type", "data", "matrixWorld", "worldBounds", "eligibleInActiveViewLayer", "originalPolygonIndicesCorrespond")} |
                     {"vertexCount": len(row["vertices"]), "polygonCount": len(row["faces"]),
                      "evaluatedWorldGeometrySha256": digest([row["vertices"],row["faces"]]),
                      "nearestArchitectureFromBoundsCenter": [{"direction": direction, "hit": ray_hit(center, direction, local, .5)} for direction in directions],
                      "sourcePlaneContactCandidates": contact_candidates})
    metadata = assembly["reviewMetadata"]
    fixture_records.append({"room": assembly["room"], "assemblyId": metadata["id"], "name": metadata["name"],
                            "sku": metadata.get("sku"), "legacyHost": metadata.get("host"), "legacyPoint": metadata.get("xyz"),
                            "legacyMetadataQualification": "Historical labels only. Current evaluated world geometry and rays govern this receipt; old XYZ/host were not used to relocate or classify parts.",
                            "parts": parts})
print("INTERFACE_OBSERVATIONS_CAPTURED " + json.dumps({"unit": unit, "targets": len(targets), "assemblies": len(fixture_records)}), flush=True)

assert reference["object_states"]() == native["objectStates"]
assert reference["geometry_digest"]() == native["summary"]["geometryUvCurveFingerprint"]
assert reference["material_digest"]() == native["summary"]["materialGraphFingerprint"]
assert sha(path) == source["sha256"] and sha(Path(source["path"])) == source["sha256"]
result = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "READ_ONLY_INTERFACE_PROBE_PASS", "unit": unit,
          "sourceSha256": source["sha256"], "stagedPath": str(path), "scriptSha256": sha(Path(__file__)),
          "architectureObjects": [{key: row[key] for key in ("object","kind","worldBounds","modifiers","originalPolygonIndicesCorrespond")} for row in architecture],
          "targets": target_records, "rooms": room_records, "fixtureAssemblies": fixture_records,
          "sceneSaved": False, "rendered": False, "cameraCreated": False, "materialChanged": False,
          "allObjectStatesUnchanged": True, "geometryAndMaterialFingerprintsUnchanged": True, "sourceAndStagedBytesUnchanged": True,
          "qualification": "Native evaluated geometry evidence only. Plane sections and sampled rays do not certify concealed construction, site dimensions, transparency/render visibility, final finish extents or product application."}
OUTPUT.mkdir(exist_ok=True)
destination.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print("INTERFACE_PROBE_PASS " + json.dumps({"unit":unit,"rooms":len(rooms),"targets":len(targets),"assemblies":len(fixture_records),
                                          "architectureObjects":len(architecture),"bytes":destination.stat().st_size,
                                          "seconds":round(time.time()-started,3),"saved":False,"rendered":False,"unchanged":True}), flush=True)
