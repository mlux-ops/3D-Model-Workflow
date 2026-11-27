"""Read-only geometry, mask and first-hit audit of immutable North/South Bath4 r01.

Open both source .blend files serially in one separate background Blender process.
Original materials, transforms, mesh topology, saved files, cameras and lights
are never changed. The only output is a newly named JSON receipt.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = HERE / "R07_N4_S4_SOURCE_MASK_AND_RAY_PROBE.json"
MODEL_DIR = REPO / "output/wieland_bathroom_continuation_20261122/native/delivery/models"
RENDER_DIR = REPO / "output/wieland_bathroom_continuation_20261122/native/delivery/review/renders"


def spec(ob, name, normal, plane, axis, uv_axes, mask, ray):
    return dict(
        object=ob, key=name, normal=normal, plane=plane, plane_axis=axis,
        uv_axes=uv_axes, mask=mask, ray=ray,
    )


NORTH = [
    spec("IFC | IfcWall | 16275500", "A_service_Clay", [0, 1, 0],
         23.415433884, 1, [0, 2],
         {"x": [-13.8992004, -12.9027996], "y": [23.4034004, 23.4274006],
          "z": [-1.5242, 0.9452]},
         {"fixed": (1, 23.93), "vary": (0, [-13.98, -13.88, -13.68, -13.41, -13.1, -12.92, -12.85, -12.55]),
          "z": [-1.45, -0.90, -0.25, 0.05, 0.48, 0.93, 1.15, 1.55],
          "direction": [0, -1, 0]}),
    spec("IFC | IfcWallStandardCase | 16072876", "B_lower_Bone", [1, 0, 0],
         -13.887555122, 0, [1, 2],
         {"x": [-13.8999996, -13.8760004], "y": [23.4088001, 24.5282001],
          "z": [-1.5242, 0.1042]},
         {"fixed": (0, -13.35), "vary": (1, [23.34, 23.42, 23.78, 24.1, 24.49, 24.52, 24.57, 24.83]),
          "z": [-1.45, -0.9, -0.25, 0.03, 0.12],
          "direction": [-1, 0, 0]}),
    spec("IFC | IfcWall | 10534415", "B_upper_Bone", [1, 0, 0],
         -13.862154961, 0, [1, 2],
         {"x": [-13.8739996, -13.8500004], "y": [23.4088001, 24.5282001],
          "z": [0.0988, 0.9452]},
         {"fixed": (0, -13.35), "vary": (1, [23.34, 23.42, 23.78, 24.1, 24.49, 24.52, 24.57, 24.83]),
          "z": [0.12, 0.40, 0.90, 1.10, 1.55],
          "direction": [-1, 0, 0]}),
    spec("IFC | IfcWallStandardCase | 18131310", "C_opposite_Bone", [0, -1, 0],
         24.513984680, 1, [0, 2],
         {"x": [-13.8992004, -12.9027996], "y": [24.5020008, 24.5259991],
          "z": [-1.5242, 0.9452]},
         {"fixed": (1, 23.95), "vary": (0, [-13.90, -13.82, -13.57, -13.32, -13.05, -12.92, -12.83]),
          "z": [-1.45, -0.9, -0.25, 0.05, 0.48, 0.93, 1.15, 1.55],
          "direction": [0, 1, 0]}),
]

SOUTH = [
    spec("IFC | IfcWallStandardCase | 16428805", "F_front_Marseille", [0, 1, 0],
         22.656608582, 1, [0, 2],
         {"x": [-2.8452001, -1.3207999], "y": [22.6445999, 22.6686001],
          "z": [8.5338001, 10.9652004]},
         {"fixed": (1, 23.15), "vary": (0, [-2.93, -2.83, -2.66, -2.35, -2.08, -1.78, -1.42, -1.32, -1.28, -1.18]),
          "z": [8.58, 9.2, 9.75, 10.30, 10.91, 11.05, 11.33, 11.50],
          "direction": [0, -1, 0]}),
    spec("IFC | IfcWallStandardCase | 16428619", "W_valve_Bone", [1, 0, 0],
         -2.844904661, 0, [1, 2],
         {"x": [-2.8569, -2.8329], "y": [22.6564007, 23.6102009],
          "z": [8.5338001, 10.9652004]},
         {"fixed": (0, -2.22), "vary": (1, [22.54, 22.67, 22.84, 23.02, 23.36, 23.59, 23.62, 23.9, 24.18, 24.46, 24.75]),
          "z": [8.56, 9.20, 9.77, 10.30, 10.92, 11.08, 11.33, 11.49],
          "direction": [-1, 0, 0]}),
    spec("IFC | IfcWallStandardCase | 16428814", "E_rail_Bone", [-1, 0, 0],
         -1.320904613, 0, [1, 2],
         {"x": [-1.3329, -1.3089], "y": [22.6564007, 23.6102009],
          "z": [8.5338001, 10.9652004]},
         {"fixed": (0, -1.92), "vary": (1, [22.54, 22.67, 22.84, 23.02, 23.36, 23.59, 23.62, 23.9, 24.18, 24.46, 24.75]),
          "z": [8.56, 9.20, 9.77, 10.30, 10.92, 11.08, 11.33, 11.49],
          "direction": [1, 0, 0]}),
]


def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def polygon_area2(coords):
    return abs(sum(coords[i][0] * coords[(i + 1) % len(coords)][1] -
                   coords[(i + 1) % len(coords)][0] * coords[i][1]
                   for i in range(len(coords))) / 2) if len(coords) > 2 else 0


def clip_halfplane(poly, axis, limit, less):
    def yes(v):
        return v[axis] <= limit if less else v[axis] >= limit

    res = []
    if not poly:
        return res
    prev = poly[-1]
    prev_inside = yes(prev)
    for cur in poly:
        cur_inside = yes(cur)
        if prev_inside != cur_inside:
            d = cur[axis] - prev[axis]
            t = (limit - prev[axis]) / d if abs(d) > 1e-14 else 0
            res.append([prev[0] + t * (cur[0] - prev[0]),
                        prev[1] + t * (cur[1] - prev[1])])
        if cur_inside:
            res.append(list(cur))
        prev, prev_inside = cur, cur_inside
    return res


def clipped_area(poly, bounds):
    v = poly
    for axis in (0, 1):
        v = clip_halfplane(v, axis, bounds[axis][0], less=False)
        v = clip_halfplane(v, axis, bounds[axis][1], less=True)
    return polygon_area2(v)


def static_mask(s, point):
    return all(s["mask"][ax][0] <= point[i] <= s["mask"][ax][1]
               for i, ax in enumerate("xyz"))


def inspect_host(s, scene, depsgraph):
    ob = scene.objects[s["object"]]
    assert ob.type == "MESH", ob.name
    assert len(ob.modifiers) == 0, f"Modified target host: {ob.name}"
    uv_axes = s["uv_axes"]
    mask_bounds = [s["mask"]["xyz"[i]] for i in uv_axes]
    polys = []
    for polygon in ob.data.polygons:
        normal = (ob.matrix_world.to_3x3() @ polygon.normal).normalized()
        if normal.dot(Vector(s["normal"])) < 0.99:
            continue
        vertices = [ob.matrix_world @ ob.data.vertices[idx].co for idx in polygon.vertices]
        if abs(sum(v[s["plane_axis"]] for v in vertices) / len(vertices) - s["plane"]) > 0.0001:
            continue
        uv = [[float(v[i]) for i in uv_axes] for v in vertices]
        area = polygon_area2(uv)
        intersection = clipped_area(uv, mask_bounds)
        if intersection < 1e-10:
            continue
        mat = ob.material_slots[polygon.material_index].material
        polys.append({
            "face": polygon.index,
            "original_slot": polygon.material_index,
            "material": mat.name if mat else None,
            "world_vertices": [[float(x) for x in v] for v in vertices],
            "face_area_m2": area,
            "within_mask_m2": intersection,
            "outside_mask_m2": max(0, area - intersection),
            "whole_face_in_mask": intersection >= area - 1e-8,
        })

    ray = s["ray"]
    rays = []
    counter = Counter()
    for value in ray["vary"][1]:
        for z in ray["z"]:
            origin = [0.0, 0.0, z]
            origin[ray["fixed"][0]] = ray["fixed"][1]
            origin[ray["vary"][0]] = value
            ok, point, normal, face, hit, _ = scene.ray_cast(
                depsgraph, Vector(origin), Vector(ray["direction"]), distance=2.0
            )
            target_hit = bool(ok and hit and hit.name == ob.name)
            mask_at_hit = bool(target_hit and static_mask(s, point))
            if not ok:
                category = "MISS"
            elif target_hit and mask_at_hit:
                category = "TARGET_INSIDE_OLD_MASK"
            elif target_hit:
                category = "TARGET_OUTSIDE_OLD_MASK"
            else:
                category = "BLOCKED_BY_OTHER_SOURCE_OBJECT"
            counter[category] += 1
            rays.append({
                "origin": origin, "direction": ray["direction"],
                "first_hit_object": hit.name if ok and hit else None,
                "first_hit_face": face if ok else None,
                "point": [float(v) for v in point] if ok else None,
                "target_original_face": int(face) if target_hit else None,
                "in_original_shader_position_mask": mask_at_hit,
                "classification": category,
            })
    material_names = sorted({f["material"] for f in polys if f["material"]})
    materials = []
    for name in material_names:
        mat = bpy.data.materials.get(name)
        users = sorted(
            x.name for x in scene.objects if x.type == "MESH"
            and any(slot.material == mat for slot in x.material_slots)
        )
        materials.append({
            "name": name, "datablock_users": int(mat.users),
            "source_object_owners": users,
            "uses_nodes": bool(mat.use_nodes),
            "principled_branch_present": bool(mat.use_nodes and mat.node_tree.nodes.get("Principled BSDF.001")),
            "mix_shader_present": bool(mat.use_nodes and mat.node_tree.nodes.get("Mix Shader")),
        })
    return {
        "key": s["key"], "object": ob.name, "source_mesh": ob.data.name,
        "original_mesh_polygons": len(ob.data.polygons),
        "mesh_datablock_users": ob.data.users,
        "modifier_count": len(ob.modifiers), "target_plane_axis": s["plane_axis"],
        "target_plane_metres": s["plane"], "target_normal": s["normal"],
        "original_shader_position_mask_from_integrator_receipt": s["mask"],
        "original_source_faces_with_positive_mask_overlap": polys,
        "whole_original_source_face_allowlist": [p["face"] for p in polys if p["whole_face_in_mask"]],
        "mask_area_m2_sum": sum(p["within_mask_m2"] for p in polys),
        "total_intersecting_source_face_area_m2": sum(p["face_area_m2"] for p in polys),
        "material_owner_readback": materials,
        "first_hit_ray_counts": dict(counter), "first_hit_rays": rays,
    }


def inspect_unit(unit, specs, name, photos):
    path = MODEL_DIR / name
    original_sha = digest(path)
    photo_paths = [RENDER_DIR / unit / p for p in photos]
    photo_before = {str(p): digest(p) for p in photo_paths}
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False)
    scene = bpy.context.scene
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hosts = [inspect_host(s, scene, depsgraph) for s in specs]
    photo_after = {str(p): digest(p) for p in photo_paths}
    saved_sha = digest(path)
    if original_sha != saved_sha or photo_before != photo_after:
        raise AssertionError(f"Source changed while probing {unit}")
    return {
        "unit": unit, "source": str(path), "sha256_before": original_sha,
        "sha256_after": saved_sha, "photos_sha256_before": photo_before,
        "photos_sha256_after": photo_after,
        "scene_object_count": len(scene.objects), "rendered": False,
        "saved": False, "material_changes": False,
        "hosts": hosts,
    }


def main():
    if "--factory-startup" not in sys.argv or "--disable-autoexec" not in sys.argv or not bpy.app.background:
        raise RuntimeError("Require independent Blender --background --factory-startup --disable-autoexec.")
    if OUT.exists():
        raise RuntimeError("Refuse to overwrite existing read-only probe receipt.")
    results = {
        "status": "READ_ONLY_ORIGINAL_SOURCE_MASK_FACE_RAY_RECONCILIATION",
        "utc": datetime.now(timezone.utc).isoformat(),
        "blender": bpy.app.version_string,
        "method": ("All source candidates retained. Original vertex/face and normal readback, 2D "
                   "area clipping against existing integrator-recorded world-position shader "
                   "windows, with full original scene first-hit rays. Original shader windows "
                   "are independently applied arithmetically, not simulated as actual shader "
                   "factor/AOV. No derivative or construction finish is authorized."),
        "units": [],
    }
    for unit, specs, source, photos in [
        ("North", NORTH, "Wieland-North-Bathrooms-r01.blend", ["North-Bath-4-shower.jpg", "North-Bath-4-overview.jpg"]),
        ("South", SOUTH, "Wieland-South-Bathrooms-r01.blend", ["South-Bath-4-shower.jpg", "South-Bath-4-vanity.jpg"]),
    ]:
        unit_result = inspect_unit(unit, specs, source, photos)
        results["units"].append(unit_result)
        for h in unit_result["hosts"]:
            print("READ_ONLY_HOST " + json.dumps({
                "unit": unit, "host": h["key"], "faces": [p["face"] for p in h["original_source_faces_with_positive_mask_overlap"]],
                "whole_faces": h["whole_original_source_face_allowlist"],
                "rays": h["first_hit_ray_counts"],
            }), flush=True)
    OUT.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("READ_ONLY_RECEIPT " + str(OUT), flush=True)


if __name__ == "__main__":
    main()
