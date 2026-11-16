"""Inspect existing R04 GLB and R12 receipts without importing or changing Unreal.

Writes only R16_GLTF_GEOMETRY_AND_RECEIPT_AUDIT.json beside this script.
"""
import hashlib
import json
import math
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
NORTH = HERE.parent
R04 = NORTH / "lighting_r04" / "Trimless_4in_101p6mm_Aperture_R04.glb"
R12 = NORTH / "lighting_r12_fourth_floor"
READBACK = R12 / "fourth_floor_native_applied_readback_R12_R02.json"
SCHEDULE = R12 / "fourth_floor_source_aperture_schedule_R12.json"
OUT = HERE / "R16_GLTF_GEOMETRY_AND_RECEIPT_AUDIT.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_glb(path):
    contents = path.read_bytes()
    assert contents[:4] == b"glTF" and struct.unpack_from("<I", contents, 4)[0] == 2
    assert struct.unpack_from("<I", contents, 8)[0] == len(contents)
    start = 12
    parts = {}
    while start < len(contents):
        size, kind = struct.unpack_from("<II", contents, start)
        start += 8
        parts[kind] = contents[start : start + size]
        start += size
    return json.loads(parts[0x4E4F534A].decode("utf-8")), parts[0x004E4942]


def bounds(gltf, binary, accessor_index):
    a = gltf["accessors"][accessor_index]
    if a.get("min") is not None and a.get("max") is not None:
        return [[float(v) for v in a["min"]], [float(v) for v in a["max"]]]
    view = gltf["bufferViews"][a["bufferView"]]
    if a["type"] != "VEC3" or a["componentType"] != 5126:
        raise ValueError("Unsupported position encoding")
    stride = view.get("byteStride", 12)
    offset = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    coords = [struct.unpack_from("<3f", binary, offset + k * stride) for k in range(a["count"])]
    return [list(map(min, zip(*coords))), list(map(max, zip(*coords)))]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def node_matrix(node):
    if "matrix" in node:
        m = node["matrix"]
        return [[float(m[r + 4 * c]) for c in range(4)] for r in range(4)]
    x, y, z, w = [float(v) for v in node.get("rotation", [0, 0, 0, 1])]
    sx, sy, sz = [float(v) for v in node.get("scale", [1, 1, 1])]
    tx, ty, tz = [float(v) for v in node.get("translation", [0, 0, 0])]
    return [
        [(1-2*(y*y+z*z))*sx, 2*(x*y-z*w)*sy, 2*(x*z+y*w)*sz, tx],
        [2*(x*y+z*w)*sx, (1-2*(x*x+z*z))*sy, 2*(y*z-x*w)*sz, ty],
        [2*(x*z-y*w)*sx, 2*(y*z+x*w)*sy, (1-2*(x*x+y*y))*sz, tz],
        [0,0,0,1],
    ]


IDENTITY = [[1.0,0.0,0.0,0.0],[0.0,1.0,0.0,0.0],[0.0,0.0,1.0,0.0],[0.0,0.0,0.0,1.0]]


def corners(b):
    lo, hi = b
    return [(x, y, z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]


def transform(m, p):
    return [sum(m[i][j]*p[j] for j in range(3))+m[i][3] for i in range(3)]


def enclose(points):
    return [list(map(min,zip(*points))),list(map(max,zip(*points)))]


def main():
    gltf, binary = load_glb(R04)
    materials = gltf.get("materials", [])
    scene_id = gltf.get("scene", 0)
    roots = gltf["scenes"][scene_id].get("nodes", [])
    entries = []

    def walk(nid, parent, ancestors):
        node = gltf["nodes"][nid]
        world = mul(parent,node_matrix(node))
        if "mesh" in node:
            m = gltf["meshes"][node["mesh"]]
            for j, prim in enumerate(m["primitives"]):
                loc = bounds(gltf,binary,prim["attributes"]["POSITION"])
                wloc = enclose([transform(world,corner) for corner in corners(loc)])
                mid = prim.get("material")
                mat = materials[mid] if mid is not None else {}
                entries.append({
                    "node": node.get("name",str(nid)),"node_index":nid,"ancestors":ancestors,
                    "mesh_name":m.get("name"),"primitive_index":j,
                    "position_local_m_bounds":loc,
                    "node_transformed_m_bounds":wloc,
                    "node_matrix":world,
                    "material_name":mat.get("name"),
                    "baseColorFactor":mat.get("pbrMetallicRoughness",{}).get("baseColorFactor"),
                })
        for child in node.get("children",[]):
            walk(child,world,ancestors+[node.get("name",str(nid))])

    for root in roots:
        walk(root,IDENTITY,[])
    all_points = [pt for entry in entries for pt in corners(entry["node_transformed_m_bounds"])]
    source_bounds = enclose(all_points)
    source = json.loads(SCHEDULE.read_text(encoding="utf-8"))
    receipt = json.loads(READBACK.read_text(encoding="utf-8"))
    statuses = {}
    for row in receipt.get("results",[]):
        statuses[row.get("status","UNKNOWN")] = statuses.get(row.get("status","UNKNOWN"),0)+1
    report = {
        "schema":"w1529.r16.offline_glb_4f_geometry.v1",
        "r04_original_glb":str(R04),"r04_glb_sha256":sha(R04),
        "gltf_generator":gltf.get("asset",{}).get("generator"),
        "gltf_declared_up_axis":"Y per glTF convention; scene node transforms must be inspected before UE import",
        "glb_scene_nodes":len(gltf.get("nodes",[])),"components":entries,
        "glb_scene_m_bounds":source_bounds,
        "source_authoring_intent":"R04 builder: opening at local Z=0, 50.8mm radius, +Z recessed into roof; ring +0..0.65mm; baffle +0.55..30mm; diffuser +31mm",
        "r12_placement":"3 imported static mesh parts all at ceiling underside minus 0.8cm; no rotation; scale 1",
        "unreal_import_transforms_are_not_in_offline_glb":"Need runtime GetBounds, per-actor world transforms, normals and material slots",
        "r12_source_schedule_sha256":sha(SCHEDULE),"r12_schedule_count":len(source["placements"]),
        "r12_readback_r02_sha256":sha(READBACK),"r12_readback_status":receipt.get("status"),
        "r12_readback_statuses":statuses,
        "r12_verified_installed":receipt.get("verified_installed"),
        "r12_verified_original_holds":receipt.get("verified_original_holds"),
    }
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "glb_sha256":report["r04_glb_sha256"],
        "source_schedule_sha256":report["r12_source_schedule_sha256"],
        "r12_readback_r02_sha256":report["r12_readback_r02_sha256"],
        "gltf_components":[{k:v for k,v in item.items() if k in ("node","mesh_name","position_local_m_bounds","node_transformed_m_bounds","material_name","baseColorFactor") } for item in entries],
        "scene_bounds_m":source_bounds,
        "readback_status":receipt.get("status"),"statuses":statuses,
        "receipt_installed":report["r12_verified_installed"],"holds":report["r12_verified_original_holds"],
    },indent=2))


if __name__=="__main__":
    main()
