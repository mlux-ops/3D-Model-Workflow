"""Copy-only cinematic bathroom routes from saved UE actor positions and owner paths.

Works entirely offline: reads JSON snapshots and owner routes, writes only beside
this module. Original owner routes, Unreal assets and active sequences are untouched.
Run: python bathroom_focus_R04.py

The destination-point ``look_sequence`` format is already read by the prime's
current wieland_paths.py. Each stage leaves camera XYZ stationary and gives the
global angular smoother time to arrive at the new target and hold it in view.
Source-derived mirror targets are labeled; there is no asserted mirror actor.
"""
from __future__ import annotations

import copy
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[4]  # docs/unreal/1529_wieland
ATLAS = HERE.parents[1]
SNAPSHOT = ATLAS / "ue_snapshot_20261115.json"
ROUTES = DOCS / "owner_review" / "paths"

SOURCES = [
    "R04 North Triplex Basement Rec Cabinets Laundry Stairs First Second",
    "Third Fourth Roof Smooth R04",
]
OUTPUT_NAMES = {
    "R04 North Triplex Basement Rec Cabinets Laundry Stairs First Second": "R05 North Triplex Basement First Second Bathroom Focus",
    "Third Fourth Roof Smooth R04": "Third Fourth Roof Smooth R05 Bathroom Focus",
}

# Camera positions in cm, taken from the owner's actual drawn-route points.
# Annotations describe supported viewing targets, not assumed object dimensions.
PROFILES = [
    {
        "key": "2F_NORTH_REAR_BATH",
        "plan": "second_floor", "station_hint_cm": [-1271, -2438, 688],
        "station_max_distance_cm": 42,
        "beats": [
            ("vanity_lavatory", [-1353.9, -2450.8, 615.0], "NorthTriplex|Sink-Lavatory-KOHLER-Kathryn", "actor"),
            ("mirror_center_above_lavatory", [-1359.0, -2450.8, 717.0], "lavatory+sconce plane; no separately placed mirror actor", "inferred_from_fixture_pair"),
            ("sconce_left", [-1364.5, -2442.5, 741.7], "NorthTriplex|Sconce-KOHLER-PURIST-K-27263", "actor"),
            ("sconce_right", [-1364.5, -2469.7, 741.7], "NorthTriplex|Sconce-KOHLER-PURIST-K-27263", "actor"),
            ("shower_head_wall", [-1360.0, -2298.7, 731.1], "NorthTriplex|Shower-Brizo-Showerhead_Low_Flow", "actor"),
            ("shower_valve_return_wall", [-1376.7, -2297.4, 647.4], "NorthTriplex|Shower_Trims-Brizo-Roccesco", "actor"),
        ],
    },
    {
        "key": "2F_NORTH_SECONDARY_BATH",
        "plan": "second_floor", "station_hint_cm": [-1256, -1230, 688],
        "station_max_distance_cm": 40,
        "beats": [
            ("vanity_basin_a", [-1163.0, -1225.0, 620.0], "NorthTriplex|Sink-Drop_In-Under_Mount-KOHLER-Iron_Plains", "actor"),
            ("vanity_basin_b", [-1163.0, -1089.0, 620.0], "NorthTriplex|Sink-Drop_In-Under_Mount-KOHLER-Iron_Plains", "actor"),
            ("mirror_plane_above_double_basin", [-1163.0, -1155.0, 723.0], "two actual sink objects; mirror position not separately registered", "inferred_from_double_lavatory"),
            ("shower_wet_wall", [-1212.5, -1371.3, 676.0], "NorthTriplex|Generic_Models_Shower_-_Fully_Parametric", "derived_vertical_from_shower_actor"),
        ],
    },
    {
        "key": "3F_SOUTH_REAR_GUEST_BATH",
        "plan": "third_floor", "station_hint_cm": [-286, -2425, 1013],
        "station_max_distance_cm": 55,
        "beats": [
            ("vanity_lavatory", [-155.0, -2450.0, 919.0], "SouthPenthouse|Sink-Drop_In-Under_Mount-KOHLER-Iron_Plains", "actor"),
            ("mirror_center", [-155.0, -2450.0, 1046.0], "verified lavatory X/Y; mirror Z inferred", "inferred_from_lavatory"),
            ("sconce_near_mirror", [-138.8, -2418.3, 1087.1], "NorthPenthouse|Sconce-KOHLER-PURIST-K-27263; mirrored south", "mirrored_design_inference"),
        ],
    },
    {
        "key": "3F_SOUTH_MID_BATH",
        "plan": "third_floor", "station_hint_cm": [-639, -1431, 1013],
        "station_max_distance_cm": 45,
        "beats": [
            ("vanity_lavatory", [-721.0, -1419.0, 919.0], "SouthPenthouse|Sink-Undermount-Lavatory-KOHLER-Verticyl", "actor"),
            ("mirror_center_above_lavatory", [-721.0, -1419.0, 1037.0], "verified lavatory X/Y; mirror Z inferred", "inferred_from_lavatory"),
            ("mirror_sconce", [-735.8, -1373.3, 1082.0], "NorthPenthouse|Sconce-KOHLER-PURIST-K-27263; mirrored south", "mirrored_design_inference"),
        ],
    },
    {
        "key": "3F_SOUTH_SHOWER_REVEAL",
        "plan": "third_floor", "station_hint_cm": [-574, -1405, 1013],
        "station_max_distance_cm": 54,
        "beats": [
            ("shower_head_wall", [-295.0, -1587.2, 1062.0], "NorthPenthouse|Showerhead-Waterworks-Universal; design mirrored south", "mirrored_design_inference"),
            ("shower_return_wall", [-233.4, -1232.8, 1050.0], "NorthPenthouse|AXOR-Citterio-C-Overhead-shower; design mirrored south", "mirrored_design_inference"),
        ],
    },
    {
        "key": "4F_SOUTH_POWDER_OR_BAR_SCONCE",
        "plan": "fourth_floor", "station_hint_cm": [-528, -996, 1339],
        "station_max_distance_cm": 52,
        "beats": [
            ("wall_sconce", [-448.6, -938.8, 1346.2], "SouthPenthouse|Sconce-KOHLER-PURIST-K-32375", "actor"),
            ("wall_sconce_upper_detail", [-448.6, -945.5, 1364.9], "SouthPenthouse|Sconce-KOHLER-PURIST-K-32375", "actor"),
        ],
        "caveat": "4F snapshot also shows kitchen/bar faucets here; no confirmed vanity, mirror or shower actor. Do not fabricate a shower or label this stop a certified bathroom.",
    },
]

