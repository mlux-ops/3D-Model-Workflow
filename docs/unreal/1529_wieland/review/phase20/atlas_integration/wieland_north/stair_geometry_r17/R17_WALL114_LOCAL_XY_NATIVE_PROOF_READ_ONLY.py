"""Prime-only read-only minimum XY clearance proof for North Wall__114.

The executed R17 receipt fixes five low-wall contact frames at 1075..1079.
Test only <=20 cm XY deviations around that original source station. Stage 1
checks full and riser-excluded stationary capsule contact and native support
at all five frames. Only qualifying offsets receive a locally blended moving
camera/body sweep and full per-frame+midframe support check (stage 2).

No UE actor/sequence/property/route mutation, save, or render. Output receipt
is exclusive-create. Test proposals are in memory, NOT an approved route.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import unreal

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[4]
ROOT = DOCS / "owner_review/paths"
R14 = ROOT / "North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json"
PLAN = DOCS / "tools/wieland_paths.py"
R16 = HERE.parent / "stair_geometry_r16/R16_NORTH_NATIVE_STAIR_RAY_BODY_RESULT.json"
R17 = HERE / "R17_PRIME_NATIVE_LOW_RISER_DISAMBIGUATION_RESULT.json"
OUT = HERE / "R17_WALL114_LOCAL_XY_NATIVE_PROOF_RESULT.json"
SHA = {
    R14: "8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d",
    PLAN: "2421f9e61ecc7d3c9233bec934544f4b2e19fb6bf1973b6dcad29a43d88b0877",
    R16: "a13a1b11c09c9f087a2b668d536ad0db92eb2d3f88e38f9e91cbc564ebe2dcad",
    R17: "4446cb6ac75ee99631f7139c2a058c4233376b59572656d69125b619f27e2d16",
}
WORLD = "/Game/Wieland1529/L_Site_M4"
WALL = "Walls_Basic_Wall_C1010_Interior_Partition__3-1_2__Stud_W__2_GYP__114"
IMPACT_XYZ = (-868.53, -1920.0, -65.34)
CONTACT_FRAMES = tuple(range(1075, 1080))
FRAME_IN = 1060
FRAME_HOLD_IN = 1075
FRAME_HOLD_OUT = 1079
FRAME_OUT = 1094
SCREEN_START = FRAME_IN - 1
SCREEN_END = FRAME_OUT + 1
BODY_RADIUS_CM = 19.0
BODY_HALFHEIGHT_CM = 81.0
BODY_CENTER_Z_REL_EYE_CM = -66.0
FOOT_Z_REL_EYE_CM = -160.0
TRACE = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
DEBUG = unreal.DrawDebugTrace.NONE
DX_CM = (-20.0, -15.0, -10.0, -5.0, 0.0)
DY_CM = (-20.0, -10.0, 0.0, 10.0, 20.0)
MAX_CONNECTED_ALTERNATIVES = 3


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


for path, expected in SHA.items():
    if checksum(path) != expected:
        raise RuntimeError("HOLD changed source/receipt: " + str(path))
if OUT.exists():
    raise RuntimeError("HOLD refuse overwrite of native Wall114 XY receipt")
original_receipt = json.loads(R17.read_text(encoding="utf-8"))
assert original_receipt["world"].split(".")[0] == WORLD
observed = {
    x["frame"]: x["variants"]["13"]["full_scene_first_hit"]
    for x in original_receipt["windows"]["first_wall_partition_1075"]["sweeps"]
}
if any(observed.get(f) is None or observed[f]["actor"] != WALL or
       any(abs(a-b) > 0.01 for a, b in zip(observed[f]["impact_xyz_cm"], IMPACT_XYZ))
       for f in CONTACT_FRAMES):
    raise RuntimeError("HOLD receipt lacks exact five Wall114 contact coordinates")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world is None or world.get_path_name().split(".")[0] != WORLD:
    raise RuntimeError("HOLD expected existing L_Site_M4 editor world")
spec = importlib.util.spec_from_file_location("wieland_paths_wall114_local", PLAN)
wp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wp)
frames, summary = wp.plan(wp.load(str(R14)))
if len(frames) != 6714:
    raise RuntimeError("HOLD route frame count changed")
sys.path.insert(0, str(DOCS/"tools"))
import wieland_interiors as wi

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
ignore = []
risers = []
target = []
for actor in actors:
    parts = actor.get_components_by_class(unreal.PrimitiveComponent)
    label = actor.get_actor_label()
    if label in wi.REVIT_STAND_INS or (parts and not any(p.is_visible() for p in parts)):
        ignore.append(actor)
    elif label.startswith("Runs_") and "Riser_" in label:
        risers.append(actor)
    if label == WALL:
        target.append(actor)
if len(target) != 1 or len(risers) != 41:
    raise RuntimeError("HOLD changed Wall114 identity or riser exclusion count")
masked = ignore + risers
actor_origin, actor_extent = target[0].get_actor_bounds(True)


def vec(q):
    return unreal.Vector(float(q[0]), float(q[1]), float(q[2]))


def xyz(v):
    return [round(float(v.x), 2), round(float(v.y), 2), round(float(v.z), 2)]


def decode(h):
    vals = h.to_tuple()
    a, c = vals[9], vals[10]
    if a is not None and wp._passable(a, c):
        return None
    return {
        "actor": a.get_actor_label() if a else None,
        "distance_cm": round(float(vals[3]), 3),
        "initial_overlap": bool(vals[1]),
        "impact_xyz_cm": xyz(vals[5]),
        "impact_normal": xyz(vals[7]),
    }


def first_opaque(hits):
    for h in hits or []:
        hit = decode(h)
        if hit:
            return hit
    return None


def capsule(q1, q2, ignored):
    shift_z = BODY_CENTER_Z_REL_EYE_CM
    a = (q1[0], q1[1], q1[2] + shift_z)
    b = (q2[0], q2[1], q2[2] + shift_z)
    return first_opaque(unreal.SystemLibrary.capsule_trace_multi(
        world, vec(a), vec(b), BODY_RADIUS_CM, BODY_HALFHEIGHT_CM,
        TRACE, True, ignored, DEBUG, True
    ))


def line(q1, q2):
    return first_opaque(unreal.SystemLibrary.line_trace_multi(
        world, vec(q1), vec(q2), TRACE, True, ignore, DEBUG, True
    ))


def support(q):
    foot = q[2] + FOOT_Z_REL_EYE_CM
    floor = line([q[0], q[1], foot + 75], [q[0], q[1], foot - 65])
    surface = floor["impact_xyz_cm"][2] if floor and floor["impact_xyz_cm"] else None
    normal = floor["impact_normal"] if floor else None
    delta = round(surface - foot, 3) if surface is not None else None
    ok = delta is not None and abs(delta) <= 12 and normal is not None and normal[2] >= .6
    return {
        "ok": ok,
        "foot_z_cm": round(foot, 3),
        "surface_delta_z_cm": delta,
        "first_downward_hit": floor,
    }


def smoothstep(v):
    v = max(0, min(1, v))
    return v*v*(3-2*v)


def blended_factor(frame):
    if frame <= FRAME_IN or frame >= FRAME_OUT:
        return 0.0
    if frame < FRAME_HOLD_IN:
        return smoothstep((frame-FRAME_IN)/(FRAME_HOLD_IN-FRAME_IN))
    if frame <= FRAME_HOLD_OUT:
        return 1.0
    return smoothstep((FRAME_OUT-frame)/(FRAME_OUT-FRAME_HOLD_OUT))


def shifted_eye(frame, dx, dy):
    source = frames[frame]["loc"]
    k = blended_factor(frame)
    return [round(source[0] + k*dx, 3),
            round(source[1] + k*dy, 3), source[2]]


def midpoint(a, b):
    return [(a[i]+b[i])/2 for i in range(3)]


station_tests = []
for dx in DX_CM:
    for dy in DY_CM:
        if dx == 0 and dy == 0:
            continue
        stations = []
        for f in CONTACT_FRAMES:
            p = [frames[f]["loc"][0]+dx, frames[f]["loc"][1]+dy, frames[f]["loc"][2]]
            target_point = [p[0]+.5, p[1], p[2]]
            # Stationary screen only, connected sweeps are a separate stage.
            full = capsule(p, target_point, ignore)
            mask = capsule(p, target_point, masked)
            floor = support(p)
            up = line(p, [p[0],p[1],p[2]+80])
            stations.append({
                "frame":f, "eye_xyz_cm":[round(x,3) for x in p],
                "full_scene_body_first_hit":full,
                "riser_masked_body_first_hit":mask,
                "support":floor,
                "eye_up_80cm_first_hit":up,
            })
        masked_supported = all(s["riser_masked_body_first_hit"] is None and
                               s["support"]["ok"] and
                               s["eye_up_80cm_first_hit"] is None for s in stations)
        full_supported = masked_supported and all(
            s["full_scene_body_first_hit"] is None for s in stations)
        station_tests.append({
            "dx_cm":dx,"dy_cm":dy,"xy_displacement_cm":round(math.hypot(dx,dy),3),
            "mask_excluded_static_5_of_5":masked_supported,
            "full_body_static_5_of_5":full_supported,
            "observed_station_hits":stations,
        })

qualifying = [v for v in station_tests if v["mask_excluded_static_5_of_5"]]
qualifying.sort(key=lambda v: (
    0 if v["full_body_static_5_of_5"] else 1,
    v["xy_displacement_cm"],abs(v["dy_cm"]),abs(v["dx_cm"])
))
connected = []
for v in qualifying[:MAX_CONNECTED_ALTERNATIVES]:
    dx,dy = v["dx_cm"],v["dy_cm"]
    sweeps = []
    # Includes unchanged connections before and after ramp; no source-route write.
    for f in range(SCREEN_START, SCREEN_END):
        a,b = shifted_eye(f,dx,dy),shifted_eye(f+1,dx,dy)
        mid = midpoint(a,b)
        full = capsule(a,b,ignore)
        mask = capsule(a,b,masked)
        checks = [support(a),support(mid)]
        sweeps.append({
            "from_frame":f,"to_frame":f+1,
            "camera_eye_xyz_cm":a,
            "next_camera_eye_xyz_cm":b,
            "full_body_first_hit":full,
            "riser_masked_first_hit":mask,
            "foot_support_start_and_mid":checks,
        })
    end_support = support(shifted_eye(SCREEN_END,dx,dy))
    full_hits = sum(x["full_body_first_hit"] is not None for x in sweeps)
    masked_hits = sum(x["riser_masked_first_hit"] is not None for x in sweeps)
    support_fail = sum(not s["ok"] for x in sweeps for s in x["foot_support_start_and_mid"])
    support_fail += int(not end_support["ok"])
    max_step = max(math.dist(x["camera_eye_xyz_cm"],x["next_camera_eye_xyz_cm"]) for x in sweeps)
    connected.append({
        "dx_cm":dx,"dy_cm":dy,
        "window_frames_inclusive":[SCREEN_START,SCREEN_END],
        "full_body_hits":full_hits,
        "riser_masked_nonriser_hits":masked_hits,
        "foot_start_mid_end_support_failures":support_fail,
        "max_frame_eye_step_cm":round(max_step,3),
        "geometry_screen_pass":full_hits==0 and masked_hits==0 and support_fail==0,
        "frame_sweep_details":sweeps,
        "end_support":end_support,
        "limitation":"Local frame-only candidate: not an R14 path waypoint change or global route clearance proof",
    })

receipt = {
    "schema":"phase20.north.r17.wall114_local_xy_native_screen.v1",
    "created_utc":datetime.now(timezone.utc).isoformat(),
    "status":"READ_ONLY_DIAGNOSTIC_SOURCE_ROUTE_UNCHANGED",
    "world":world.get_path_name(),
    "read_only":True,
    "verified_source_sha256":{str(p):v for p,v in SHA.items()},
    "wall_actor":WALL,
    "wall_actor_origin_cm":xyz(actor_origin),
    "wall_actor_aabb_extent_cm":xyz(actor_extent),
    "observed_wall_impact_world_cm":IMPACT_XYZ,
    "source_contact_frames":CONTACT_FRAMES,
    "screen_station_frames":CONTACT_FRAMES,
    "screen_candidate_offsets_dx_cm":DX_CM,
    "screen_candidate_offsets_dy_cm":DY_CM,
    "riser_actors_ignored_only_in_secondary_trace":len(risers),
    "original_capsule_radius_halfheight_center_eye_z_cm":[BODY_RADIUS_CM,BODY_HALFHEIGHT_CM,BODY_CENTER_Z_REL_EYE_CM],
    "stage1_candidate_count":len(station_tests),
    "stage1_masked_supported_count":len(qualifying),
    "stage1_full_body_and_supported_count":sum(v["full_body_static_5_of_5"] for v in station_tests),
    "stage1_station_tests":station_tests,
    "stage2_connected_variants":connected,
    "source_route_candidate_written":False,
    "route_disposition":"HOLD_NO_GLOBAL_SOURCE_ROUTE_CERTIFICATION",
    "interpretation":"Riser-excluded trace isolates genuine wall clearance; full-body impacts and floor support remain mandatory. No source route editing or approval.",
}
OUT.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
print(json.dumps({
    "receipt":str(OUT),
    "stage1_tested":len(station_tests),
    "stage1_masked_clear_and_supported":len(qualifying),
    "stage1_full_body_clear_and_supported":receipt["stage1_full_body_and_supported_count"],
    "connected_variants":[
        {"dx_cm":v["dx_cm"],"dy_cm":v["dy_cm"],
         "full_body_hits":v["full_body_hits"],
         "masked_hits":v["riser_masked_nonriser_hits"],
         "support_fails":v["foot_start_mid_end_support_failures"]}
        for v in connected
    ],"disposition":receipt["route_disposition"]
},indent=2))
