"""One serial read-only Blender 5.3 source probe for R06 North Bath2 and South Bath2.

Reads two immutable r01 sources in one background process. Writes JSON only;
does not render, assign materials, save either scene, or use the live Blender UI.
"""
import bpy
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from mathutils import Vector

SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parents[4]
OUTPUT = SCRIPT.parent / "R06_N2_S2_NATIVE_BOUNDARY_PROBE.json"

N = {
    "source": REPO / "output/wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-North-Bathrooms-r01.blend",
    "main": "IFC | IfcWallStandardCase | 12459687",
    "hosts": {
        "shared_controls_vanity": ("IFC | IfcWallStandardCase | 12459687", [0, 1]),
        "back_and_niche": ("IFC | IfcWall | 12459747", [0, 1, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43]),
        "low_return_and_cap": ("IFC | IfcWallStandardCase | 15501471", [4, 5, 10, 11]),
    },
    "nominal_room": {"x": [-13.862155, -12.293705], "y": [20.188000, 22.42165947], "z": [5.283199787, 8.103000]},
    "rays": {
        "controls_toward_pos_x": {
            "origin_x": -12.960, "y": [19.95, 20.055, 20.095, 20.155, 20.194, 20.30, 20.48, 20.65, 20.82, 21.00, 21.30, 21.62, 21.95, 22.18, 22.39, 22.431, 22.52],
            "z": [5.36, 5.70, 6.04, 6.38, 6.68, 7.05, 7.40, 7.78, 8.07, 8.14, 8.35],
            "direction": [1, 0, 0], "distance": 1.60,
        },
        "back_toward_pos_y": {
            "origin_y": 21.50, "x": [-13.82, -13.69, -13.50, -13.31, -13.10, -12.90, -12.60, -12.35],
            "z": [5.35, 5.95, 6.25, 6.55, 6.86, 7.12, 7.70, 8.07, 8.31],
            "direction": [0, 1, 0], "distance": 1.40,
        },
        "low_return_toward_neg_x": {
            "origin_x": -13.15, "y": [21.54, 21.62, 21.85, 22.0, 22.25, 22.39, 22.44],
            "z": [5.40, 5.95, 6.30, 6.47, 6.50, 6.55, 6.72],
            "direction": [-1, 0, 0], "distance": 1.20,
        },
        "low_cap_toward_neg_z": {
            "origin_z": 6.80, "x": [-13.85, -13.77, -13.716, -13.66, -13.58],
            "y": [21.54, 21.65, 21.85, 22.08, 22.31, 22.44],
            "direction": [0, 0, -1], "distance": 1.10,
        },
    },
}
S = {
    "source": REPO / "output/wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-South-Bathrooms-r01.blend",
    "main": "IFC | IfcWallStandardCase | 12590818",
    "hosts": {"wet_and_dry_sand_wall": ("IFC | IfcWallStandardCase | 12590818", [4, 5])},
    "nominal_room": {"x": [-7.442305, -5.9290], "y": [12.299758911, 14.46193409], "z": [8.534399986, 11.325224]},
    "rays": {
        "sand_vanity_wet_end_toward_neg_x": {
            "origin_x": -6.75, "y": [12.09, 12.27, 12.302, 12.42, 12.65, 12.92, 13.15, 13.45, 13.74, 13.98, 14.20, 14.39, 14.45, 14.485, 14.65],
            "z": [8.56, 8.87, 9.15, 9.40, 9.75, 10.14, 10.52, 10.91, 11.20, 11.33, 11.37, 11.47],
            "direction": [-1, 0, 0], "distance": 1.30,
        },
        "dust_blue_long_wall_toward_neg_y": {
            "origin_y": 12.82, "x": [-7.47, -7.37, -7.13, -6.91, -6.73, -6.50, -6.20, -6.03, -5.90],
            "z": [8.80, 9.03, 9.18, 9.70, 10.25, 10.85, 11.24, 11.37],
            "direction": [0, -1, 0], "distance": 1.20,
        },
        "opposite_sand_end_toward_pos_x": {
            "origin_x": -6.60, "y": [12.27, 12.31, 12.55, 12.90, 13.25, 13.75, 14.18, 14.47],
            "z": [8.56, 9.15, 9.42, 9.88, 10.33, 11.24, 11.37],
            "direction": [1, 0, 0], "distance": 1.40,
        },
    },
}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for piece in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(piece)
    return h.hexdigest()


