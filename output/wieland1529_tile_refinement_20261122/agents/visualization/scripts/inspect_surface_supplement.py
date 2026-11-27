"""Read-only supplemental normals, surface polygons, map bytes and factory camera defaults."""
from pathlib import Path
from array import array
from datetime import datetime, timezone
import hashlib
import json
import re
import runpy
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
PRIOR = PROJECT / "output/wieland_bathroom_continuation_20261122/native"
unit = sys.argv[sys.argv.index("--")+1]
assert unit in ("North", "South") and "--disable-autoexec" in sys.argv
source = next(row for row in json.loads((ROOT / "evidence/r01/baseline-sources.json").read_text(encoding="utf-8")) if row["unit"] == unit)
path = Path(bpy.data.filepath).resolve()
assert path == (ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend").resolve()
ref = runpy.run_path(str(PRIOR / "native_signatures.py"))
file_digest, scalar = ref["file_digest"], ref["scalar"]
assert file_digest(path) == source["sha256"]
report = json.loads((ROOT / "evidence/r01" / f"{unit}-native-baseline.json").read_text(encoding="utf-8"))
assert ref["object_states"]() == report["objectStates"]

def out_path(relative):
    result = (ROOT / relative).resolve()
    assert ROOT in result.parents
    result.parent.mkdir(parents=True, exist_ok=True)
    return result

attributes = []
for mesh in sorted({o.data for o in bpy.context.scene.objects if o.type == "MESH"}, key=lambda m: m.name):
    for attr in mesh.attributes:
        if attr.data_type not in ("INT16_2D", "INT32_2D"):
            continue
        row = {"mesh": mesh.name, "name": attr.name, "type": attr.data_type, "domain": attr.domain, "count": len(attr.data)}
        if attr.data:
            candidates = [p for p in attr.data[0].bl_rna.properties if p.type == "INT" and p.is_array and p.array_length == 2]
            assert len(candidates) == 1, (row, [(p.identifier,p.type,getattr(p,"array_length",None)) for p in attr.data[0].bl_rna.properties])
            field = candidates[0].identifier
            values = array("i", [0]) * (len(attr.data)*2)
            attr.data.foreach_get(field, values)
            row.update({"rnaField": field, "encoding": "int32 little-endian pairs", "sha256": hashlib.sha256(values.tobytes()).hexdigest()})
        else:
            row.update({"rnaField": None, "encoding": "empty", "sha256": hashlib.sha256(b"").hexdigest()})
        attributes.append(row)

eligible = set()
def collect(layer, allowed=True):
    allowed = allowed and not layer.exclude and not layer.collection.hide_render
    if allowed:
        eligible.update(o.name for o in layer.collection.objects if not o.hide_render)
    for child in layer.children:
        collect(child, allowed)
collect(bpy.context.view_layer.layer_collection)

surfaces = []
for material in report["tileMaterials"]:
    mat = bpy.data.materials[material["name"]]
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        slots = [index for index, slot in enumerate(obj.material_slots) if slot.material == mat]
        if not slots:
            continue
        polygons = []
        normal_matrix = obj.matrix_world.to_3x3().inverted().transposed()
        for poly in obj.data.polygons:
            if poly.material_index not in slots:
                continue
            polygons.append({"index": poly.index, "materialSlot": poly.material_index,
                             "smooth": poly.use_smooth,
                             "worldNormal": list((normal_matrix @ poly.normal).normalized()),
                             "worldVertices": [list(obj.matrix_world @ obj.data.vertices[index].co) for index in poly.vertices]})
        surfaces.append({"material": mat.name, "object": obj.name, "data": obj.data.name,
                         "eligibleInActiveViewLayer": obj.name in eligible, "hideRender": obj.hide_render,
                         "slots": slots, "polygons": polygons})

image_names = sorted({node["image"] for material in report["tileMaterials"] for node in material["graph"]["nodes"] if node["image"]})
image_exports = []
for name in image_names:
    im = bpy.data.images[name]
    packs = [item.packed_file for item in im.packed_files]
    if not packs and im.packed_file:
        packs = [im.packed_file]
    assert packs, (name, "No packed source")
    for index, packed in enumerate(packs):
        value = packed.data
        checksum = hashlib.sha256(value).hexdigest()
        filename = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
        output = out_path(f"evidence/r01/packed-tile-sources/{checksum[:12]}_{index}_{filename}")
        if output.exists():
            assert file_digest(output) == checksum
        else:
            output.write_bytes(value)
        image_exports.append({"name": name, "sourcePackedIndex": index, "path": str(output),
                              "sha256": checksum, "bytes": len(value), "sizePixels": list(im.size),
                              "depth": im.depth, "colorSpace": im.colorspace_settings.name,
                              "usageNote": "Exact packed source bytes, not a verified number of distinct manufacturer tile faces"})

camera_defaults = {}
for name in ("type", "lens", "lens_unit", "sensor_fit", "sensor_width", "sensor_height", "shift_x", "shift_y", "clip_start", "clip_end", "ortho_scale"):
    prop = bpy.types.Camera.bl_rna.properties[name]
    camera_defaults[name] = scalar(prop.default_array if getattr(prop, "is_array", False) else prop.default)
assert ref["object_states"]() == report["objectStates"]
assert file_digest(path) == source["sha256"] and file_digest(Path(source["path"])) == source["sha256"]
result = {"dateUtc": datetime.now(timezone.utc).isoformat(), "unit": unit, "sourceSha256": source["sha256"],
          "probeScriptSha256": file_digest(Path(__file__)),
          "status": "READ_ONLY_SUPPLEMENT_PASS", "attributes": attributes, "surfaces": surfaces,
          "imageExports": image_exports, "newCameraRnaDefaults": camera_defaults,
          "activeViewLayer": bpy.context.view_layer.name, "sceneSaved": False, "rendered": False,
          "originalAndStagedBytesUnchanged": True,
          "scope": "Closes extra integer-pair/custom-normal hash coverage; records actual face positions and exact packed image bytes. No shader or scene edits."}
destination = out_path(f"evidence/r01/{unit}-surface-supplement.json")
assert not destination.exists(), "Preserve prior supplement"
destination.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print("SURFACE_SUPPLEMENT_PASS " + json.dumps({"unit": unit, "attributesHashed": len(attributes),
      "customNormalMeshes": sum(row["name"] == "custom_normal" for row in attributes),
      "surfaceBindings": len(surfaces), "eligibleBindings": sum(row["eligibleInActiveViewLayer"] for row in surfaces),
      "packedImageExports": len(image_exports), "cameraDefaults": camera_defaults,
      "sourceUnchanged": True, "sceneSaved": False}), flush=True)
