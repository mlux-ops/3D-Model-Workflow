"""DIAG01 single-use, read-only native inspection. No bpy.ops.save*, render, or camera object creation."""
import bpy
import os
import sys
import json
import math
import time
import hashlib
import traceback
from mathutils import Vector

ROOT = r"E:\Claude\3D-Model-Workflow"
OWN = os.path.join(ROOT, "output", "wieland1529_tile_refinement_20261122", "agents", "xhigh_visualization", "evidence", "DIAG01")
SOURCE = os.path.join(ROOT, "output", "wieland_bathroom_continuation_20261122", "native", "delivery", "models", "Wieland-North-Bathrooms-r01.blend")
N3_OBJECT = "Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3"
N3_DATA = "SM_W1529_R_Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Pa.002"
CAMERA_MANIFEST = os.path.join(ROOT, "output", "wieland1529_tile_refinement_20261122", "agents", "visualization", "evidence", "r01", "camera-parity-manifest.json")
FIXTURE_LOCKS = os.path.join(ROOT, "output", "wieland1529_tile_refinement_20261122", "agents", "visualization", "evidence", "r01", "fixture-locks.json")
EXPECTED = {"west": {"slot": 4, "indices": (404, 405), "normal": (1, 0, 0)},
            "back": {"slot": 3, "indices": (406, 407), "normal": (0, 1, 0)},
            "east": {"slot": 5, "indices": (708, 709), "normal": (-1, 0, 0)}}

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for part in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()

def vector(v):
    return [round(float(x), 9) for x in v]