def bounds(coords):
    return [[float(min(v[i] for v in coords)), float(max(v[i] for v in coords))] for i in range(3)]


def envelope_status(bb, room):
    answer = {}
    for i, k in enumerate("xyz"):
        a, b = bb[i]
        lo, hi = room[k]
        answer[k] = "OUTSIDE" if b < lo - 1e-6 or a > hi + 1e-6 else "WITHIN" if a >= lo - 1e-6 and b <= hi + 1e-6 else "CROSSES"
    return answer


def box(ob):
    return bounds([ob.matrix_world @ Vector(v) for v in ob.bound_box])


def polygon(ob, index, room):
    mesh = ob.data
    p = mesh.polygons[index]
    coords = [ob.matrix_world @ mesh.vertices[k].co for k in p.vertices]
    normal = (ob.matrix_world.to_3x3() @ p.normal).normalized()
    m = ob.material_slots[p.material_index].material if p.material_index < len(ob.material_slots) else None
    uv = {}
    for layer in mesh.uv_layers:
        uv[layer.name] = [[float(u) for u in layer.data[k].uv] for k in p.loop_indices]
    return {
        "id": int(index), "original_vertex_indices": list(p.vertices),
        "world_vertices": [[float(x) for x in v] for v in coords],
        "world_bounds": bounds(coords), "normal": list(normal),
        "original_material_slot": int(p.material_index), "original_material": m.name if m else None,
        "source_polygon_area_model_m2": float(p.area), "source_uv_loops": uv,
        "room_envelope_test": envelope_status(bounds(coords), room),
    }


def ray_grid(name, grid, room, scene, depsgraph):
    direction = Vector(grid["direction"])
    if "origin_x" in grid:
        origins = [(grid["origin_x"], y, z) for y in grid["y"] for z in grid["z"]]
    elif "origin_y" in grid:
        origins = [(x, grid["origin_y"], z) for x in grid["x"] for z in grid["z"]]
    else:
        origins = [(x, y, grid["origin_z"]) for x in grid["x"] for y in grid["y"]]
    rows = []
    for origin in origins:
        okay, loc, normal, idx, ob, matrix = scene.ray_cast(depsgraph, Vector(origin), direction, distance=grid["distance"])
        rows.append({
            "origin": list(origin), "inside_nominal_room": all(room[k][0]-1e-6 <= origin[i] <= room[k][1]+1e-6 for i, k in enumerate("xyz")),
            "first_hit": bool(okay), "first_hit_object": ob.name if ob else None,
            "first_hit_evaluated_face_id": int(idx) if okay else None,
            "first_hit_point": list(loc) if okay else None,
            "first_hit_normal": list(normal) if okay else None,
            "first_hit_original_polygon_mapping": "UNVERIFIED_IF_MODIFIED",
        })
    return rows


def relevant_objects(scene, room):
    keys = ("mirror", "door", "window", "countertop", "vanity", "toilet", "tub", "ceiling", "baseboard", "trim", "sconce", "shelf", "shower", "casework")
    out = []
    for ob in scene.objects:
        if ob.type not in ("MESH", "CURVE", "EMPTY") or not any(k in ob.name.lower() for k in keys):
            continue
        try:
            bb = box(ob)
        except Exception:
            continue
        if any(bb[i][1] < room[k][0] - .42 or bb[i][0] > room[k][1] + .42 for i,k in enumerate("xyz")):
            continue
        out.append({"object": ob.name, "bounds": bb, "type": ob.type})
    return out


