"""Phase21 offline-only inventory and furnishing anchor map for 1529 N Wieland.

Reads the actual Phase3 exported actor AABBs, Phase11 NORTH camera/floor
surveys, and saved owner camera paths. Builds conservative *source-furniture*
envelopes and planning keepouts, not invented Revit Room boundaries or a live
UE collision certification. All writes are inside this file's own directory.
"""

from __future__ import annotations

import collections
import csv
import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[2]  # .../docs/unreal/1529_wieland

GROUPS = {
    "NorthTriplex": ("North triplex", ("L", "1", "2")),
    "SouthTriplex": ("South triplex", ("L", "1", "2")),
    "NorthPenthouse": ("North penthouse", ("3", "4", "R")),
    "SouthPenthouse": ("South penthouse", ("3", "4", "R")),
}
FLOORS = {
    "L": ("Lower level and grade", "lower_level", -152.4),
    "1": ("1st floor", "first_floor", 203.2),
    "2": ("2nd floor", "second_floor", 528.3),
    "3": ("3rd floor", "third_floor", 853.4),
    "4": ("4th floor", "fourth_floor", 1178.6),
    "R": ("Roof", "roof_deck", 1524.0),
}
FLOOR_ID = {data[0]: code for code, data in FLOORS.items()}
PARTY_X = -754.38
WALKWAY_HALF_WIDTH_CM = 45.0  # design study reservation; NOT code proof
DOOR_APPROACH_CM = 90.0  # design study reservation; door swing NOT measured
STAIR_APPROACH_CM = 90.0
FIXED_CATEGORIES = {
    "Walls", "Doors", "Railings", "Stairs", "Runs", "Landings",
    "Structural Columns", "Structural Framing", "Supports", "Casework",
    "Plumbing Fixtures", "Specialty Equipment", "Generic Models", "Windows",
}

SOURCE_FILES = {
    "source_phase3_actor_aabbs": "review/phase3/building_groups.csv",
    "source_phase4_actor_aabbs": "interior_levels.csv",
    "floor_plan_datum": "owner_review/paths/plans/manifest.json",
    "north_phase11_occupancy_L": "review/phase11/paths/map_L.json",
    "north_phase11_occupancy_1": "review/phase11/paths/map_1.json",
    "north_phase11_occupancy_2": "review/phase11/paths/map_2.json",
    "north_phase11_occupancy_3": "review/phase11/paths/map_3.json",
    "north_phase11_occupancy_4": "review/phase11/paths/map_4.json",
    "north_phase11_occupancy_R": "review/phase11/paths/map_R.json",
    "north_triplex_owner_path": "owner_review/paths/North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json",
    "south_penthouse_owner_path": "owner_review/paths/South Penthouse R14 Third Fourth Roof Focus Corrected.json",
    "south_triplex_original_lower_owner_path": "owner_review/paths/Basement Tour.json",
    "north_penthouse_phase11_measured_route": "review/phase11/paths/penthouse_route.json",
    "source_stair_north_triplex": "review/phase11/paths/triplex_legs.json",
    "source_stair_north_penthouse": "review/phase11/paths/penthouse_legs.json",
    "owner_2026_11_16_source_evidence": "review/phase20/atlas_integration/evidence_qa/basement_paths_r04/AGENT_HANDOFF_READ_ME.md",
    "source_verified_electrical_half_identity": "review/phase20/atlas_integration/source_rcp_r16/registration_r03/READ_ME_FIRST_R03.md",
}