def body():
    assert os.path.samefile(bpy.data.filepath, SOURCE), "Unexpected opened Blender file"
    assert (bpy.app.version[0], bpy.app.version[1]) == (5, 3), "Wrong Blender major.minor"
    scene = bpy.context.scene
    obj = bpy.data.objects.get(N3_OBJECT)
    assert obj and obj.type == 'MESH', "Target source shower host absent"
    assert obj.data.name == N3_DATA, "Target mesh datablock changed"
    mesh = obj.data
    assert len(obj.material_slots) == 6, "Wrong number of shower slots"
    slots = [{"index": i, "material": (slot.material.name if slot.material else None),
              "users": (slot.material.users if slot.material else 0)}
             for i, slot in enumerate(obj.material_slots)]
    polys = []
    for face, rule in EXPECTED.items():
        for idx in rule["indices"]:
            p = mesh.polygons[idx]
            world_normal = (obj.matrix_world.to_3x3() @ p.normal).normalized()
            points = [obj.matrix_world @ mesh.vertices[i].co for i in p.vertices]
            dot = sum(world_normal[i] * rule["normal"][i] for i in range(3))
            assert p.material_index == rule["slot"], "Wrong polygon material slot: " + str(idx)
            assert dot > 0.9999, "Wrong face normal: " + str(idx)
            polys.append({"face": face, "polygon_index": idx, "material_slot": p.material_index,
                          "normal": vector(world_normal), "world_vertices": [vector(x) for x in points]})
    assert len(set(p["polygon_index"] for p in polys)) == 6
    three_names = [slots[i]["material"] for i in (3, 4, 5)]
    expected_names = [
        "Interior finish study | Tones Emerald on visible shower liner",
        "Interior finish study | Tones Emerald on visible shower liner.001",
        "Interior finish study | Tones Emerald on visible shower liner.002"]
    assert three_names == expected_names, "Original Emerald source material names differ"
    material_users = {}
    for i in (3, 4, 5):
        mat = obj.material_slots[i].material
        users = []
        for user in bpy.data.objects:
            if user.type == 'MESH' and any(s.material == mat for s in user.material_slots):
                users.append(user.name)
        material_users[mat.name] = users
        assert users == [N3_OBJECT], "Material shares external mesh user " + mat.name
    mesh_slot_counts = {str(i): sum(p.material_index == i for p in mesh.polygons) for i in range(len(slots))}
    for i in (3, 4, 5):
        assert mesh_slot_counts[str(i)] == 2, "Additional polygons unexpectedly use wet slot"
    with open(os.path.join(ROOT, "output", "wieland1529_tile_refinement_20261122", "agents", "visualization", "evidence", "r01", "North-native-baseline.json"), "r", encoding="utf-8") as basefile:
        frozen = json.load(basefile)
    frozen_scene_names = set(frozen["objectStates"].keys())
    active_scene_names = set(o.name for o in scene.objects)
    data_object_names = set(o.name for o in bpy.data.objects)
    assert len(frozen_scene_names) == 5059, "Independent frozen name inventory mismatch"
    assert len(active_scene_names) == 5059, "Active scene count differs from frozen 5059"
    assert active_scene_names == frozen_scene_names, "Active scene name inventory differs from frozen baseline"
    assert active_scene_names.issubset(data_object_names), "Original scene object missing from data object registry"
    data_only_names = sorted(data_object_names - active_scene_names)
    other_scene_names = set(o.name for s in bpy.data.scenes if s != scene for o in s.objects)
    data_only_in_other_scenes = sorted(set(data_only_names) & other_scene_names)
    data_only_orphans = sorted(set(data_only_names) - other_scene_names)
    assert len(data_object_names) == len(active_scene_names) + len(data_only_names), "Data-object count has unexplained set partition"
    count_partition = {"independent_frozen_scene_object_count": 5059, "active_scene_object_count": len(active_scene_names), "all_data_object_count": len(data_object_names), "data_only_count": len(data_only_names), "data_only_names": data_only_names, "other_scene_linked_data_only_names": data_only_in_other_scenes, "orphan_data_only_names": data_only_orphans, "all_scene_counts": [{"scene": s.name, "count": len(s.objects)} for s in bpy.data.scenes], "baseline_source": "North-native-baseline.json.objectStates; original inspect_native.py enumerated scene.objects", "data_count_historical_receipt": "NOT_AVAILABLE; do not assume it equals 5059"}
    assert sum(o.type == 'CAMERA' for o in scene.objects) == 49, "North original cameras changed"
    frozen_cameras = frozen["cameras"]
    live_camera_names = {o.name for o in scene.objects if o.type == 'CAMERA'}
    assert live_camera_names == set(frozen_cameras), "Original camera names mismatch frozen source"
    max_cam_matrix_residual = 0.0
    for cname, expected_cam in frozen_cameras.items():
        camera_obj = scene.objects[cname]
        for r in range(4):
            for c in range(4):
                max_cam_matrix_residual = max(max_cam_matrix_residual, abs(float(camera_obj.matrix_world[r][c]) - float(expected_cam["matrix"][r][c])))
        for prop in ("lens", "sensor_width", "sensor_height", "clip_start", "clip_end", "shift_x", "shift_y"):
            assert abs(float(getattr(camera_obj.data, prop)) - float(expected_cam["settings"][prop])) < 0.0001, (cname, prop, "camera setting mismatch")
    assert max_cam_matrix_residual < 0.000001, "Original camera matrix changed"
    assert sum(o.type == 'LIGHT' for o in scene.objects) == 141, "North original lights changed"
    assert len(scene.objects) <= len(bpy.data.objects)
    assert obj.visible_get(), "Source N3 host not visible"
    with open(CAMERA_MANIFEST, "r", encoding="utf-8") as f:
        cm = json.load(f)
    north_views = [v for v in cm["views"] if v["unit"] == "North"]
    all_override = [v for v in cm["views"] if v.get("framingOverride")]
    assert len(cm["views"]) == 28 and len(all_override) == 6, "R02 parity manifest changed"
    assert sum(v["unit"] == "North" for v in cm["views"]) == len(north_views)
    assert cm["sourceScenes"]["North"]["sourceSha256"] == "76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d"
    with open(FIXTURE_LOCKS, "r", encoding="utf-8") as f:
        lock = json.load(f)
    assert lock["North"]["assemblyCount"] == 46, "Unexpected North fixture assembly lock count"
    fixed_ref_names = set()
    for room in lock["North"]["rooms"]:
        for key in ("static", "assemblies", "fixtures", "refs"):
            for item in room.get(key, []):
                if isinstance(item, dict) and item.get("name"):
                    fixed_ref_names.add(item["name"])
    fixed_resolved = sorted(n for n in fixed_ref_names if bpy.data.objects.get(n))
    selected = []
    for v in all_override:
        selected.append({"unit": v["unit"], "label": v["label"],
                         "source_camera_and_fill_sha256": v.get("cameraAndFillSha256"),
                         "source_frame": v.get("openingFrame")})
    # Internal protected-state fingerprint, not a claim of comparison to independently recovered fixture hashes.
    h = hashlib.sha256()
    for o in sorted(bpy.data.objects, key=lambda x: x.name):
        record = [o.name, o.type, o.data.name if o.data else None, o.parent.name if o.parent else None,
                  [round(float(v), 7) for row in o.matrix_world for v in row], bool(o.hide_render), bool(o.hide_viewport)]
        h.update(json.dumps(record, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    protected_digest = h.hexdigest()
    return {"blender_version": bpy.app.version_string, "source_opened_path": bpy.data.filepath,
            "object_count": len(bpy.data.objects), "scene_objects": len(scene.objects), "exact_data_vs_scene_count_partition": count_partition, "original_camera_matrix_max_residual": max_cam_matrix_residual, "frozen_camera_name_count": len(frozen_cameras),
            "camera_count": sum(o.type == 'CAMERA' for o in scene.objects),
            "light_count": sum(o.type == 'LIGHT' for o in scene.objects),
            "fixture_assemblies_locked": lock["North"]["assemblyCount"],
            "fixture_lock_sha256": sha(FIXTURE_LOCKS),
            "fixture_reference_names_detected": len(fixed_ref_names),
            "fixture_reference_names_resolved": len(fixed_resolved),
            "scene_object_transform_protection_digest": protected_digest,
            "active_view_layer": bpy.context.view_layer.name,
            "shower_host": obj.name, "shower_mesh": obj.data.name,
            "shower_mesh_polygon_count": len(mesh.polygons),
            "shower_material_slots": slots, "wet_polygons": polys,
            "polygon_counts_by_material_slot": mesh_slot_counts, "wet_material_visible_user_names": material_users,
            "original_camera_manifest_sha256": sha(CAMERA_MANIFEST),
            "selected_gallery_views": len(cm["views"]), "r02_framing_overrides": selected}

def optics_direction(eye, target, pt, lens):
    forward = (target-eye).normalized()
    q = forward.to_track_quat('-Z', 'Y')
    local = q.inverted() @ (pt-eye)
    depth = -local.z
    hf = 2 * math.atan(36 / (2 * lens))
    vf = 2 * math.atan((36 * 600.0 / 800.0) / (2 * lens))
    if depth <= 0:
        return {"in_frustum": False, "reason": "behind_eye"}
    ax, ay = math.atan2(local.x, depth), math.atan2(local.y, depth)
    return {"in_frustum": abs(ax) <= hf/2 and abs(ay) <= vf/2,
            "horizontal_angle_deg": round(math.degrees(ax), 2),
            "vertical_angle_deg": round(math.degrees(ay), 2),
            "horizontal_half_fov_deg": round(math.degrees(hf/2), 2),
            "vertical_half_fov_deg": round(math.degrees(vf/2), 2)}

def rays():
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    # Keep original camera objects untouched; these are just vectors in memory.
    samples = {
        "wet_west_rail": [-13.754189491, 23.08, 6.60],
        "wet_back_middle": [-13.00, 22.55500412, 6.90],
        "wet_east": [-12.255589485, 23.06, 6.90],
        "vanity_faucet_wall": [-13.68, 24.508, 6.25],
        "vanity_front": [-13.30, 24.46, 5.89],
    }
    candidates = [
        {"id": "seed_original", "eye": [-12.45,24.65,6.68], "target": [-13.25,23.88,6.45], "lens": 15.0},
        {"id": "seed_east_entrance", "eye": [-12.36,24.72,6.70], "target": [-13.30,23.91,6.46], "lens": 14.0},
        {"id": "seed_central_entrance", "eye": [-12.62,24.70,6.71], "target": [-13.35,23.91,6.47], "lens": 14.0},
        {"id": "seed_southeast", "eye": [-12.38,24.50,6.73], "target": [-13.24,23.90,6.46], "lens": 14.0},
    ]
    result = []
    for cand in candidates:
        eye, target = Vector(cand["eye"]), Vector(cand["target"])
        hits = {}
        for label, xyz in samples.items():
            pt = Vector(xyz)
            optic = optics_direction(eye,target,pt,cand["lens"])
            delta = pt-eye
            direction = delta.normalized()
            reach = delta.length
            origin = eye.copy()
            ray_stack = []
            progress = 0
            for _ in range(4):
                hit, loc, norm, fi, obj, matrix = scene.ray_cast(dg, origin, direction, distance=max(reach-progress, 0.01))
                if not hit: break
                traveled = (loc-origin).length
                progress += traveled
                ray_stack.append({"name": obj.name if obj else None, "distance_from_eye_m": round(progress,4),
                                  "material_face": int(fi), "hit": vector(loc)})
                # Geometry ray hit includes glass; do not hide it, but allow independent behind-glass check.
                origin = loc + direction*0.002
                progress += 0.002
                if progress >= reach-0.004: break
            first = ray_stack[0] if ray_stack else None
            dist_to_point = abs(first["distance_from_eye_m"]-reach) if first else None
            first_is_near_target = first is not None and dist_to_point < 0.12
            hits[label] = {"target_world": xyz, "distance_m": round(reach,4), "optics": optic,
                           "first_hit_near_target": first_is_near_target,
                           "ray_hit_stack": ray_stack}
        result.append({"candidate": cand, "sampling": hits,
                       "interpretation": "Ray hits are geometric obstruction evidence only; glass transparency, physically visible vanity front and final image composition require later controlled review, not approved or simulated here."})
    return {"test_type": "read_only_ray_cast_no_camera_created_no_render",
            "candidate_count": len(result), "targets": samples, "results": result}

def main():
    os.makedirs(OWN, exist_ok=True)
    assert os.path.normcase(os.path.abspath(OWN)).startswith(os.path.normcase(os.path.abspath(os.path.join(ROOT, "output", "wieland1529_tile_refinement_20261122", "agents", "xhigh_visualization", "evidence"))))
    out = os.path.join(OWN, "DIAG01_NATIVE_PREFLIGHT_R02.json")
    if os.path.exists(out):
        raise RuntimeError("Refusing overwrite of existing receipt")
    t = time.time()
    report = {"status": "RUNNING", "operation": "READ_ONLY_NO_SAVE_NO_RENDER",
              "source_sha_expected": "76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d"}
    try:
        report["native"] = body()
        report["visibility"] = rays()
        report["status"] = "NATIVE_FACE_PREFLIGHT_PASS__CAMERA_VISIBILITY_REQUIRES_INTERPRETATION"
    except Exception as e:
        report["status"] = "NO_GO_INSPECTION_EXCEPTION"
        report["error"] = str(e)
        report["traceback"] = traceback.format_exc()
    report["duration_s"] = round(time.time() - t, 2)
    report["scene_saved"] = False
    report["new_camera_created"] = False
    report["render_invoked"] = False
    report["material_changed"] = False
    with open(out, "x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("DIAG01_STATUS=" + report["status"], flush=True)
    print("DIAG01_JSON=" + out, flush=True)
    if report["status"].startswith("NO_GO"):
        sys.exit(2)

if __name__ == "__main__":
    main()