# Exclusion radii are deliberately conservative *proxies* centered on actual
# shower fixtures or their mirrored positions; they are not surveyed glass
# extents. Original route near the rear shower is shortened in the copied 2F
# paths. Prime still must perform native line-of-sight/collision validation.
WET = {
    "second_floor": [
        {"xy": [-1300.49, -2297.41], "radius_cm": 105.0, "source": "NorthTriplex shower assembly at z528"},
        {"xy": [-1212.54, -1371.26], "radius_cm": 85.0, "source": "NorthTriplex second shower at z528"},
    ],
    "third_floor": [
        {"xy": [-295.0, -1587.2], "radius_cm": 95.0, "source": "NorthPenthouse shower fixture mirrored into SouthPenthouse"},
        {"xy": [-233.4, -1232.8], "radius_cm": 95.0, "source": "NorthPenthouse shower head mirrored into SouthPenthouse"},
        {"xy": [-117.0, -2297.0], "radius_cm": 80.0, "source": "SouthPenthouse Glass_Railing saved component, material/role uncertain"},
    ],
}


def xy(q):
    return (float(q["x_cm"]), float(q["y_cm"]))


def distance(q, p):
    return math.hypot(float(q["x_cm"]) - p[0], float(q["y_cm"]) - p[1])


def min_segment_distance(a, b, center):
    ax, ay = xy(a); bx, by = xy(b)
    dx, dy = bx-ax, by-ay
    t = max(0.0, min(1.0, ((center[0]-ax)*dx+(center[1]-ay)*dy) / max(dx*dx+dy*dy, 1e-9)))
    return math.hypot(ax+t*dx-center[0], ay+t*dy-center[1])