def relative(path: Path) -> str:
    return path.relative_to(DOCS).as_posix()


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_actors():
    path = DOCS / SOURCE_FILES["source_phase3_actor_aabbs"]
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        data = list(csv.DictReader(stream))
    by_unit = {label: unit for unit, (label, _) in GROUPS.items()}
    actors = []
    for line_no, row in enumerate(data, start=2):
        unit = by_unit.get(row["unit"])
        floor = FLOOR_ID.get(row["floor"])
        if not unit and row["unit"] != "Common to the building":
            continue
        if floor is None:
            continue
        if not all(row[k] for k in ("x_min", "y_min", "z_min", "x_max", "y_max", "z_max")):
            continue
        bounds = [float(row[k]) for k in ("x_min", "y_min", "z_min", "x_max", "y_max", "z_max")]
        if (not all(math.isfinite(x) for x in bounds) or
                bounds[0] > bounds[3] or bounds[1] > bounds[4] or bounds[2] > bounds[5]):
            raise AssertionError(f"Malformed source geometry at building_groups.csv:{line_no}")
        # Some parent actor bounds in other inventories can be huge. Explicit
        # project-furniture positions must remain inside the building survey.
        actors.append({
            "id": row["actor_name"], "revit_id": row["revit_element_id"],
            "name": row["label"], "unit": unit or "Common",
            "floor": floor, "category": row["category"],
            "box": bounds, "source_csv_line": line_no,
        })
    return actors, len(data)


def xy(a):
    b = a["box"] if isinstance(a, dict) else a
    return (b[0], b[1], b[3], b[4])


def rectangle_union(items):
    bb = [xy(item) for item in items]
    return [round(min(b[0] for b in bb), 1), round(min(b[1] for b in bb), 1),
            round(max(b[2] for b in bb), 1), round(max(b[3] for b in bb), 1)]


def rect_distance(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy)


def point_rect_dist(x, y, b):
    return math.hypot(max(b[0]-x, x-b[2], 0), max(b[1]-y, y-b[3], 0))


def orient(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def segment_intersection(a,b,c,d):
    eps = 1e-6
    s1,s2,s3,s4=orient(a,b,c),orient(a,b,d),orient(c,d,a),orient(c,d,b)
    if (s1*s2< -eps and s3*s4 < -eps):
        return True
    return False


def point_segment_dist(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy))) if dx*dx+dy*dy>1e-10 else 0
    return math.hypot(p[0]-(a[0]+t*dx),p[1]-(a[1]+t*dy))


def segment_rect_dist(a,b,r):
    if point_rect_dist(*a,r)==0 or point_rect_dist(*b,r)==0:
        return 0.0
    c=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]
    edges=list(zip(c,c[1:]+c[:1]))
    if any(segment_intersection(a,b,x,y) for x,y in edges):
        return 0.0
    return min(point_segment_dist(p,a,b) for p in c)


def fixture_role(a):
    nm=a["name"].lower()
    if a["category"] == "Furniture":
        if "bed_simpleboxframe" in nm:
            return "bed"
        if "table-night_stand" in nm:
            return "nightstand"
        if "hermanmiller_collection_eamestables" in nm:
            return "indoor_dining_table"
        if "furniture_dsw" in nm:
            return "dining_chair"
        if "outdoordiningtable" in nm:
            return "outdoor_dining_table"
        if any(x in nm for x in ("sofa", "loungechair", "lounge_chair", "zip_seat", "rug-dots")):
            return "seating"
        if "kettal_park_life" in nm:
            return "coffee_table_source"
        return "other_original_furniture"
    if a["category"] == "Plumbing Fixtures":
        if "sink-kitchen" in nm:
            return "fixed_kitchen_sink"
        if "washer" in nm:
            return "fixed_washer"
    return None


def cluster(unit, floor, name, kind, sources, notes):
    if not sources:
        return None
    envelope=rectangle_union(sources)
    return {
        "unit":unit,"floor":floor,"zone":name,"room_use_evidence":kind,
        "anchor_count":len(sources),
        "source_actor_ids":";".join(a["id"] for a in sorted(sources,key=lambda r:r["id"])),
        "source_revit_ids":";".join(a["revit_id"] for a in sorted(sources,key=lambda r:r["id"])),
        "x_min_cm":envelope[0],"y_min_cm":envelope[1],
        "x_max_cm":envelope[2],"y_max_cm":envelope[3],
        "center_x_cm":round((envelope[0]+envelope[2])/2,1),
        "center_y_cm":round((envelope[1]+envelope[3])/2,1),
        "floor_z_cm":FLOORS[floor][2],
        "scope":"EXISTING SOURCE OBJECT GROUP AABB; NOT ROOM FOOTPRINT",
        "source_line_refs":";".join(str(a["source_csv_line"]) for a in sorted(sources,key=lambda r:r["id"])),
        "source_note":notes,
        "validated_room_polygon":"NO", "future_furniture_fit":"HOLD_NATIVE_REMEASURE_AFTER_REMOVAL",
    }


