"""Read-only r01 Blender audit. No save, render, material, object or scene writes."""
from pathlib import Path
from array import array
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import runpy
import sys
import time
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
PRIOR = PROJECT / "output/wieland_bathroom_continuation_20261122/native"
unit = sys.argv[sys.argv.index("--") + 1]
assert unit in ("North", "South")
assert bpy.app.version[:2] == (5, 3)
assert "--disable-autoexec" in sys.argv
assert "--factory-startup" in sys.argv
path = Path(bpy.data.filepath).resolve()
expected_path = ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend"
assert path == expected_path.resolve(), (path, expected_path)
reference = runpy.run_path(str(PRIOR / "native_signatures.py"))
scalar = reference["scalar"]
digest = reference["digest"]
file_digest = reference["file_digest"]
graph = reference["graph"]
scene = bpy.context.scene
started = time.time()

def read_json(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

def out_path(name):
    result = (ROOT / "evidence/r01" / name).resolve()
    assert ROOT in result.parents
    assert not result.exists(), "Preserve prior receipt: " + str(result)
    result.parent.mkdir(parents=True, exist_ok=True)
    return result

def array_digest(collection, field, dtype, width):
    values = array(dtype, [0]) * (len(collection) * width)
    collection.foreach_get(field, values)
    return hashlib.sha256(values.tobytes()).hexdigest()

def rna_settings(item):
    if item is None:
        return None
    result = {}
    for prop in item.bl_rna.properties:
        name = prop.identifier
        if name == "rna_type" or prop.is_readonly or prop.type == "COLLECTION":
            continue
        value = getattr(item, name)
        if prop.type == "POINTER":
            result[name] = {"name": getattr(value, "name", None), "type": type(value).__name__} if value else None
        else:
            result[name] = scalar(value)
    return result

def geometry_records():
    rows = {}
    meshes = sorted({obj.data for obj in scene.objects if obj.type == "MESH"}, key=lambda m: m.name)
    for mesh in meshes:
        uv = [{"name": layer.name, "activeRender": layer.active_render,
               "sha256": array_digest(layer.data, "uv", "f", 2)} for layer in mesh.uv_layers]
        attributes = []
        formats = {"FLOAT": ("value", "f", 1), "INT": ("value", "i", 1),
                   "FLOAT_VECTOR": ("vector", "f", 3), "FLOAT_COLOR": ("color", "f", 4),
                   "BYTE_COLOR": ("color", "f", 4), "FLOAT2": ("vector", "f", 2),
                   "INT8": ("value", "i", 1)}
        for attr in mesh.attributes:
            row = {"name": attr.name, "type": attr.data_type, "domain": attr.domain, "count": len(attr.data)}
            if attr.data_type in formats:
                field, dtype, width = formats[attr.data_type]
                row["sha256"] = array_digest(attr.data, field, dtype, width)
            elif attr.data_type == "BOOLEAN":
                row["sha256"] = digest([bool(v.value) for v in attr.data])
            else:
                row["unhashedType"] = True
            attributes.append(row)
        shapes = []
        if mesh.shape_keys:
            for block in mesh.shape_keys.key_blocks:
                shapes.append({"name": block.name, "value": block.value,
                               "sha256": array_digest(block.data, "co", "f", 3)})
        rows[mesh.name] = {"users": mesh.users,
                          "counts": [len(mesh.vertices), len(mesh.edges), len(mesh.polygons), len(mesh.loops)],
                          "verticesSha256": array_digest(mesh.vertices, "co", "f", 3),
                          "edgesSha256": array_digest(mesh.edges, "vertices", "i", 2),
                          "loopsSha256": array_digest(mesh.loops, "vertex_index", "i", 1),
                          "polygonStartsSha256": array_digest(mesh.polygons, "loop_start", "i", 1),
                          "polygonLengthsSha256": array_digest(mesh.polygons, "loop_total", "i", 1),
                          "polygonMaterialsSha256": array_digest(mesh.polygons, "material_index", "i", 1),
                          "materials": [m.name if m else None for m in mesh.materials],
                          "uvLayers": uv, "attributes": attributes, "shapeKeys": shapes}
    return rows

def image_records():
    records = []
    for im in sorted(bpy.data.images, key=lambda im: im.name):
        packs = [entry.packed_file for entry in im.packed_files] if hasattr(im, "packed_files") else []
        if not packs and im.packed_file:
            packs = [im.packed_file]
        packed = [{"bytes": p.size, "sha256": hashlib.sha256(p.data).hexdigest()} for p in packs]
        records.append({"name": im.name, "source": im.source, "filepath": im.filepath,
                        "sizePixels": list(im.size), "depth": im.depth, "channels": im.channels,
                        "colorSpace": im.colorspace_settings.name, "alphaMode": im.alpha_mode,
                        "users": im.users, "packed": packed, "hasData": im.has_data,
                        "usedFileMustBePacked": im.users > 0 and im.source in ("FILE", "TILED", "SEQUENCE", "MOVIE")})
    assert all(r["packed"] for r in records if r["usedFileMustBePacked"]), "Used external image is unpacked"
    return records

def bounds(points):
    if not points:
        return None
    return [[min(p[k] for p in points), max(p[k] for p in points)] for k in range(3)]

def tile_records(names):
    result = []
    for name in names:
        mat = bpy.data.materials[name]
        users = []
        for obj in scene.objects:
            slots = [index for index, slot in enumerate(obj.material_slots) if slot.material == mat]
            if not slots:
                continue
            row = {"object": obj.name, "data": obj.data.name if obj.data else None,
                   "type": obj.type, "hiddenRender": obj.hide_render, "hiddenViewport": obj.hide_viewport,
                   "slots": [{"index": index, "link": obj.material_slots[index].link} for index in slots]}
            if obj.type == "MESH":
                counts = Counter(poly.material_index for poly in obj.data.polygons)
                for slot in row["slots"]:
                    indices = {index for poly in obj.data.polygons if poly.material_index == slot["index"] for index in poly.vertices}
                    points = [obj.matrix_world @ obj.data.vertices[index].co for index in indices]
                    slot.update({"polygons": counts[slot["index"]], "vertices": len(indices), "worldBounds": bounds(points)})
                row["meshUsers"] = obj.data.users
                row["uvLayers"] = [layer.name for layer in obj.data.uv_layers]
            users.append(row)
        extended = []
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                extended.append({"name": node.name, "settings": rna_settings(node),
                                 "outputs": [[sock.identifier, scalar(sock.default_value)] for sock in node.outputs if hasattr(sock, "default_value")]})
        result.append({"name": name, "properties": {key: scalar(mat[key]) for key in mat.keys()},
                       "settings": rna_settings(mat), "graph": graph(mat.node_tree),
                       "extendedNodeSettings": extended, "objectUsers": users})
    return result

baseline = read_json(ROOT / "evidence/r01/baseline-sources.json")
source = next(row for row in baseline if row["unit"] == unit)
before = file_digest(path)
assert before == source["sha256"]
implementation = read_json(PRIOR / "delivery/verification" / f"{unit}-implementation-r01.json")
verified = read_json(PRIOR / "delivery/verification" / f"{unit}-final-verification-r01.json")
states = reference["object_states"]()
expected = implementation["expectedObjectStates"]
assert set(states) == set(expected), "Object name set changed"
max_matrix_residual = 0.0
for name, state in states.items():
    assert set(state) == set(expected[name]), (name, "State keys differ")
    for key, value in state.items():
        if key == "matrix":
            gap = max(abs(value[i][j] - expected[name][key][i][j]) for i in range(4) for j in range(4))
            max_matrix_residual = max(max_matrix_residual, gap)
            assert gap <= 0.000001, (name, "Matrix drift", gap)
        else:
            assert value == expected[name][key], (name, key, "State drift")
geometry = reference["geometry_digest"]()
shaders = reference["material_digest"]()
assert geometry == verified["geometryUvCurveFingerprint"], "Geometry/UV/curve fingerprint mismatch"
assert shaders == verified["materialGraphFingerprint"], "Shader graph fingerprint mismatch"
fixture_locks = read_json(ROOT / "evidence/r01/fixture-locks.json")[unit]
for assembly in fixture_locks["assemblies"]:
    for name, state in assembly["expectedObjects"].items():
        assert states[name] == state, (name, "Fixture drift")
print("BASELINE_LOCKS_PASS " + json.dumps({"unit": unit, "objects": len(states), "assemblies": fixture_locks["assemblyCount"], "matrixResidual": max_matrix_residual}), flush=True)

geometries = geometry_records()
images = image_records()
tiles = tile_records([row["name"] for row in verified["tileChecks"]])
objects_extended = {obj.name: {"matrixBasis": [list(row) for row in obj.matrix_basis],
                             "matrixParentInverse": [list(row) for row in obj.matrix_parent_inverse],
                             "modifiers": [rna_settings(modifier) for modifier in obj.modifiers],
                             "constraints": [rna_settings(constraint) for constraint in obj.constraints],
                             "collections": sorted(collection.name for collection in obj.users_collection)} for obj in scene.objects}
cameras = {obj.name: {"matrix": [list(row) for row in obj.matrix_world], "settings": rna_settings(obj.data),
                     "dof": rna_settings(obj.data.dof)} for obj in scene.objects if obj.type == "CAMERA"}
lights = {obj.name: {"matrix": [list(row) for row in obj.matrix_world], "settings": rna_settings(obj.data),
                    "graph": graph(getattr(obj.data, "node_tree", None))} for obj in scene.objects if obj.type == "LIGHT"}
materials = {mat.name: {"graphSha256": digest(graph(mat.node_tree)), "settings": rna_settings(mat),
                       "properties": {key: scalar(mat[key]) for key in mat.keys()}} for mat in bpy.data.materials}
groups = {group.name: {"graphSha256": digest(graph(group)), "users": group.users} for group in bpy.data.node_groups}
collections = {collection.name: {"hideRender": collection.hide_render, "hideViewport": collection.hide_viewport,
                                "objects": sorted(obj.name for obj in collection.objects),
                                "children": sorted(child.name for child in collection.children)} for collection in bpy.data.collections}
scene_info = {"name": scene.name, "frame": scene.frame_current, "camera": scene.camera.name if scene.camera else None,
              "units": rna_settings(scene.unit_settings), "render": rna_settings(scene.render),
              "cycles": rna_settings(scene.cycles), "view": rna_settings(scene.view_settings),
              "display": rna_settings(scene.display_settings), "imageSettings": rna_settings(scene.render.image_settings),
              "world": {"name": scene.world.name, "settings": rna_settings(scene.world), "graph": graph(scene.world.node_tree)} if scene.world else None,
              "libraries": [{"name": lib.name, "filepath": lib.filepath, "packed": bool(lib.packed_file)} for lib in bpy.data.libraries],
              "scenes": {item.name: sorted(obj.name for obj in item.objects) for item in bpy.data.scenes}}
all_material_users = {mat.name: [obj.name for obj in scene.objects if any(slot.material == mat for slot in obj.material_slots)] for mat in bpy.data.materials if mat.users}
assert file_digest(path) == before
assert file_digest(Path(source["path"])) == before
summary = {"unit": unit, "status": "READ_ONLY_NATIVE_BASELINE_PASS", "runtime": bpy.app.version_string,
           "build": bpy.app.build_hash.decode(), "objects": len(states), "assemblies": fixture_locks["assemblyCount"],
           "fixtureObjects": len({name for a in fixture_locks["assemblies"] for name in a["expectedObjects"]}),
           "tileMaterials": len(tiles), "packedImages": sum(bool(row["packed"]) for row in images),
           "images": len(images), "cameras": len(cameras), "lights": len(lights), "meshDatablocks": len(geometries),
           "maximumMatrixResidual": max_matrix_residual, "sourceSha256": before,
           "geometryUvCurveFingerprint": geometry, "materialGraphFingerprint": shaders,
           "originalAndStagedBytesUnchanged": True, "sceneSaved": False, "rendered": False,
           "seconds": round(time.time() - started, 3),
           "unhashedMeshAttributeTypes": sorted({a["type"] for m in geometries.values() for a in m["attributes"] if a.get("unhashedType")}),
           "slotOnlyTileUsers": [{"material": mat["name"], "object": user["object"]} for mat in tiles for user in mat["objectUsers"] if user["type"] == "MESH" and not any(slot["polygons"] for slot in user["slots"])]}
report = {"dateUtc": datetime.now(timezone.utc).isoformat(), "summary": summary, "file": str(path),
          "objectStates": states, "extendedObjects": objects_extended, "geometry": geometries,
          "materials": materials, "nodeGroups": groups, "images": images, "tileMaterials": tiles,
          "materialUsers": all_material_users, "cameras": cameras, "lights": lights, "scene": scene_info, "collections": collections}
out_path(f"{unit}-native-baseline.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
out_path(f"{unit}-native-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
print("NATIVE_BASELINE_COMPLETE " + json.dumps(summary, ensure_ascii=False), flush=True)