def _trim_rear_shower_loop(route):
    """Retain the entry/exit points; replace the unsafe 2F shower approach by a short reverse walk.

    Locates the distinctive owner-drawn rear loop by its own XY points and requires
    a same-plan near-parallel safe bridge. Never changes geometry on other floors.
    """
    pts = route["points"]
    targets = [i for i, q in enumerate(pts) if q.get("plan") == "second_floor"
               and -1390 <= q["x_cm"] <= -1230 and -2400 <= q["y_cm"] <= -2230
               and distance(q, WET["second_floor"][0]["xy"]) < WET["second_floor"][0]["radius_cm"]]
    if not targets:
        return 0
    lo, hi = min(targets), max(targets)
    if hi - lo > 35:
        raise ValueError("unrecognized second-floor shower excursion; no geometry change")
    # Back off to the existing safe stations on the *same* walking loop.
    a, b = lo-1, hi+1
    while a>0 and distance(pts[a], WET["second_floor"][0]["xy"]) < 128: a -= 1
    while b<len(pts)-1 and distance(pts[b], WET["second_floor"][0]["xy"]) < 128: b += 1
    if pts[a].get("plan") != "second_floor" or pts[b].get("plan") != "second_floor":
        raise ValueError("could not find safe same-floor arrival/departure")
    if math.dist(xy(pts[a]), xy(pts[b])) > 145:
        raise ValueError("existing shower loop cannot be bypassed without unsupported wall-crossing bridge")
    if min_segment_distance(pts[a], pts[b], WET["second_floor"][0]["xy"]) < 122:
        raise ValueError("straight safe corridor bypass not established")
    # Densify along a documented clear straight link; it avoids spline cutting
    # across the shower on the no-custom-segment version of the planner.
    bridge = []
    n=max(4,int(math.dist(xy(pts[a]),xy(pts[b]))/12))
    for j in range(1,n):
        t=j/n
        q=copy.deepcopy(pts[a]);q["x_cm"]=round(pts[a]["x_cm"]*(1-t)+pts[b]["x_cm"]*t,3)
        q["y_cm"]=round(pts[a]["y_cm"]*(1-t)+pts[b]["y_cm"]*t,3)
        q["z_cm"]=pts[a]["z_cm"]
        q["look"]={"mode":"forward"};q["pause_s"]=0
        q["source"]="R04 linear bypass of original wet-area loop"
        bridge.append(q)
    removed = b-a-1
    route["points"] = pts[:a+1] + bridge + pts[b:]
    return removed


def _make_departure(route):
    """A final 2F bathroom visit exits along the already drawn arrival path."""
    q=route["points"]
    if q[-1].get("plan") != "second_floor": return 0
    # The two active source variants both end inside the forward 2F bathroom.
    last_xy=xy(q[-1])
    if math.dist(last_xy, (-1259.0,-1275.0)) > 100: return 0
    start = max(0,len(q)-1)
    while start > 0 and q[start].get("plan") == "second_floor" and q[start]["y_cm"] < -905:
        start -= 1
    if q[start].get("plan") != "second_floor":start+=1
    back=[]
    for original in reversed(q[start:-1]):
        pt=copy.deepcopy(original);pt["look"]={"mode":"forward"};pt.pop("look_sequence",None)
        pt["pause_s"]=0.0
        pt["source"]="R04 exit, reverse of owner's accessible second-floor entry"
        back.append(pt)
    q.extend(back)
    return len(back)


def _find_station(route, profile):
    hint=profile["station_hint_cm"]
    p=route["points"]
    candidates=[(i,distance(q,hint)) for i,q in enumerate(p)
                if q.get("plan") == profile["plan"] and abs(q["z_cm"]-hint[2]) < 12]
    if not candidates: return None
    i,dist=min(candidates,key=lambda x:x[1])
    if dist > profile["station_max_distance_cm"]: return None
    if any(distance(p[i], g["xy"]) <= g["radius_cm"]+8
           for g in WET.get(profile["plan"],[])):
        return None
    if i==0 or i>=len(p)-1: return None
    return i


def _duration(last, target, station):
    def angle(t):return math.degrees(math.atan2(t[1]-station[1], t[0]-station[0]))
    yaw_delta=abs((angle(target)-angle(last)+180)%360-180)
    # Minimum 3.2 seconds per station target; wide turns approach 22 deg/s.
    return round(min(9.5,max(3.2,yaw_delta/22.0+1.1)),2)


def _anchor_present(snapshot, source):
    if source in ("inferred_from_fixture_pair","inferred_from_double_lavatory",
                  "inferred_from_lavatory","derived_vertical_from_shower_actor",
                  "mirrored_design_inference"):
        return True
    # Coordinates are separately asserted by saved observed source; the parser
    # accepts the exact family token as a corroborating ground truth.
    level, token = source.split("|", 1)
    return any(level in a.get("path", "") and token.lower() in a.get("label", "").lower()
               for a in snapshot["actors"])