def compile_clusters(actors):
    by_unit_floor=collections.defaultdict(list)
    for row in actors:
        if row["unit"] in GROUPS:
            row["role"] = fixture_role(row)
            by_unit_floor[(row["unit"],row["floor"])].append(row)
    clusters=[]
    for unit, (_, levels) in GROUPS.items():
        for level in levels:
            cur=by_unit_floor[(unit,level)]
            beds=sorted((a for a in cur if a["role"]=="bed"), key=lambda r:(xy(r)[1],xy(r)[0]))
            tables=[a for a in cur if a["role"]=="nightstand"]
            occupied=set()
            for i,bed in enumerate(beds,1):
                center=((xy(bed)[0]+xy(bed)[2])/2,(xy(bed)[1]+xy(bed)[3])/2)
                near=[]
                for table in tables:
                    r=xy(table)
                    if point_rect_dist(*center,r) < 260:
                        near.append((point_rect_dist(*center,r),table))
                near=sorted(near,key=lambda p:p[0])
                selected=[bed]
                for _,table in near:
                    if table["id"] not in occupied and len(selected)<3:
                        selected.append(table)
                        occupied.add(table["id"])
                z=cluster(unit,level,f"Bedroom-{i:02d}","existing_model_bed_and_nearby_nightstand",selected,
                          "Source bed identifies a furnished sleeping location; source room walls, doorway and window clearances require native readback")
                clusters.append(z)
            if level in ("L","1") and "Triplex" in unit:
                seating=[a for a in cur if a["role"]=="seating"]
                if seating:
                    name="LowerFamilyRoom" if level=="L" else "MainLivingRoom"
                    kind="source_sofa_seating_and_rug_group"
                    z=cluster(unit,level,name,kind,seating,
                              "Union of existing upholstered seating/rugs, including original source furniture that owner will remove")
                    clusters.append(z)
                indoor=[a for a in cur if a["role"]=="indoor_dining_table"]
                for n,tbl in enumerate(indoor,1):
                    b=xy(tbl)
                    center=((b[0]+b[2])/2,(b[1]+b[3])/2)
                    near=[a for a in cur if a["role"]=="dining_chair" and point_rect_dist(*center,xy(a))<275]
                    z=cluster(unit,level,f"MainDining-{n:02d}","source_indoor_dining_table_and_chairs",[tbl]+near,
                              "Existing source indoor dining footprint and nearby chair assembly; owner is removing furniture; chair pullback clearance unverified")
                    clusters.append(z)
            outdoor=[a for a in cur if a["role"]=="outdoor_dining_table"]
            for n,tbl in enumerate(outdoor,1):
                b=xy(tbl)
                center=((b[0]+b[2])/2,(b[1]+b[3])/2)
                near=[a for a in cur if a["role"]=="dining_chair" and point_rect_dist(*center,xy(a))<265]
                z=cluster(unit,level,f"OutdoorDining-{n:02d}","source_outdoor_dining_table_and_seating",[tbl]+near,
                          "Outdoor furniture identity is explicit in the source label; verify terrace/deck load, railing and door swing before replacement")
                clusters.append(z)
            for role,name,kind in (("fixed_kitchen_sink","Kitchen","fixed_plumbing_kitchen_sink"),
                                   ("fixed_washer","Laundry","fixed_plumbing_washer")):
                matches=[a for a in cur if a["role"]==role]
                for n,fix in enumerate(matches,1):
                    z=cluster(unit,level,name if len(matches)==1 else f"{name}-{n:02d}",kind,[fix],
                              "FIXED fixture position only, a keepout and room-function anchor; room polygon, appliance/cabinet boundaries and furniture-fit unverified")
                    clusters.append(z)
    return clusters,by_unit_floor


