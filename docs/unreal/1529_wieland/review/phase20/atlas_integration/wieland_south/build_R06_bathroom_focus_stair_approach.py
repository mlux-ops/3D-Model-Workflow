"""Create a copy-only R06 from saved R05 after mapped stair-approach verification.

The only geometry edit is removal of six wrong-level third-floor approach
waypoints that were routed across the south stair treads and a CMU wall. The
existing final clear 3F point and measured stair entry are 3.47cm apart.
No Unreal calls, no mutation of R05, no assumptions about other floor routes.
"""
import copy
import hashlib
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
DOCS=HERE.parents[3]
SOURCE=DOCS/"owner_review/paths/Third Fourth Roof Smooth R05 Bathroom Focus.json"
GRID=HERE/"phase20_upper_corridor_3_4_R.json"
STAIR_TRACE=HERE/"phase20_R04_south_native_stair_trace.json"
OUTPUT=HERE/"Third Fourth Roof Smooth R06 Bathroom Focus.json"
RECEIPT=HERE/"Third_Fourth_Roof_R06_StairApproach_Changes.json"

def fail(msg):
    raise RuntimeError("R06 HOLD; no new route: "+msg)

if OUTPUT.exists():
    fail("An R06 file already exists; refusing to overwrite")

source_bytes=SOURCE.read_bytes()
source=json.loads(source_bytes.decode("utf-8"))
route=source["points"]
if len(route)!=431:
    fail(f"R05 waypoint count changed from 431 to {len(route)}")
if route[197]["plan"]!="third_floor" or route[204]["_stair_source"]!="C_3_to_4":
    fail("Expected south C-stair waypoint identities absent")
if not all(p["plan"]=="third_floor" for p in route[198:204]):
    fail("Expected six trailing third-floor detour points were altered")
if any(route[i].get("bathroom_focus") or route[i]["look"].get("mode")!="forward"
       or float(route[i].get("pause_s",0))!=0 for i in range(198,204)):
    fail("A point in the removal span may contain owner focus/hold work")

grid=json.loads(GRID.read_text(encoding="utf-8"))
if not grid.get("read_only",True) or set(grid.get("levels",{}))!={"3","4","R"}:
    fail("Native corridor snapshot incomplete")
floor=grid["levels"]["3"]
if not (floor["x0"]==-1450 and floor["y0"]==-1350 and floor["cell"]==30 and
        abs(floor["z"]-853.4)<0.01):
    fail("Saved third-floor native grid geometry or datum differs")

def measured_cell(x,y):
    i=round((x-floor["x0"])/floor["cell"])
    j=round((y-floor["y0"])/floor["cell"])
    if not (0<=i<floor["nx"] and 0<=j<floor["ny"]):
        fail(f"Unmeasured 3F grid at ({x:.2f},{y:.2f})")
    c=floor["cells"][i][j]
    if not (c["free_eye"] and c["surface_delta_cm"] is not None and
            abs(c["surface_delta_cm"])<=12.0):
        fail(f"Blocked or unsupported 3F grid ({i},{j}): {c}")
    return (i,j)

end=route[197]
entry=route[204]
start_xyz=[float(end[k]) for k in ("x_cm","y_cm","z_cm")]
end_xyz=[float(entry[k]) for k in ("x_cm","y_cm","z_cm")]
distance=math.dist(start_xyz,end_xyz)
if distance>15.0:
    fail(f"Last known clear floor point is {distance:.2f}cm from measured C landing")
used=[]
for step in range(max(1,math.ceil(distance/3.0))+1):
    t=step/max(1,math.ceil(distance/3.0))
    x=start_xyz[0]+(end_xyz[0]-start_xyz[0])*t
    y=start_xyz[1]+(end_xyz[1]-start_xyz[1])*t
    ij=measured_cell(x,y)
    if ij not in used:
        used.append(ij)

native=json.loads(STAIR_TRACE.read_text(encoding="utf-8"))
stair=native["stairs"]["south_stair_C"]
if not stair or math.dist(stair[0]["xyz_cm"],end_xyz)>0.05:
    fail("Native south C first tread/landing does not match R05")
if stair[0]["camera_eye_obstacle"] is not None:
    fail("Native stair entrance camera was obstructed")
if stair[0]["support_error_cm"] is None or abs(stair[0]["support_error_cm"])>12:
    fail("Native stair entrance support elevation unverified")

# Exact original route before the erroneous third-floor detour is retained,
# including all bathroom focus/look/pauses and the complete measured stair.
removed=copy.deepcopy(route[198:204])
new_points=copy.deepcopy(route[:198])+copy.deepcopy(route[204:])
assert new_points[:198]==route[:198]
assert new_points[198:]==route[204:]
assert new_points[198]["_stair_source"]=="C_3_to_4"

r06=copy.deepcopy(source)
r06["name"]="Third Fourth Roof Smooth R06 Bathroom Focus"
r06["points"]=new_points
r06["render_requested_at"]=None
r06["validation_hold"]="R06_NATIVE_STAIR_INCLUSIVE_PRIME_TRACE_REQUIRED"
r06["R05_sha256"]=hashlib.sha256(source_bytes).hexdigest()
r06["stair_approach_repair"]="Removed original 0-based indices 198-203; original 197 links directly to original 204 measured south C landing"
OUTPUT.write_text(json.dumps(r06,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

receipt={
    "result":"COPY_ONLY_R06_READY_FOR_PRIME_NATIVE_TRACE",
    "source":str(SOURCE),
    "source_sha256":r06["R05_sha256"],
    "output":str(OUTPUT),
    "original_point_count":len(route),
    "new_point_count":len(new_points),
    "removed_original_zero_based_indices":list(range(198,204)),
    "removed_original_waypoints":removed,
    "preserved_last_floor_point_original_index":197,
    "preserved_stair_entry_original_index":204,
    "new_index_of_stair_entry":198,
    "approach_link_cm":round(distance,3),
    "measured_walkable_grid_cells":used,
    "third_floor_map_support":"free_eye=true and support delta <=12cm",
    "original_other_floor_and_bathroom_focus_points":"PRESERVED_EXACTLY",
    "unreal_call":"NONE",
    "release_hold":"Prime must run native include_stairs collision trace on full R06",
}
RECEIPT.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
print(json.dumps({k:receipt[k] for k in
    ("result","original_point_count","new_point_count",
     "removed_original_zero_based_indices","new_index_of_stair_entry",
     "approach_link_cm","measured_walkable_grid_cells","output")},indent=2))
