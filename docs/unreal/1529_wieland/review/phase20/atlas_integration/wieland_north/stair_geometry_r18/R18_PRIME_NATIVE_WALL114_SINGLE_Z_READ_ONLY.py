"""Prime-only, read-only native UE5.9 Wall114 local Z hypothesis.

This tests ONE precomputed source-XY-preserving 17-frame camera-eye Z input
against actual Unreal geometry. It does not edit Unreal or source path files.
It refuses to approve a route if a single full-body, continuous-support,
headroom or movement gate fails. The result is diagnostic evidence only.

The test must run only at prime's discretion in already open L_Site_M4.
"""
from __future__ import annotations

import datetime
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import unreal

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[4]
SOURCE = DOCS / "owner_review/paths/North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json"
PLANNER = DOCS / "tools/wieland_paths.py"
INPUT = HERE / "R18_WALL114_SINGLE_Z_PROBE_INPUT_HOLD.json"
AUDIT = HERE / "R18_R17_WALL114_NATIVE_FAILURE_AUDIT.json"
OUT = HERE / "R18_WALL114_SINGLE_Z_NATIVE_RESULT.json"
EXPECTED = {
    SOURCE: "8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d",
    PLANNER: "2421f9e61ecc7d3c9233bec934544f4b2e19fb6bf1973b6dcad29a43d88b0877",
    INPUT: "b9dcd2437baadd54de6a68f1ea5ffbf16d936e557c2540ac0de033c1969ebd27",
    AUDIT: "73cccff0363c58e2850cf1cd122eddc99aa7dd84540e3267952de75362931995",
}
WORLD = "/Game/Wieland1529/L_Site_M4"
WALL = "Walls_Basic_Wall_C1010_Interior_Partition__3-1_2__Stud_W__2_GYP__114"
FIRST_FRAME = 1067
LAST_FRAME = 1083
ACTIVE_FIRST = 1069
ACTIVE_LAST = 1081
TRACE_TYPE = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
DRAW = unreal.DrawDebugTrace.NONE
CAPSULE_RADIUS_CM = 19.0
CAPSULE_HALFHEIGHT_CM = 81.0
CAPSULE_CENTER_REL_EYE_Z_CM = -66.0
EYE_TO_MODELED_FOOT_CM = 160.0
MAX_FRAME_STEP_CM = 3.5
MAX_TREAD_GAP_CM = 12.0
MIN_TREAD_NORMAL_Z = 0.6


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


for path, expected in EXPECTED.items():
    if file_sha(path) != expected:
        raise RuntimeError("HOLD R18 source/input SHA mismatch: " + str(path))
if OUT.exists():
    raise RuntimeError("HOLD R18 native result already exists; do not overwrite")
inp = json.loads(INPUT.read_text(encoding="utf-8"))
audit = json.loads(AUDIT.read_text(encoding="utf-8"))
if inp.get("schema") != "phase20.north.r18.single_vertical_wall114_native_probe_input.v1":
    raise RuntimeError("HOLD unexpected R18 input schema")
if audit.get("R17_stage1_count") != 24:
    raise RuntimeError("HOLD missing historical R17 audit")
if inp["bounded_probe_frames_inclusive"] != [FIRST_FRAME,LAST_FRAME]:
    raise RuntimeError("HOLD probe frame bounds changed")
if inp["native_upper_tread_surface_world_z_cm"] != -81.88:
    raise RuntimeError("HOLD measured tread elevation changed")
if inp["single_target_eye_world_z_cm"] != 78.12:
    raise RuntimeError("HOLD eye target Z changed")
if inp.get("candidate_route_file_created") is not False:
    raise RuntimeError("HOLD received an unexpected route candidate")
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if world is None or world.get_path_name().split(".")[0] != WORLD:
    raise RuntimeError("HOLD expected live L_Site_M4 in UE editor")
spec = importlib.util.spec_from_file_location("wieland_paths_r18_native_wall114",PLANNER)
wp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wp)
frames, _ = wp.plan(wp.load(str(SOURCE)))
if len(frames) != 6714:
    raise RuntimeError("HOLD original R14 frame count changed")