def route_points_for_owners():
    routes=collections.defaultdict(list)
    provenance=[]
    definitions=[
        ("NorthTriplex","north_triplex_owner_path","R14_OWNER_AUTHORED_DIAGNOSTIC",False),
        ("SouthPenthouse","south_penthouse_owner_path","R14_OWNER_AUTHORED_DIAGNOSTIC",False),
        ("SouthTriplex","south_triplex_original_lower_owner_path","ORIGINAL_SOUTH_BASEMENT_ONLY",False),
        ("NorthPenthouse","north_penthouse_phase11_measured_route","PHASE11_NORTH_MEASURED_CAMERA_ROUTE",True),
    ]
    for unit,source_key,provenance_type,xyz_list in definitions:
        src=DOCS/SOURCE_FILES[source_key]
        d=read_json(src)
        count=0
        for index,p in enumerate(d["points"]):
            if xyz_list:
                if not isinstance(p,(list,tuple)) or len(p)<3:
                    continue
                x,y,z=map(float,p[:3])
                near=[(abs(z-zz[2]),fid) for fid,zz in FLOORS.items() if fid in GROUPS[unit][1]]
                distance,floor=min(near)
                if distance>3.0:
                    continue  # stair treads are NOT a room-floor route
            else:
                if not isinstance(p,dict):
                    continue
                plan=p.get("plan")
                floor=next((k for k,data in FLOORS.items() if plan==data[1]),None)
                if floor is None or floor not in GROUPS[unit][1]:
                    continue  # transition stairs are excluded from room clearances
                x,y,z=float(p["x_cm"]),float(p["y_cm"]),float(p["z_cm"])
            if ("North" in unit and x > PARTY_X+2) or ("South" in unit and x < PARTY_X-2):
                raise AssertionError(f"Route point crosses unit party line: {unit} {source_key}:{index}")
            routes[(unit,floor)].append((x,y,z,index,source_key,provenance_type))
            count+=1
        provenance.append({"unit":unit,"source":source_key,"path":relative(src),"sha256":digest(src),
                           "native_body_passage_certified":False,
                           "status":provenance_type,"floor_owner_points":count})
    return routes,provenance


def nearest_source_actor(bbox,actors,category):
    found=[]
    for a in actors:
        if a["category"]!=category:
            continue
        d=rect_distance(bbox,xy(a))
        found.append((d,a))
    if not found:
        return None,None
    best=min(found,key=lambda item:item[0])
    return round(best[0],1),best[1]["id"]


def route_distance(bbox,points):
    if not points:
        return None
    # Do not join separate original route fragments across floors or nonadjacent
    # indices. A large jump between holds is not a verified corridor edge.
    best=min(point_rect_dist(p[0],p[1],bbox) for p in points)
    for a,b in zip(points,points[1:]):
        if b[3]==a[3]+1 and math.hypot(b[0]-a[0],b[1]-a[1])<=200.0:
            best=min(best,segment_rect_dist(a[:2],b[:2],bbox))
    return round(best,1)


