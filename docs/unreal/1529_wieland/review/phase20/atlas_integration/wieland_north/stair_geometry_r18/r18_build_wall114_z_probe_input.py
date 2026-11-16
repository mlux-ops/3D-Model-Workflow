"""Build ONE unproven, narrowly bounded Z-only native probe input.

Use the R17 measured horizontal upper tread Z=-81.88 at fixed source XY.
The proposal is not an editable route, render change, nor a claim of physical
continuity. Only the prime's R18 read-only Unreal proof can evaluate it.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
DOCS=HERE.parents[4]
SOURCE=DOCS/"owner_review/paths/North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json"
PLANNER=DOCS/"tools/wieland_paths.py"
R17=HERE.parent/"stair_geometry_r17/R17_WALL114_LOCAL_XY_NATIVE_PROOF_RESULT.json"
OUTPUT=HERE/"R18_WALL114_SINGLE_Z_PROBE_INPUT_HOLD.json"
SRC_SHA="8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d"
PLAN_SHA="2421f9e61ecc7d3c9233bec934544f4b2e19fb6bf1973b6dcad29a43d88b0877"
START=1068
CORE_START=1075
CORE_END=1079
FINISH=1082
TEST_FIRST=1067
TEST_LAST=1083
EYE_HEIGHT_CM=160.0


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)


def main():
    if OUTPUT.exists():
        raise RuntimeError("HOLD refusing overwrite of R18 input")
    if sha(SOURCE)!=SRC_SHA or sha(PLANNER)!=PLAN_SHA:
        raise RuntimeError("HOLD source/planner SHA changed")
    native=json.loads(R17.read_text(encoding="utf-8"))
    if native.get("stage1_candidate_count")!=24 or native.get("stage1_masked_supported_count")!=0:
        raise RuntimeError("HOLD unexpected native source condition")
    # Verify a single measured support plane on unchanged source X at two
    # flanking y offsets, for every f1075..1079, positive horizontal normal.
    sides=[x for x in native["stage1_station_tests"]
           if x["dx_cm"]==0 and x["dy_cm"] in (-10.,10.)]
    if len(sides)!=2:
        raise RuntimeError("HOLD no dual unchanged-X native tread witnesses")
    witness=[]
    for side in sides:
        for row in side["observed_station_hits"]:
            foot=row["support"]
            hit=foot["first_downward_hit"]
            if not foot["ok"] or hit is None or hit["impact_normal"][2]<.99:
                raise RuntimeError("HOLD upper measured floor support invalid")
            witness.append({
                "frame":row["frame"],"dy_cm":side["dy_cm"],
                "measured_world_z_cm":hit["impact_xyz_cm"][2],
                "normal":hit["impact_normal"],"actor":hit["actor"]
            })
    unique={w["measured_world_z_cm"] for w in witness}
    if len(witness)!=10 or len(unique)!=1:
        raise RuntimeError("HOLD upper tread top not constant and corroborated")
    tread_z=unique.pop()
    if tread_z!=-81.88:
        raise RuntimeError("HOLD native upper tread elevation changed")
    target_eye_z=round(tread_z+EYE_HEIGHT_CM,3)
    spec=importlib.util.spec_from_file_location("wieland_paths_r18_offline",PLANNER)
    wp=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wp)
    frames,summary=wp.plan(wp.load(str(SOURCE)))
    if len(frames)!=6714:
        raise RuntimeError("HOLD original frame planner count changed")
    peak_delta=round(target_eye_z-frames[CORE_START]["loc"][2],3)
    end_delta=round(target_eye_z-frames[CORE_END]["loc"][2],3)
    if not (0 < peak_delta <= 6.0 and 0 < end_delta < peak_delta):
        raise RuntimeError("HOLD unbounded Z target")
    out=[]
    for f in range(TEST_FIRST,TEST_LAST+1):
        src=frames[f]
        loc=src["loc"][:]
        dz=0.0
        if START < f < CORE_START:
            dz=peak_delta*smooth((f-START)/(CORE_START-START))
        elif CORE_START<=f<=CORE_END:
            dz=target_eye_z-loc[2]
        elif CORE_END < f < FINISH:
            dz=end_delta*(1.-smooth((f-CORE_END)/(FINISH-CORE_END)))
        candidate=[loc[0],loc[1],round(loc[2]+dz,3)]
        out.append({
            "frame":f,"source_segment":src["segment"],
            "source_eye_xyz_cm":loc,
            "trial_eye_xyz_cm":candidate,
            "delta_eye_z_cm":round(candidate[2]-loc[2],3),
            "R14_pitch_yaw_roll_deg":src["rot"],
            "no_xy_change":True,
        })
    maxstep=max(math.dist(a["trial_eye_xyz_cm"],b["trial_eye_xyz_cm"])
                for a,b in zip(out,out[1:]))
    maxbase=max(math.dist(a["source_eye_xyz_cm"],b["source_eye_xyz_cm"])
                for a,b in zip(out,out[1:]))
    maxextra=max(abs(x["delta_eye_z_cm"]) for x in out)
    if maxstep>3.5 or maxextra>6.0 or any(not x["no_xy_change"] for x in out):
        raise RuntimeError("HOLD candidate motion too large or XY changed")
    report={
        "schema":"phase20.north.r18.single_vertical_wall114_native_probe_input.v1",
        "status":"UNVERIFIED_NATIVE_HOLD_NOT_A_ROUTE_OR_RENDER_CANDIDATE",
        "R14_source_path":str(SOURCE),
        "R14_sha256":SRC_SHA,
        "planner_sha256":PLAN_SHA,
        "R17_wall114_result_path":str(R17),
        "R17_wall114_result_sha256":sha(R17),
        "native_tread_surface_witnesses":witness,
        "native_upper_tread_surface_world_z_cm":tread_z,
        "modeled_eye_above_tread_cm":EYE_HEIGHT_CM,
        "single_target_eye_world_z_cm":target_eye_z,
        "original_critical_Z_cm":{
            str(f):frames[f]["loc"][2] for f in range(CORE_START,CORE_END+1)},
        "bounded_probe_frames_inclusive":[TEST_FIRST,TEST_LAST],
        "nonzero_delta_frames_inclusive":[START+1,FINISH-1],
        "full_target_eye_z_frames_inclusive":[CORE_START,CORE_END],
        "peak_trial_elevation_change_cm":maxextra,
        "maximum_trial_camera_step_per_frame_cm":round(maxstep,3),
        "maximum_original_camera_step_same_window_cm":round(maxbase,3),
        "geometry_note":"Source XY and all original route records stay unchanged. In-memory Z-only target exactly matches native flat upper tread Z + measured source eye offset. Smooth taper is a hypothesis requiring an actual native swept body and foot-support acceptance.",
        "source_route_file_mutated":False,
        "candidate_route_file_created":False,
        "native_UE_calls":0,
        "frames":out,
    }
    OUTPUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "output":str(OUTPUT),
        "R17_sha":report["R17_wall114_result_sha256"],
        "tread_z":tread_z,
        "eye_target_z":target_eye_z,
        "peak_delta_cm":maxextra,
        "max_trial_step_cm":round(maxstep,3),
        "max_source_step_cm":round(maxbase,3),
        "poses":[{"f":x["frame"],"source_z":x["source_eye_xyz_cm"][2],
                  "trial_z":x["trial_eye_xyz_cm"][2],
                  "delta_z":x["delta_eye_z_cm"]} for x in out],
        "status":report["status"]
    },indent=2))


if __name__=="__main__":
    main()