rows = inp["frames"]
if len(rows) != LAST_FRAME-FIRST_FRAME+1:
    raise RuntimeError("HOLD unexpected R18 input frame count")
poses = {}
for row in rows:
    i = row["frame"]
    if not FIRST_FRAME <= i <= LAST_FRAME or i in poses:
        raise RuntimeError("HOLD duplicated/outside-range frame")
    if row["source_eye_xyz_cm"] != frames[i]["loc"] or row["source_segment"] != frames[i]["segment"]:
        raise RuntimeError("HOLD original camera pose/segment changed")
    if not row["no_xy_change"] or row["trial_eye_xyz_cm"][:2] != frames[i]["loc"][:2]:
        raise RuntimeError("HOLD R18 input has XY change")
    if abs(row["trial_eye_xyz_cm"][2] - frames[i]["loc"][2]) > 6.0:
        raise RuntimeError("HOLD overlarge vertical correction")
    poses[i] = row["trial_eye_xyz_cm"]

sys.path.insert(0,str(DOCS / "tools"))
import wieland_interiors as wi

actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
ignore=[]
risers=[]
found_wall=[]
for actor in actors:
    label=actor.get_actor_label()
    components=actor.get_components_by_class(unreal.PrimitiveComponent)
    if label in wi.REVIT_STAND_INS or (components and not any(c.is_visible() for c in components)):
        ignore.append(actor)
    elif label.startswith("Runs_") and "Riser_" in label:
        risers.append(actor)
    if label == WALL:
        found_wall.append(actor)
if len(found_wall)!=1 or len(risers)!=41:
    raise RuntimeError("HOLD changed wall identity or riser count")
mask_risers = ignore+risers


def vec(q):
    return unreal.Vector(float(q[0]),float(q[1]),float(q[2]))


def xyz(v):
    return [round(float(v.x),3),round(float(v.y),3),round(float(v.z),3)]


def first(hits):
    for h in hits or []:
        t=h.to_tuple()
        actor=t[9]; component=t[10]
        if actor is not None and wp._passable(actor,component):
            continue
        return {
            "actor":actor.get_actor_label() if actor else "UNKNOWN",
            "distance_cm":round(float(t[3]),3),
            "initial_overlap":bool(t[1]),
            "impact_xyz_cm":xyz(t[5]),
            "impact_normal":xyz(t[7]),
        }
    return None


def capsule(a,b,excluded):
    z=CAPSULE_CENTER_REL_EYE_Z_CM
    return first(unreal.SystemLibrary.capsule_trace_multi(
        world,vec([a[0],a[1],a[2]+z]),vec([b[0],b[1],b[2]+z]),
        CAPSULE_RADIUS_CM,CAPSULE_HALFHEIGHT_CM,TRACE_TYPE,True,
        excluded,DRAW,True))


def line(a,b):
    return first(unreal.SystemLibrary.line_trace_multi(
        world,vec(a),vec(b),TRACE_TYPE,True,ignore,DRAW,True))


def down(q):
    foot=q[2]-EYE_TO_MODELED_FOOT_CM
    h=line([q[0],q[1],foot+75],[q[0],q[1],foot-65])
    surf=h["impact_xyz_cm"][2] if h else None
    normal=h["impact_normal"] if h else None
    delta=round(surf-foot,3) if surf is not None else None
    status=(
        delta is not None and abs(delta)<=MAX_TREAD_GAP_CM and
        normal is not None and normal[2]>=MIN_TREAD_NORMAL_Z
    )
    return {
        "supported":bool(status),
        "foot_z_cm":round(foot,3),
        "hit_surface_z_cm":surf,
        "surface_minus_foot_cm":delta,
        "down_first_hit":h,
    }


def up(q):
    return line(q,[q[0],q[1],q[2]+80.0])


def interp(a,b,t):
    return [a[k]+(b[k]-a[k])*t for k in range(3)]