def floor_mask_survey(clusters):
    masks={}
    for floor in FLOORS:
        path=DOCS/SOURCE_FILES[f"north_phase11_occupancy_{floor}"]
        data=read_json(path)
        if data["floor"]!=floor or data["nx"]!=69 or data["ny"]!=286 or data["cell"]!=10:
            raise AssertionError(f"Original Phase11 map grid changed: {path}")
        masks[floor]=data
    for zone in clusters:
        if not zone["unit"].startswith("North"):
            zone["phase11_10cm_source_grid"]="NO_SOUTH_GRID; MUST_GET_NATIVE_SOUTH_SURVEY"
            continue
        m=masks[zone["floor"]]
        bx=[zone[k] for k in ("x_min_cm","y_min_cm","x_max_cm","y_max_cm")]
        i0=max(0,int(math.floor((bx[0]-m["x0"])/10)))
        i1=min(m["nx"]-1,int(math.floor((bx[2]-m["x0"])/10)))
        j0=max(0,int(math.floor((bx[1]-m["y0"])/10)))
        j1=min(m["ny"]-1,int(math.floor((bx[3]-m["y0"])/10)))
        pass_cells,fixture_obstruction,other_obstruction,not_supported=0,0,0,0
        if i0<=i1 and j0<=j1:
            for i in range(i0,i1+1):
                for j in range(j0,j1+1):
                    blk,dz=m["cells"][i][j]
                    supported=dz is not None and abs(float(dz))<=6
                    if blk<0 and supported:
                        pass_cells+=1
                    elif blk>=0 and ("Furniture" in m["labels"][blk]):
                        fixture_obstruction+=1
                    elif blk>=0:
                        other_obstruction+=1
                    else:
                        not_supported+=1
        zone["phase11_10cm_source_grid"]=(
            f"NORTH_ONLY: free_supported={pass_cells}; blocked_by_existing_furniture={fixture_obstruction}; "
            f"blocked_other={other_obstruction}; unsupported_or_offfloor={not_supported}; "
            "ray_z=source_finished_floor+100..170_cm; NOT_POST_REMOVAL_VALIDATION"
        )
    return masks


def quote_zone(actor,kind):
    role=actor.get("role") or fixture_role(actor)
    return {
        "unit":actor["unit"],"floor":actor["floor"],"actor_id":actor["id"],
        "source_revit_id":actor["revit_id"],"source_category":actor["category"],
        "anchor_type":role or kind,"source_name":actor["name"],
        "x_min_cm":actor["box"][0],"y_min_cm":actor["box"][1],"z_min_cm":actor["box"][2],
        "x_max_cm":actor["box"][3],"y_max_cm":actor["box"][4],"z_max_cm":actor["box"][5],
        "source_csv_line":actor["source_csv_line"],
        "provenance":"phase3/building_groups.csv SOURCE AABB; exact actor world bounds; room assignment by source type",
    }


def write_csv(path:Path, rows:list[dict], columns:list[str]):
    if not str(path.resolve()).startswith(str(HERE.resolve())):
        raise AssertionError("Output path escaped unique Phase21 folder")
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=columns,extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path:Path,obj):
    if not str(path.resolve()).startswith(str(HERE.resolve())):
        raise AssertionError("Output path escaped unique Phase21 folder")
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def draw_floor_png(floor,actors,clusters,routes):
    """Architectural source-AABB map, without invented room polygons."""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return "PIL_MISSING; skipped optional preview"
    w,h=1175,690
    image=Image.new("RGB",(w,h),(250,250,247))
    draw=ImageDraw.Draw(image)
    xlo,xhi=-1445.0,-70.0
    ylo,yhi=-3130.0,-280.0
    sc=min((h-100)/(xhi-xlo),(w-70)/(yhi-ylo))
    def proj(x,y):
        return (int(35+(yhi-y)*sc),int(50+(x-xlo)*sc))
    def rect(b):
        a=proj(b[0],b[1]);c=proj(b[2],b[3]);return (min(a[0],c[0]),min(a[1],c[1]),max(a[0],c[0]),max(a[1],c[1]))
    draw.text((25,12),f"1529 N WIELAND / PHASE21 / SOURCE AABBs / FLOOR {floor} / z={FLOORS[floor][2]} cm",fill=(33,33,33))
    draw.text((40,36),"more negative X = North (top); Y increases to left; observed actor bounds only",fill=(80,80,80))
    draw.line([proj(PARTY_X,ylo),proj(PARTY_X,yhi)],fill=(125,82,70),width=2)
    # Draw walls, landings, and then door AABBs from actual 1529 Phase3 source.
    for a in actors:
        if a["floor"]!=floor or a["unit"] not in GROUPS:
            continue
        if a["category"] == "Walls":
            draw.rectangle(rect(xy(a)),fill=(88,91,94),outline=(60,60,60),width=1)
        elif a["category"] in ("Stairs","Runs","Landings"):
            draw.rectangle(rect(xy(a)),outline=(85,99,105),width=2)
    for a in actors:
        if a["floor"]==floor and a["unit"] in GROUPS and a["category"]=="Doors":
            draw.rectangle(rect(xy(a)),outline=(199,66,67),width=2)
    for unit in GROUPS:
        pts=routes.get((unit,floor),[])
        for a,b in zip(pts,pts[1:]):
            if b[3]==a[3]+1 and math.hypot(b[0]-a[0],b[1]-a[1])<=200:
                draw.line([proj(a[0],a[1]),proj(b[0],b[1])],fill=(32,117,147),width=2)
    zone_cols={"Bedroom":(65,127,184),"Living":(45,152,85),"Family":(45,152,85),
               "Kitchen":(157,94,172),"Dining":(191,139,38),"Outdoor":(186,104,46),"Laundry":(143,89,161)}
    for zone in clusters:
        if zone["floor"]!=floor:
            continue
        b=[zone[k] for k in ("x_min_cm","y_min_cm","x_max_cm","y_max_cm")]
        color=next((c for key,c in zone_cols.items() if key in zone["zone"]),(120,120,120))
        bb=rect(b)
        draw.rectangle(bb,outline=color,width=3)
        label=("N" if zone["unit"].startswith("North") else "S")+":"+zone["zone"]
        draw.text((bb[0]+3,bb[1]+2),label,fill=color,stroke_width=1,stroke_fill=(255,255,255))
    draw.text((35,h-25),"Grey=source wall boxes  Red=source doors  Blue=authored centerline  Outlines=source furniture/fixture envelopes",fill=(43,43,43))
    dest=HERE / f"PHASE21_ACTUAL_ACTOR_MAP_FLOOR_{floor}.png"
    image.save(dest)
    return dest.name


