"""Produce two non-destructive, eased, multi-floor walkthrough copies.

Owner floor paths are read-only inputs. The two named outputs are new assets,
so prior MP4s and owner camera JSONs remain intact. Stair and lift cues
are carried as explicit segment types for the existing Unreal path planner.
"""
import copy
import datetime
import hashlib
import json
from pathlib import Path

import wieland_paths as wp

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/"owner_review/paths"
OUT=ROOT/"owner_review/paths"
RECEIPT=ROOT/"delivery/connected_routes_build_R01.json"
NAME_A="Basement First Second Smooth R01"
NAME_B="Third Fourth Roof Smooth R01"

def read(name):
    path=SRC/(name+".json")
    original=path.read_bytes()
    data=json.loads(original.decode("utf-8"))
    return [copy.deepcopy(x) for x in data["points"]], hashlib.sha256(original).hexdigest()

def point(x,y,z,segment="walk",pause=0.0,plan="transition"):
    return {"plan":plan,"x_cm":float(x),"y_cm":float(y),"z_cm":float(z),
            "segment":segment,"pause_s":float(pause),"look":{"mode":"forward"}}

def remove_shower_loop(points):
    # Second Floor original points 30–46 loop *inside* one physical shower.
    # Retain the approach/exit and one outside vantage with a targeted look.
    lead=points[:29]
    tail=points[46:]
    safety=point(-1300,-2455,688,plan="second_floor")
    safety["pause_s"]=0.6
    safety["look"]={"mode":"target","x_cm":-1300.5,"y_cm":-2297.4,"z_cm":735.0}
    return lead+[safety]+tail

def reroute_fourth_glass(points):
    # Fourth Floor source segments 66–67 clip the actual 181x40cm shower glass.
    # Keep original sequence to point 63 and resume from point 70; skirt its
    # western edge at greater than 60cm distance, preserving room destination.
    lead=points[:63]
    tail=points[69:]
    bypass=[point(-390,-1125,1339,plan="fourth_floor"),
            point(-395,-1220,1339,plan="fourth_floor"),
            point(-350,-1330,1339,plan="fourth_floor"),
            point(-270,-1330,1339,plan="fourth_floor")]
    return lead+bypass+tail

def stitch(lower,upper,stairs):
    if lower:
        lower[-1]["segment"]="stair"
        lower[-1]["pause_s"]=0.0
    for j,q in enumerate(stairs):
        q["segment"]="stair"
    # The landing begins the next floor's existing exact-camera path.
    return lower+stairs+upper

def write(name,parts,records):
    obj={"name":name,"version":2,"speed_m_per_s":1.2,"fps":30,
         "resolution":[1920,1080],"quality":"realtime",
         "look_ahead_cm":175.0,"look_tau_s":1.05,
         "render_requested_at":datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
         "points":parts}
    path=OUT/(name+".json")
    if path.exists():
        raise RuntimeError("Preserve previous route; increment revision before overwriting: "+str(path))
    data=json.dumps(obj,indent=2,ensure_ascii=False)+"\n"
    path.write_text(data,encoding="utf-8")
    planned=wp.load(str(path))
    frames,summary=wp.plan(planned)
    records.append({"name":name,"path":str(path),"sha256":wp.checksum(str(path)),
                    "points":len(parts),"frames":summary["frames"],
                    "seconds":summary["seconds"],"walk_length_m":summary["length_m"],
                    "max_turn_deg_per_frame":summary["max_turn_deg_per_frame"]})

def main():
    records=[]
    p0,h0=read("Basement Tour")
    p1,h1=read("First Floor")
    p2,h2=read("Second Floor")
    p3,h3=read("Third Floor")
    p4,h4=read("Fourth Floor")
    p5,h5=read("Roof Deck")
    # Basement-to-first: short entry-to-landing traverse followed by a stair
    # transition following the north stair shaft. The route is subsequently
    # checked by the live Unreal line-trace collision validator.
    a=stitch(p0,p1,[
        point(-835,-1970,105),
        point(-885,-2010,210),
        point(-860,-1890,308)])
    # First-to-second: staged stair rises around north interior stringer.
    a=stitch(a,remove_shower_loop(p2),[
        point(-947,-1390,450),
        point(-950,-1315,550),
        point(-850,-1290,625)])
    # Third-to-fourth at modeled southern stairwell by the two near-coincident
    # floor endpoints, preserving the original room walkthroughs.
    b=stitch(p3,reroute_fourth_glass(p4),[
        point(-640,-755,1125),
        point(-690,-725,1230),
        point(-695,-855,1300)])
    # Fourth-to-roof via the 90-degree south penthouse stair assembly
    # at (-306,-1050), rather than a vertical teleporter cut.
    b=stitch(b,p5,[
        point(-340,-1070,1435),
        point(-390,-1180,1530),
        point(-265,-1200,1625)])
    write(NAME_A,a,records)
    write(NAME_B,b,records)
    RECEIPT.parent.mkdir(parents=True,exist_ok=True)
    RECEIPT.write_text(json.dumps({"source_sha256":dict(zip(
       ("Basement Tour","First Floor","Second Floor","Third Floor","Fourth Floor","Roof Deck"),
       (h0,h1,h2,h3,h4,h5))),"generated":records,
       "smoothing":{"look_ahead_cm":175,"look_tau_s":1.05},
       "notes":"Original files preserved; two shower detours and four physical-stair transitions. Native collision clearance pending."},indent=2),
       encoding="utf-8")
    print(json.dumps(records,indent=2))

if __name__=="__main__":
    main()