checks=[]
for f in range(FIRST_FRAME,LAST_FRAME):
    a,b=poses[f],poses[f+1]
    native_a,native_b=frames[f]["loc"],frames[f+1]["loc"]
    dist=math.dist(a,b)
    candidate_full=capsule(a,b,ignore)
    candidate_masked=capsule(a,b,mask_risers)
    # Stepped feet require midpoint/down traces. Triples bracket any terrain
    # transition while keeping test scope at 16 adjacent frame segments.
    support=[down(interp(a,b,t)) for t in (0.,.5,1.)]
    overhead=[up(interp(a,b,t)) for t in (0.,.5,1.)]
    original_full=capsule(native_a,native_b,ignore)
    checks.append({
        "from_frame":f,"to_frame":f+1,
        "candidate_first_eye_cm":a,"candidate_next_eye_cm":b,
        "original_first_eye_cm":native_a,"original_next_eye_cm":native_b,
        "candidate_step_cm":round(dist,3),
        "original_step_cm":round(math.dist(native_a,native_b),3),
        "full_body_first_hit":candidate_full,
        "riser_excluded_first_hit":candidate_masked,
        "original_full_body_first_hit":original_full,
        "native_floor_samples_start_mid_end":support,
        "eye_up_80cm_first_hits_start_mid_end":overhead,
    })

body_bad=[r for r in checks if r["full_body_first_hit"]]
other_bad=[r for r in checks if r["riser_excluded_first_hit"]]
support_bad=[(r["from_frame"],j,s)
             for r in checks for j,s in enumerate(r["native_floor_samples_start_mid_end"])
             if not s["supported"]]
up_bad=[(r["from_frame"],j,h)
        for r in checks for j,h in enumerate(r["eye_up_80cm_first_hits_start_mid_end"]) if h]
speed_bad=[r for r in checks if r["candidate_step_cm"]>MAX_FRAME_STEP_CM]
whole_local_pass=not(body_bad or other_bad or support_bad or up_bad or speed_bad)

result={
    "schema":"phase20.north.r18.wall114_single_z_native_proof.v1",
    "utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "editor_world":world.get_path_name(),
    "source_sha":{str(k):v for k,v in EXPECTED.items()},
    "read_only":True,"ue_actor_edits":0,"source_route_edits":0,"ue_saves":0,"renders":0,
    "source_original_frames_count":len(frames),
    "single_z_hypothesis":True,"unchanged_xy":True,
    "tested_window_frames":[FIRST_FRAME,LAST_FRAME],
    "full_19cm_radius_capsule_height_cm":2*CAPSULE_HALFHEIGHT_CM,
    "local_sweep_count":len(checks),
    "local_fullbody_bad_count":len(body_bad),
    "local_nonriser_bad_count":len(other_bad),
    "native_floor_sample_bad_count":len(support_bad),
    "native_up_eye_ray_bad_count":len(up_bad),
    "camera_movement_bad_count":len(speed_bad),
    "local_16_sweep_approval_screen":whole_local_pass,
    "whole_route_approval":False,
    "native_collision_uncertainty":"Query channel is the same as R17. Surfaces without collision cannot be certified by no-hit traces. Local success would require wider source route/body/tread and scene-camera visual proof.",
    "all_sweeps":checks,
    "decision":"LOCAL_PASS_FURTHER_FULL_ROUTE_PROOF_REQUIRED" if whole_local_pass else "HOLD_LOCAL_GEOMETRY_FAILED",
}
OUT.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(json.dumps({
    "receipt":str(OUT),
    "decision":result["decision"],
    "local_fullbody_bad":len(body_bad),
    "local_nonriser_bad":len(other_bad),
    "native_floor_samples_bad":len(support_bad),
    "native_up_eye_bad":len(up_bad),
    "speed_bad":len(speed_bad),
    "bad_fullbody_frames":[r["from_frame"] for r in body_bad],
    "bad_support_points":[[f,j,s["surface_minus_foot_cm"],(s["down_first_hit"] or {}).get("actor")]
                          for f,j,s in support_bad],
},indent=2))
