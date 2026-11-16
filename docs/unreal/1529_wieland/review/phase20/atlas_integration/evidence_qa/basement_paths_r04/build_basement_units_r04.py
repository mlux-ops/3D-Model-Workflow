"""Build copy-only, physically separate North/South triplex traversals for UE5.9.

Input: owner's ORIGINAL South basement, original North upper R02 route, measured
Phase11 stair points, and the interior model's actual X=-754.38 mirror plane.
No Unreal calls. All writes stay inside this worker's basement_paths_r04.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[4]
PARTY_X = -754.38
MIRROR_CONST = 2 * PARTY_X
EYE_CM = 160.0

SOURCES = {
    "south_original_basement": PROJECT / "owner_review/paths/Basement Tour.json",
    "owner_first_second": PROJECT / "owner_review/paths/Basement First Second Smooth R02.json",
    "owner_original_first": PROJECT / "owner_review/paths/First Floor.json",
    "owner_original_second": PROJECT / "owner_review/paths/Second Floor.json",
    "stair_legs": PROJECT / "review/phase11/paths/triplex_legs.json",
    "lower_occupancy": PROJECT / "review/phase11/paths/map_L.json",
    "first_occupancy": PROJECT / "review/phase11/paths/map_1.json",
    "second_occupancy": PROJECT / "review/phase11/paths/map_2.json",
    "interior_mirror": PROJECT / "tools/wieland_interiors.py",
}


def load(name):
    return json.loads(SOURCES[name].read_text(encoding="utf-8"))


south_basement = load("south_original_basement")["points"]
owner_combined = load("owner_first_second")["points"]
stairs = load("stair_legs")["legs"]
OCCUPANCY={"lower_level":load("lower_occupancy"),"first_floor":load("first_occupancy"),"second_floor":load("second_occupancy")}
assert "PARTY_X = -754.38" in SOURCES["interior_mirror"].read_text(encoding="utf-8")


def mirror_x(x):
    return round(MIRROR_CONST - float(x), 3)


def xyz(point):
    return [round(float(point[k]), 3) for k in ("x_cm", "y_cm", "z_cm")]


def distance(a, b):
    return math.dist(xyz(a), xyz(b))


def point(x, y, z, plan, *, segment=None, look=None, pause=0.0, focus=None, origin=None):
    p = {"plan":plan,"x_cm":round(float(x),3),"y_cm":round(float(y),3),
         "z_cm":round(float(z),3),"pause_s":round(float(pause),2),
         "look":copy.deepcopy(look) if look else {"mode":"forward"}}
    if segment:
        p["segment"] = segment
    if focus:
        p["focus_beat"] = focus
    if origin:
        p["source_hint"] = origin
    return p


def transformed(source, side):
    p = copy.deepcopy(source)
    if side == "north":
        p["x_cm"] = mirror_x(p["x_cm"])
        if p.get("look",{}).get("mode") == "target":
            p["look"]["x_cm"] = mirror_x(p["look"]["x_cm"])
    return p


def from_north(source, side):
    p = copy.deepcopy(source)
    if side == "south":
        p["x_cm"] = mirror_x(p["x_cm"])
        if p.get("look",{}).get("mode") == "target":
            p["look"]["x_cm"] = mirror_x(p["look"]["x_cm"])
    return p


def focus_target_south(kind):
    # Washer location is a true actor position from ue_snapshot_20261115.json;
    # casework positions/physical dryer are NOT established by a native readback.
    # Rec-room target reuses owner's original lower-level look position.
    reference = {
        "rec_room_cabinet_run": (-180.65,-2164.35,-30.0),
        "rec_room_cabinet_details": (-221.41,-2229.91,-55.0),
        "laundry_washer": (-169.484,-1498.427,-45.0),
        "laundry_dryer_expected": (-244.0,-1498.427,-45.0),
        "laundry_cabinet_wall": (-290.0,-1540.0,-20.0),
    }
    return reference[kind]


def add_beat(p, side, name, pause_s, confidence):
    x,y,z = focus_target_south(name)
    if side == "north":
        x = mirror_x(x)
    p["look"] = {"mode":"target","x_cm":round(x,3),"y_cm":y,"z_cm":z}
    p["pause_s"] = pause_s
    p["focus_beat"] = name
    p["focus_basis"] = confidence
    return p


def sequence_stage(side, name, duration_s):
    x,y,z=focus_target_south(name)
    if side == "north":
        x=mirror_x(x)
    return {"mode":"target","x_cm":round(x,3),"y_cm":y,"z_cm":z,
            "duration_s":duration_s,"beat":name}


def append_unique(target, sequence):
    for p in sequence:
        if target and distance(target[-1],p) < 0.9:
            # A duplicated landing is intentionally kept once; focus behavior
            # can still remain on the earlier point.
            continue
        target.append(p)


def stairs_ascending(leg_index, side):
    measured = stairs[leg_index]["stair"]
    ordered = sorted((list(v) for v in measured),key=lambda x:x[2])
    # Sort ascending by floor elevation; measured stair sequence has changing
    # X/Y and occasional equal tread elevations; stable sort preserves ties.
    result=[]
    for x,y,floor in ordered:
        if side=="south":
            x=mirror_x(x)
        result.append(point(x,y,floor+EYE_CM,"transition",segment="stair",
                            origin=f"phase11:triplex_legs:{leg_index}:tread_z={floor}"))
    # Segment type is attached to the segment leaving a point. The final
    # landing-to-hallway segment is a walk, not another stair flight.
    result[-1].pop("segment",None)
    return result


def validate_side(points,side):
    # No intermediate point or target crosses the unit party wall.
    margin = 0.0
    assert all(p["x_cm"] < PARTY_X-margin for p in points) if side=="north" else all(p["x_cm"] > PARTY_X+margin for p in points)
    assert all((p["look"]["x_cm"] < PARTY_X if side=="north" else p["look"]["x_cm"]>PARTY_X)
               for p in points if p.get("look",{}).get("mode")=="target")
    for p in points:
        for look in p.get("look_sequence",[]):
            assert look["x_cm"] < PARTY_X if side=="north" else look["x_cm"]>PARTY_X


def occupancy_summary(points,side):
    """Read-only conservative grid flagging; 10cm Phase11 cells are not clearance."""
    hits=[]; category=Counter()
    for i,p in enumerate(points):
        floor=p["plan"]
        if floor not in OCCUPANCY:
            continue
        grid=OCCUPANCY[floor]
        x=p["x_cm"] if side=="north" else mirror_x(p["x_cm"])
        ix=round((x-grid["x0"])/grid["cell"])
        iy=round((p["y_cm"]-grid["y0"])/grid["cell"])
        if not (0<=ix<grid["nx"] and 0<=iy<grid["ny"]):
            category["out_of_phase11_extent"]+=1
            hits.append({"point_index":i,"floor":floor,"status":"outside_grid"})
            continue
        label_ix, scalar=grid["cells"][ix][iy]
        if label_ix >= 0:
            label=grid["labels"][label_ix]
            if label.startswith("Walls_"):
                status="wall_label_at_waypoint"
            elif label.startswith("Runs_"):
                status="stair_run_at_floor_waypoint"
            else:
                status="object_label_at_waypoint"
            category[status]+=1
            hits.append({"point_index":i,"floor":floor,"label":label,"status":status,"grid_value":scalar})
        else:
            category["grid_label_clear"]+=1
    return {"counts":dict(category),"flagged_points":hits[:80],
            "basis":"Phase11 north unit 10cm occupancy grid; mirrored south uses reflection, not a separately measured south survey"}


def build(side):
    # The owner's baseline basement originally terminated at point 44, close
    # to the party wall. Point 40 is ~52 cm from the CORRECT unit's measured
    # lower stair foot after mirroring; points 41-44 needlessly turn toward
    # the party line. This avoids crossing a staircase with floor-height eye Z.
    base=[transformed(p,side) for p in south_basement[:41]]
    for i,p in enumerate(base):
        p["source_hint"]=f"owner:Basement Tour.json:{i}"
    rec={14:("rec_room_cabinet_run",1.9,"owner original view target; casework exact asset UNVERIFIED"),
         17:("rec_room_cabinet_details",2.0,"owner original view target; casework exact asset UNVERIFIED"),
         24:("laundry_cabinet_wall",1.6,"provisional cabinetry wall; spatial actor bounds missing"),
         26:("laundry_washer",2.3,"observed UE actor lower-floor XY; washer at floor -152.4"),
         28:("laundry_dryer_expected",1.9,"dryer placeholder beside washer; no dryer actor proven"),
         31:("laundry_cabinet_wall",1.6,"provisional cabinet wall; confirm mesh bounds")}
    for i,(name,pause,basis) in rec.items():
        add_beat(base[i],side,name,pause,basis)
    # The UE5.9 path planner now supports camera turns at a stationary
    # waypoint. These are distinct sustained targets, not a single rapid
    # pan that loses the actual cabinetry/appliances.
    base[17]["look_sequence"]=[
        sequence_stage(side,"rec_room_cabinet_run",2.3),
        sequence_stage(side,"rec_room_cabinet_details",2.2),
    ]
    base[27]["look_sequence"]=[
        sequence_stage(side,"laundry_washer",2.0),
        sequence_stage(side,"laundry_dryer_expected",1.9),
        sequence_stage(side,"laundry_cabinet_wall",2.2),
    ]

    stair_a=stairs_ascending(5,side)  # L(-152) to 1(203), proven sampled stair
    stair_b=stairs_ascending(1,side)  # 1(203) to 2(528), reverse descending probe
    p40 = base[-1]
    foot = stair_a[0]
    # Add short entry leg inside the SAME unit, avoiding interpolating through
    # the party wall or crossing the higher treads laterally.
    mid = point((p40["x_cm"]+foot["x_cm"])/2,(p40["y_cm"]+foot["y_cm"])/2,
                (p40["z_cm"]+foot["z_cm"])/2,"lower_level",segment="stair_approach",
                look={"mode":"target","x_cm":foot["x_cm"],"y_cm":foot["y_cm"],"z_cm":68.0},
                origin="short local stair approach from owner lower p40")

    first=[from_north(p,side) for p in owner_combined if p["plan"]=="first_floor"]
    second=[from_north(p,side) for p in owner_combined if p["plan"]=="second_floor"]
    for i,p in enumerate(first):p["source_hint"]=f"owner:Basement First Second Smooth R02:first:{i}"
    for i,p in enumerate(second):p["source_hint"]=f"owner:Basement First Second Smooth R02:second:{i}"

    # Positive evidence of each physical stair landing, not just floor order:
    # measured tread levels -152/203/528 versus finished -152.4/203.2/528.3,
    # all camera eye heights offset exactly 160 cm from their tread Z.
    stair_interfaces={
        "lower_walk_to_stair_a_foot_cm":round(distance(base[-1],stair_a[0]),3),
        "stair_a_top_to_first_waypoint_cm":round(distance(stair_a[-1],first[0]),3),
        "first_last_to_stair_b_foot_cm":round(distance(first[-1],stair_b[0]),3),
        "stair_b_top_to_second_waypoint_cm":round(distance(stair_b[-1],second[0]),3),
        "stair_a_tread_count":len(stair_a),
        "stair_b_tread_count":len(stair_b),
        "measured_floor_z_cm":{"L":-152.4,"1":203.2,"2":528.3},
        "eye_offset_from_tread_cm":EYE_CM,
        "landings_eye_cm":[stair_a[0]["z_cm"],stair_a[-1]["z_cm"],stair_b[-1]["z_cm"]],
        "floor_to_eye_deltas_cm":{
            "L":round(stair_a[0]["z_cm"]-(-152.4),2),
            "1":round(stair_a[-1]["z_cm"]-203.2,2),
            "2":round(stair_b[-1]["z_cm"]-528.3,2),
        },
    }
    assert stair_interfaces["lower_walk_to_stair_a_foot_cm"]<60
    assert stair_interfaces["stair_a_top_to_first_waypoint_cm"]<1
    assert stair_interfaces["first_last_to_stair_b_foot_cm"]<1
    assert stair_interfaces["stair_b_top_to_second_waypoint_cm"]<1

    allpoints=[]
    for seq in (base,[mid],stair_a,first,stair_b,second):
        append_unique(allpoints,seq)
    validate_side(allpoints,side)

    transitions = [(allpoints[i]["plan"], allpoints[i+1]["plan"], round(distance(allpoints[i],allpoints[i+1]),2))
                   for i in range(len(allpoints)-1) if allpoints[i]["plan"]!=allpoints[i+1]["plan"]]
    gaps=[(i,round(distance(a,b),1),a["plan"],b["plan"]) for i,(a,b) in enumerate(zip(allpoints,allpoints[1:])) if distance(a,b)>200.0]

    return {
        "name":f"R04 {side.title()} Triplex Basement Rec Cabinets Laundry Stairs First Second",
        "version":4,"speed_m_per_s":1.0,"fps":30,"resolution":[1920,1080],"quality":"realtime",
        "look_ahead_cm":140.0,"look_tau_s":1.8,
        "unit_id":f"{side}_triplex","party_x_cm":PARTY_X,"route_start":"lower_level",
        "route_end":"second_floor","physical_interunit_connection":False,
        "notes":"Copy-only candidate; floor X remains entirely in named unit. Cut between unit takes in edit, not an in-scene crossing.",
        "points":allpoints,
        "candidate_geometry":{
            "original_basement_points_used":41,"north_measured_stair_leg_indices":[5,1],
            "mirrored":side=="south", "point_count":len(allpoints),
            "min_x_cm":min(p["x_cm"] for p in allpoints),"max_x_cm":max(p["x_cm"] for p in allpoints),
            "max_point_step_cm":round(max(distance(a,b) for a,b in zip(allpoints,allpoints[1:])),2),
            "step_gaps_gt_200_cm":gaps,"plan_transitions":transitions,
            "point_categories":dict(Counter(p["plan"] for p in allpoints)),
            "stair_interfaces":stair_interfaces,
            "minimum_party_wall_waypoint_distance_cm":round(min(abs(p["x_cm"]-PARTY_X) for p in allpoints),3),
            "phase11_occupancy":occupancy_summary(allpoints,side),
        },
    }


def main():
    output={}
    for side in ("north","south"):
        route=build(side)
        dest=HERE/f"R04_{side.title()}_Triplex_Basement_First_Second_Copy.json"
        dest.write_text(json.dumps(route,indent=2,ensure_ascii=False),encoding="utf-8")
        output[side]={"path":str(dest),"point_count":len(route["points"]),
                      "source_original":str(SOURCES["south_original_basement"]),
                      "metrics":route["candidate_geometry"]}
    manifest={"generator":str(Path(__file__).resolve()),"party_x_cm":PARTY_X,
              "mirror_formula":"x_mirrored=2*(-754.38)-x", "sources":{
               name:{"path":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()} for name,path in SOURCES.items()},
              "routes":output,"interunit_sequence":["R04_North_Triplex_Basement_First_Second_Copy.json",
                   "CUT_TO_SEPARATE_UNIT","R04_South_Triplex_Basement_First_Second_Copy.json"],
              "geometric_holds":[
                  "No public interunit opening or cross-party stair verified; separate video cuts required.",
                  "Rec cabinet and laundry cabinet exact target mesh/bounds not exposed by read-only actor transforms; view positions provisional.",
                  "South basement physical dryer actor not present by Dryer label in snapshot; dryer focus target estimated adjacent to known washer.",
                  "Phase11 occupancy from 2026-11-13 is a sparse evidence grid; mirrored south geometry and both stair widths need native clearance readback before release.",
                  "R04 stair treads are actual sampled floor-height probes offset by 160 cm eye; UE camera animation/look interpolation still prime-controlled.",
              ]}
    (HERE/"R04_Basement_Unit_Routes_Manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    for side in output:
        r=output[side]
        print(side.upper(),"points",r["point_count"],"file",r["path"],"stats",r["metrics"]["max_point_step_cm"],r["metrics"]["step_gaps_gt_200_cm"])


if __name__=="__main__":
    main()
