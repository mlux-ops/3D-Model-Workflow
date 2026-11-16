"""Annotate original trimless placements with Phase11 room-obstacle geometry.

Only propose midpoint infills along verified, flat, clear routes between two
existing same-room cans at the SAME ceiling height. The runtime Unreal script
must independently confirm the physical ceiling and emitter clearance.
"""
from pathlib import Path
import json,math
import numpy as np
from scipy.ndimage import binary_opening, label, distance_transform_edt

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[4]
PATH=HERE/"trimless_4in_layout_R04.json"
j=json.loads(PATH.read_text(encoding="utf-8"))
maps={}
for f in ("B","1","2","3","4","R"):
    name="L" if f=="B" else f
    m=json.loads((BASE/f"review/phase11/paths/map_{name}.json").read_text(encoding="utf-8"))
    b=np.asarray([[c[0] for c in row] for row in m["cells"]],dtype=np.int32)
    h=np.asarray([[np.nan if c[1] is None else c[1] for c in row] for row in m["cells"]],dtype=float)
    v=(b<0)&np.isfinite(h)&(abs(h)<14.0)
    # 70cm wide opening suppresses narrow doorways/stairs while retaining rooms.
    opened=binary_opening(v,structure=np.ones((7,7),dtype=bool))
    groups,num=label(opened)
    walls=distance_transform_edt(v)*float(m["cell"])
    maps[f]={"m":m,"valid":v,"blocked":b,"rooms":groups,"wall_cm":walls}

def pos(u,f,x,y):
    data=maps[f]
    m=data["m"]
    if "South" in u:
        x=-1508.0-x
    i=int((x-m["x0"])/m["cell"])
    k=int((y-m["y0"])/m["cell"])
    if not (0<=i<m["nx"] and 0<=k<m["ny"]):
        return None
    return i,k

def probe(p):
    xy=p["location_cm"]
    a=pos(p["unit"],p["floor"],xy[0],xy[1])
    if a is None: return {"room_component":None,"setback_cm":None,"boundary_status":"OUT_OF_SURVEY"}
    i,k=a; d=maps[p["floor"]]
    room=int(d["rooms"][i,k])
    return {"room_component":room if room else None,
            "setback_cm":round(float(d["wall_cm"][i,k]),1),
            "boundary_status":"SEGMENTED_ROOM" if room else "HOLD_ROOM_EDGE_OR_FURNITURE"}

for p in j["placements"]:
    p["room_geometry"]=probe(p)
    room=p["room_geometry"]["room_component"]
    peers=[q for q in j["placements"] if q["id"]!=p["id"] and q["floor"]==p["floor"]
           and q["unit"]==p["unit"] and room is not None and probe(q)["room_component"]==room]
    separations=sorted((math.dist(p["location_cm"][:2],q["location_cm"][:2]),q["id"]) for q in peers)
    p["same_room_nearest_cm"]=round(separations[0][0],1) if separations else None
    p["same_room_nearest_fixture_id"]=separations[0][1] if separations else None
    p["spacing_confidence"]="MEASURED_ROOM_CANDIDATE" if room and p["room_geometry"]["setback_cm"]>=55 else "HOLD_ROOM_BOUNDARY"