def main():
    for key,path in SOURCE_FILES.items():
        if not (DOCS/path).is_file():
            raise FileNotFoundError(f"Required source input unavailable {key} {path}")
    actors,source_row_count=read_actors()
    clusters,by_floor=compile_clusters(actors)
    routes,route_sources=route_points_for_owners()
    masks=floor_mask_survey(clusters)
    inventory=[]
    obstacle_rows=[]
    anchor_rows=[]
    for unit,(_,levels) in GROUPS.items():
        for floor in levels:
            source=by_floor[(unit,floor)]
            classified=collections.Counter(a["category"] for a in source)
            # This is only the rectangle of the exported objects on that floor.
            if not source:
                raise RuntimeError(f"Missing actual modeled unit floor {unit} {floor}")
            cover=rectangle_union(source)
            inventory.append({
                "unit":unit,"floor":floor,"floor_z_cm":FLOORS[floor][2],
                "source_actors":len(source),"walls":classified["Walls"],"doors":classified["Doors"],
                "furniture_to_remove":classified["Furniture"],
                "casework":classified["Casework"],"plumbing":classified["Plumbing Fixtures"],
                "source_actor_x_min_cm":cover[0],"source_actor_y_min_cm":cover[1],
                "source_actor_x_max_cm":cover[2],"source_actor_y_max_cm":cover[3],
                "coverage":"source-owner actor AABB extents, NOT a floor/room footprint polygon",
                "room_polygon_status":"MISSING_REVIT_ROOM_BOUNDARIES",
                "route_source_status":";".join(sorted(set(p[5] for p in routes.get((unit,floor),[])))) or "NO_OWNER_SOURCE_ROUTE",
                "phase11_grid":"NORTH_GRID_NATIVE_RAY" if unit.startswith("North") and floor in masks else "NO_VERIFIED_SOUTH_GRID",
            })
            for a in source:
                if a["category"] in FIXED_CATEGORIES:
                    obstacle_rows.append(quote_zone(a,"fixed_source_keepout"))
                if a.get("role"):
                    anchor_rows.append(quote_zone(a,"measured_source_furniture_or_fixture"))
    if len(inventory)!=12:
        raise AssertionError("Expected exact four units with 12 unit/floor relationships")
    for zone in clusters:
        group=by_floor[(zone["unit"],zone["floor"])]
        bb=[zone[k] for k in ("x_min_cm","y_min_cm","x_max_cm","y_max_cm")]
        route_cm=route_distance(bb,routes.get((zone["unit"],zone["floor"]),[]))
        door,door_id=nearest_source_actor(bb,group,"Doors")
        stairs=[]
        for c in ("Stairs","Runs","Landings"):
            dist,actor_id=nearest_source_actor(bb,group,c)
            if dist is not None:
                stairs.append((dist,actor_id))
        stair_dist,stair_id=min(stairs,key=lambda r:r[0]) if stairs else (None,None)
        fixed_w,wall_id=nearest_source_actor(bb,group,"Walls")
        zone.update({
            "nearest_source_wall_aabb_cm":fixed_w,"nearest_source_wall_actor":wall_id,
            "nearest_source_door_aabb_cm":door,"nearest_source_door_actor":door_id,
            "nearest_source_stair_aabb_cm":stair_dist,"nearest_source_stair_actor":stair_id,
            "min_source_route_centerline_to_source_envelope_cm":route_cm,
            "90cm_door_approach_reservation_conflict":"YES" if door is not None and door<DOOR_APPROACH_CM else "NO_KNOWN_DOOR_AABB_CONFLICT" if door is not None else "NO_SOURCE_DOOR_BOUNDS",
            "90cm_stair_approach_reservation_conflict":"YES" if stair_dist is not None and stair_dist<STAIR_APPROACH_CM else "NO_KNOWN_STAIR_AABB_CONFLICT" if stair_dist is not None else "NO_SOURCE_STAIR_BOUNDS",
            "90cm_walkway_corridor_reservation_conflict":"YES" if route_cm is not None and route_cm<WALKWAY_HALF_WIDTH_CM else "NO_KNOWN_AUTHOR_PATH_CONFLICT" if route_cm is not None else "NO_SOURCE_OWNER_ROUTE",
            "clearance_interpretation":"2D SOURCE AABB APPROXIMATION ONLY; no door-swing swept arc, no furniture removal readback or permit clearance certification",
        })
    route_rows=[]
    for (unit,floor),points in sorted(routes.items()):
        for x,y,z,i,key,provenance in points:
            route_rows.append({"unit":unit,"floor":floor,"source_point_index":i,
                               "x_cm":x,"y_cm":y,"eye_z_cm":z,"source":SOURCE_FILES[key],
                               "status":provenance,
                               "planning_reserved_radius_cm":WALKWAY_HALF_WIDTH_CM,
                               "swept_body_native_clearance":"NOT_CERTIFIED"})
    write_csv(HERE/"UNIT_FLOOR_MODEL_INVENTORY.csv",inventory,list(inventory[0]))
    write_csv(HERE/"EXISTING_ROOM_EVIDENCE_ANCHORS.csv",anchor_rows,list(anchor_rows[0]))
    write_csv(HERE/"SOURCE_FIXED_OBSTACLE_AABBS.csv",obstacle_rows,list(obstacle_rows[0]))
    write_csv(HERE/"ROOM_PLACEMENT_ENVELOPE_REGISTER.csv",clusters,list(clusters[0]))
    write_csv(HERE/"SOURCE_ROUTE_CENTERLINES.csv",route_rows,list(route_rows[0]))
    art_files=[draw_floor_png(level,actors,clusters,routes) for level in FLOORS]
    manifest={
        "schema":"phase21.1529.room_source_map.offline.v1",
        "disposition":"SOURCE_UNIT_AND_FURNITURE_ANCHOR_MAP_PASS__ROOM_POLYGONS_AND_NATIVE_CLEARANCE_HOLD",
        "source_project":"1529 N Wieland Phase3/Phase4 Revit-derived 3D export (source cloud model title 25-006 1527 N Wieland)",
        "world_units":"centimetres; original UE/source coordinates", "world_origin":"model native UE world, unchanged",
        "party_wall_source_x_cm":PARTY_X,
        "note_on_mirroring":"ZERO mirror formulas or mirrored geometry used in Phase21 outputs; all actor XY/XYZ read directly from named Phase3 source actor row",
        "unit_labels":"NorthTriplex, SouthTriplex, NorthPenthouse, SouthPenthouse are original Phase4 model ownership labels, not verified cadastral condominium numbers",
        "B_Triplex_owner_reference":"Owner identifies the previously filmed triplex living/kitchen as the furniture reference; filmed current R14 unit is NorthTriplex. Official B1-to-NorthTriplex permit crosswalk unavailable; label this association provisional, not verified unit title.",
        "issued_E11_unit_crosswalk":"B2:32 explicitly NorthPenthouse; A2:32 explicitly SouthPenthouse. No certified A1/B1 mapping found in these geometry inventories.",
        "source_inventory_rows":source_row_count,
        "source_geom_rows_retained":len(actors),
        "source_unit_model_floor_records":len(inventory),
        "source_room_evidence_clusters":len(clusters),
        "source_bed_anchors":sum(1 for a in anchor_rows if a["anchor_type"]=="bed"),
        "source_kitchen_sinks":sum(1 for a in anchor_rows if a["anchor_type"]=="fixed_kitchen_sink"),
        "source_washers":sum(1 for a in anchor_rows if a["anchor_type"]=="fixed_washer"),
        "source_route_centerline_points":len(route_rows),
        "fixed_source_obstacle_boxes":len(obstacle_rows),
        "native_floor_height_z_cm":{floor:record[2] for floor,record in FLOORS.items()},
        "planning_reservations_cm":{"route_centerline_side_each":WALKWAY_HALF_WIDTH_CM,
                                    "door_approach_near_AABB":DOOR_APPROACH_CM,
                                    "stair_landing_near_AABB":STAIR_APPROACH_CM},
        "planning_reservation_disclaimer":"Design study minimum buffers, not Chicago Building Code dimensions, egress certification or furnished-fit clearance",
        "sources":{key:{"path":p,"sha256":digest(DOCS/p)} for key,p in SOURCE_FILES.items()},
        "route_sources":route_sources,
        "source_unit_floor_counts":inventory,
        "native_only_holds":[
            "No Revit Rooms/Areas/Spaces polygons or exact room names in Phase3 actor category inventory",
            "Phase11 x=-1430..-740 occupancy grids are ONLY surveyed for North geometry; no independently measured South occupancy grids; no reflection accepted",
            "Source floor slab actors are Common to building and span unit halves; their axis-aligned boxes include possible penetrations and are not exact positive floor support",
            "Original source furniture is slated for removal; ray-blocked Phase11 cells and existing furniture envelopes are not certified open after removal",
            "Source route camera centerline is not a person-sized swept-body clearance and not necessarily the shortest egress path",
            "Imported door AABBs do not establish actual leaf swing, clear opening or full circulation clearance",
            "Third/fourth/roof rooms other than source beds/kitchen/terrace have unlocated use and polygon, including penthouse indoor living/dining",
            "Potential native mesh export mismatches and combined wall boxes require prime remeasurement before setting final furniture Z/rotation/clearances",
        ],
        "image_files":art_files,
        "editor_calls":0,"source_model_changes":0,"source_route_changes":0,
    }
    write_json(HERE/"PHASE21_SOURCE_MANIFEST.json",manifest)
    # Keep a compact, complete source audit for prime without dumping all rows.
    print(json.dumps({
        "status":manifest["disposition"],
        "units":list(GROUPS), "unit_floor_records":len(inventory),
        "source_bed_anchors":manifest["source_bed_anchors"],
        "room_evidence_clusters":len(clusters),"fixed_obstacle_AABBs":len(obstacle_rows),
        "route_points":len(route_rows),"previews":art_files,
        "room_zone_counts":dict(collections.Counter((c["unit"]+"/"+c["floor"]) for c in clusters))
    },indent=2))


if __name__=="__main__":
    main()