def add_beats(route,snapshot):
    result=[]
    for prof in PROFILES:
        idx=_find_station(route,prof)
        if idx is None:continue
        station=route["points"][idx]
        current=[station["x_cm"]+100.0,station["y_cm"],station["z_cm"]]
        series=[]
        for name,target,provenance,quality in prof["beats"]:
            if quality == "actor" and not _anchor_present(snapshot,provenance):
                continue
            dt=_duration(current,target,[station["x_cm"],station["y_cm"],station["z_cm"]])
            series.append({"mode":"target", "x_cm":target[0], "y_cm":target[1], "z_cm":target[2],
                           "duration_s":dt, "r04_beat":name, "r04_source":provenance,
                           "r04_evidence":quality})
            current=target
        if not series:continue
        # Release camera to the documented next path direction for a natural exit.
        dest=route["points"][idx+1]
        dx=dest["x_cm"]-station["x_cm"];dy=dest["y_cm"]-station["y_cm"]
        if math.hypot(dx,dy)<10 and idx+2<len(route["points"]):
            dest=route["points"][idx+2]
            dx=dest["x_cm"]-station["x_cm"];dy=dest["y_cm"]-station["y_cm"]
        if math.hypot(dx,dy)>=10:
            # page yaw +90 deg = Unreal atan2(dy,dx) heading convention
            depart=(math.degrees(math.atan2(dy,dx))+90)%360
            series.append({"mode":"yaw", "yaw_deg":round(depart,3),"pitch_deg":-4.0,
                           "duration_s":3.6,"r04_beat":"slow_turn_to_exit"})
        station["look_sequence"]=series
        station["pause_s"]=0.7
        result.append({"key":prof["key"],"source_point_index":idx,"station_cm":[station[k] for k in ("x_cm","y_cm","z_cm")],
                       "targets":len(series),"caveat":prof.get("caveat","")})
    return result


def _check_guard_points(route):
    seen=[]
    for plan,guards in WET.items():
        coords=[q for q in route["points"] if q.get("plan")==plan]
        for g in guards:
            d=min((distance(q,g["xy"]) for q in coords),default=math.inf)
            segments=min((min_segment_distance(a,b,g["xy"]) for a,b in zip(coords,coords[1:])),default=math.inf)
            if min(d,segments) < g["radius_cm"]-1:
                seen.append({"plan":plan,"center":g["xy"],"closest_cm":round(min(d,segments),1),"guard_cm":g["radius_cm"]})
    return seen


def build_route(path,snapshot):
    path=Path(path)
    original=json.loads(path.read_text(encoding="utf-8"))
    route=copy.deepcopy(original)
    removed=_trim_rear_shower_loop(route) if any(q.get("plan")=="second_floor" for q in route["points"]) else 0
    added=_make_departure(route) if any(q.get("plan")=="second_floor" for q in route["points"]) else 0
    beats=add_beats(route,snapshot)
    route["name"]=OUTPUT_NAMES.get(path.stem,path.stem+" Bathroom Focus R05")
    route["look_tau_s"]=max(1.3,float(original.get("look_tau_s",1.3)))
    route["bathroom_focus_r04"]={"source_path":path.name,"original_point_count":len(original["points"]),
        "unsafe_original_2f_shower_loop_points_removed":removed,"reverse_source_exit_points_added":added,
        "beats":beats,"unverified_wet_guard_contacts":_check_guard_points(route),
        "note":"Camera only rotates at original accessible owner waypoints; shower/glass extents require prime native clearance check. Mirrors without independent actors are inferred."}
    if route["bathroom_focus_r04"]["unverified_wet_guard_contacts"]:
        raise ValueError("R04 wet guard intersection; refusing derived route "+path.name)
    out=HERE/(route["name"]+".json")
    out.write_text(json.dumps(route,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return out,route["bathroom_focus_r04"]


def main():
    snapshot=json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    for name in SOURCES:
        src=ROUTES/(name+".json")
        if not src.exists():continue
        out,meta=build_route(src,snapshot)
        print(out.name, "2F_rear_points_removed=",meta["unsafe_original_2f_shower_loop_points_removed"],
              "exit_points=",meta["reverse_source_exit_points_added"],
              "focus_stations=",[(b["key"],b["source_point_index"])for b in meta["beats"]],
              "wet_guard_contacts=",meta["unverified_wet_guard_contacts"])


if __name__ == "__main__":main()