def inspect(unit, spec):
    src = spec["source"]
    before = digest(src)
    print(f"R06_OPEN {unit} {src} {before}", flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False)
    scene = bpy.context.scene
    room = spec["nominal_room"]
    result = {
        "source_path": str(src), "source_sha256_before": before,
        "scene_file_path": bpy.data.filepath, "blender_version": bpy.app.version_string,
        "scene_object_count": len(scene.objects), "room_planning_envelope_m_not_finish_survey": room,
        "sources": {}, "first_hit_rays": {}, "first_hit_statistics": {},
        "original_ifc_ray_hit_faces": {}, "nearby_objects_by_aabb": [],
        "source_scene_saved": False, "materials_assigned": False, "render_called": False,
    }
    for key, (name, wanted) in spec["hosts"].items():
        ob = scene.objects.get(name)
        if ob is None or ob.type != "MESH":
            result["sources"][key] = {"error": "SOURCE_OBJECT_MISSING_OR_NOT_MESH", "name": name}
            continue
        result["sources"][key] = {
            "object": name, "mesh": ob.data.name, "polygon_count": len(ob.data.polygons),
            "mesh_data_users": ob.data.users, "modifiers": [m.name for m in ob.modifiers],
            "object_bounds": box(ob), "source_polygons": [polygon(ob, i, room) for i in wanted],
            "material_slot_names": [s.material.name if s.material else None for s in ob.material_slots],
        }
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for name, grid in spec["rays"].items():
        rows = ray_grid(name, grid, room, scene, depsgraph)
        result["first_hit_rays"][name] = rows
        stats = Counter((row["first_hit_object"] or "MISS") for row in rows)
        result["first_hit_statistics"][name] = {"count": len(rows), "first_hit_by_object": dict(stats),
            "target_main_hits": sum(row["first_hit_object"] == spec["main"] for row in rows),
            "main_hits_outside_nominal_room_origin": sum(row["first_hit_object"] == spec["main"] and not row["inside_nominal_room"] for row in rows)}
    ids = {}
    for key, rows in result["first_hit_rays"].items():
        for row in rows:
            name, face = row["first_hit_object"], row["first_hit_evaluated_face_id"]
            ob = scene.objects.get(name) if name else None
            if ob is None or ob.type != "MESH" or not name.startswith("IFC |") or face is None or face < 0 or face >= len(ob.data.polygons):
                continue
            k = name + " #" + str(face)
            if k not in ids:
                ids[k] = {"seen_on_ray_grids": [], "candidate_original_polygon": polygon(ob, face, room),
                          "host_polygon_count": len(ob.data.polygons), "host_modifiers": [m.name for m in ob.modifiers],
                          "host_mesh_data_users": ob.data.users}
            if key not in ids[k]["seen_on_ray_grids"]:
                ids[k]["seen_on_ray_grids"].append(key)
    result["original_ifc_ray_hit_faces"] = ids
    result["nearby_objects_by_aabb"] = relevant_objects(scene, room)
    result["source_sha256_after"] = digest(src)
    result["source_hash_equal"] = result["source_sha256_before"] == result["source_sha256_after"]
    print(f"R06_COMPLETE {unit} " + json.dumps({
        "sha_equal": result["source_hash_equal"], "scene_objects": result["scene_object_count"],
        "hits": {k: v["target_main_hits"] for k, v in result["first_hit_statistics"].items()},
        "nearby_objects": len(result["nearby_objects_by_aabb"])}), flush=True)
    return result


def main():
    if "--background" not in sys.argv or "--factory-startup" not in sys.argv or "--disable-autoexec" not in sys.argv:
        raise RuntimeError("Expected one background, factory-startup, autoexec-disabled source probe")
    result = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "ONE_SERIAL_BACKGROUND_PROCESS_TWO_R01_READ_ONLY_SOURCE_LOADS",
              "topology_changed": False, "source_scene_saved": False, "shader_edited": False,
              "rendered": False, "native_r01": {}}
    for unit, spec in (("North_Bath2", N), ("South_Bath2", S)):
        result["native_r01"][unit] = inspect(unit, spec)
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True), encoding="utf-8")
    print(f"R06_RECEIPT {OUTPUT}", flush=True)


if __name__ == "__main__":
    main()