additions=[]
for u in ("NorthTriplex","SouthTriplex","NorthPenthouse","SouthPenthouse"):
    for f in ("B","1","2","3","4"):
        points=[p for p in j["placements"] if p["unit"]==u and p["floor"]==f
                and p["status"]=="READY_SOURCE_RETROFIT"
                and p["room_geometry"]["room_component"] is not None]
        if not points: continue
        claimed=set()
        for p in points:
            best=None
            for q in points:
                if p["id"]>=q["id"]: continue
                if p["room_geometry"]["room_component"]!=q["room_geometry"]["room_component"]:
                    continue
                if abs(p["location_cm"][2]-q["location_cm"][2])>10:
                    continue
                dist=math.dist(p["location_cm"][:2],q["location_cm"][:2])
                if not 260.0<=dist<=360.0:
                    continue
                x=(p["location_cm"][0]+q["location_cm"][0])/2
                y=(p["location_cm"][1]+q["location_cm"][1])/2
                z=(p["location_cm"][2]+q["location_cm"][2])/2
                center=pos(u,f,x,y)
                if center is None:continue
                data=maps[f]
                i,k=center
                room=data["rooms"][i,k]
                if not room or room!=p["room_geometry"]["room_component"]:
                    continue
                if data["wall_cm"][i,k]<70:
                    continue
                # The entire interpolated path must remain in the same room
                # and maintain at least 55cm setback from eye-level obstacles.
                safe=True
                for t in np.linspace(0,1,25):
                    a=pos(u,f,p["location_cm"][0]*(1-t)+q["location_cm"][0]*t,
                          p["location_cm"][1]*(1-t)+q["location_cm"][1]*t)
                    if a is None or data["rooms"][a]!=room or data["wall_cm"][a]<55:
                        safe=False
                        break
                if not safe:continue
                near_other=min((math.dist([x,y],v["location_cm"][:2])
                      for v in points if v["id"] not in (p["id"],q["id"])),default=9999)
                if near_other<115:continue
                # Both fixture origins must locate a plausible ceiling at same z.
                if (not p["ceiling_actor_hint"] or not q["ceiling_actor_hint"]
                     or p["ceiling_actor_hint"]!=q["ceiling_actor_hint"]):
                    continue
                score=dist+min(near_other,360)*.2
                if best is None or score>best[0]:
                    best=(score,q,dist,x,y,z,round(float(data["wall_cm"][i,k]),1),int(room))
            if best is None: continue
            _,q,dist,x,y,z,setback,room=best
            key=f"{u}_{f}_{round(x/20)}_{round(y/20)}"
            if key in claimed or any(math.dist([x,y],a["location_cm"][:2])<170
                for a in additions if a["unit"]==u and a["floor"]==f):
                continue
            claimed.add(key)
            additions.append({
                "id":f"TRIMLESS_R04_ADD_{len(additions)+1:03d}",
                "unit":u,"floor":f,"zone":p["zone"],
                "status":"RUNTIME_CEILING_CONTACT_REQUIRED",
                "location_cm":[round(x,3),round(y,3),round(z,3)],
                "source_pair_ids":[p["id"],q["id"]],
                "original_pair_spacing_cm":round(dist,1),
                "new_spacing_after_midpoint_cm":round(dist/2,1),
                "phase11_segmented_room_component":room,
                "obstacle_setback_cm":setback,
                "ceiling_actor_hint":p["ceiling_actor_hint"],
                "runtime_ceiling_probe":"REQUIRE_CEILINGS_ACTOR_WITH_HIT_WITHIN_45CM",
                "photometry":{"source":"new_owned_R04_spot_only","lumens":700,
                              "color_temperature_k":3000,"outer_cone_full_angle_degrees":70,
                              "attenuation_radius_cm":500},
            })
j["additions"]=additions
j["spacing_analysis"]={
    "source":"Phase11 10cm floor maps with segmentation of passable space separated by <=70cm access throats and source can fixture centers",
    "warning":"Passable-space connected components are room candidates, not surveyed ceiling reflected plans. Existing fixture locations stay source-authoritative. Source fixture perimeter setbacks are map-obstacle clearances, not a certified ceiling-face offset.",
    "target_center_to_center_cm":[121.92,182.88],
    "existing_source_retrofit_count":len(j["placements"]),
    "candidate_targeted_midpoint_additions":len(additions),
    "addition_policy":"Only two same-room source fixtures 260-360cm apart, same ceiling actor and height, clear unobstructed 70cm setback; runtime Unreal MUST confirm actual ceiling face and existing-light clearance before creating any added can.",
    "other_missing_ceiling_footprints":"HOLD, no speculative whole-floor grid",
    "mirrored_units":"both units have own saved source fixtures and mirrored Phase11 maps; no assumptions of exact east-west reflected cabinetry clearances",
}
PATH.write_text(json.dumps(j,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"fixture_count":len(j["placements"]),"additions":len(additions),
                  "room_candidates":len(set((p["unit"],p["floor"],p["room_geometry"]["room_component"]) for p in j["placements"] if p["room_geometry"]["room_component"])),
                  "candidate_additions":additions[:10]},indent=2))
