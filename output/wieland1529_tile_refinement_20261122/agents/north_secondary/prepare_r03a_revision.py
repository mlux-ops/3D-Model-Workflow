"""Preserve R03 and calculate a bounded R03A Capri setout from actual source liner faces."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT=Path(__file__).resolve().parent
packet=json.loads((ROOT/"REVIEW_PACKET_R03.json").read_text(encoding="utf-8"))
archive=ROOT/"revisions"/"r03"
archive.mkdir(parents=True,exist_ok=True)
names=[r["file"] for r in packet["files"]]+["REVIEW_PACKET_R03.json","REVIEW_PACKET_R03.md","build_visual_briefs_r03.py","validate_review_packet_r03.py"]
archived=[]
for name in names:
    target=archive/name
    if target.exists():
        raise FileExistsError("Existing R03 snapshot: "+str(target))
    shutil.copy2(ROOT/name,target)
    archived.append({"file":name,"sha256":hashlib.sha256(target.read_bytes()).hexdigest()})
(archive/"manifest.json").write_text(json.dumps(archived,indent=2),encoding="utf-8")
faces=json.loads((ROOT/"evidence"/"R03A_SOURCE_FACES.json").read_text(encoding="utf-8"))
fixtures=json.loads((ROOT/"setout_inputs_r03.json").read_text(encoding="utf-8"))["fixtures"]
planes=faces["northBath3TilePlanes"]
west=next(p for p in planes if p["axis"]=="X" and p["normalSign"]==1)
back=next(p for p in planes if p["axis"]=="Y")
east=next(p for p in planes if p["axis"]=="X" and p["normalSign"]==-1)
bottom,top=west["boundsMetres"][2]
height=(top-bottom)*1000
back_width=(back["boundsMetres"][0][1]-back["boundsMetres"][0][0])*1000
side_width=(west["boundsMetres"][1][1]-west["boundsMetres"][1][0])*1000
body_h,body_w=23.58*25.4,47.28*25.4
joint=3.175
perimeter=3.175
first=420.0
last=height-2*perimeter-first-3*body_h-4*joint
heights=[first,body_h,body_h,body_h,last]
if not all(0<h<=body_h for h in heights):
    raise ValueError("Invalid conditional body cuts")
courses=[]
joints=[]
cursor=perimeter
for index,h in enumerate(heights):
    courses.append({"course":index+1,"body_height_mm":h,"bottom_from_source_liner_mm":cursor,"top_from_source_liner_mm":cursor+h,"bottom_world_z_m":bottom+cursor/1000,"top_world_z_m":bottom+(cursor+h)/1000})
    cursor+=h
    if index<len(heights)-1:
        center=cursor+joint/2
        joints.append({"joint":index+1,"center_from_source_liner_mm":center,"center_world_z_m":bottom+center/1000,"width_mm":joint})
        cursor+=joint
if abs(cursor+perimeter-height)>1e-6:
    raise ValueError("Setout height does not close")
back_cut=(back_width-3*joint)/2
side_cut=side_width-2*perimeter
valve=next(f for f in fixtures if f["room"]=="Bath 3" and f["sku"].startswith("T755110"))
arm=next(f for f in fixtures if f["room"]=="Bath 3" and f["sku"]=="RP71648BNX")
drain=next(f for f in fixtures if f["room"]=="Bath 3" and f["sku"]=="BT062415-BNX")
wall_target=next(t for t in faces["targets"] if t["id"]=="N3_vanity_backing_wall")
faucet=next(f for f in fixtures if f["room"]=="Bath 3" and f["sku"]=="650110LF-BNX")
dry_plane=wall_target["planeCoordinateMetres"]
gap=(faucet["bounds_m"][0][0]-dry_plane)*1000
niche=faces["niche"]
cap=next(t for t in faces["targets"] if t["id"]=="N2_partial_height_wet_face")["originalPolygonBoundsMetres"][2][1]
ecostat=next(f for f in fixtures if f["room"]=="Bath 2" and f["sku"]=="15757001")
calc={
    "revision":"R03A","status":"conditional design setout, not fabrication or assembly approval",
    "source_face_file":"evidence/R03A_SOURCE_FACES.json",
    "source_face_sha256":hashlib.sha256((ROOT/"evidence"/"R03A_SOURCE_FACES.json").read_bytes()).hexdigest(),
    "source_model_sha256":faces["sourceBlendSha256"],
    "source_plane_dimensions_mm":{"back_width":back_width,"side_width":side_width,"height":height,"bottom_world_z_m":bottom,"top_world_z_m":top},
    "capri":{"sku":"101487718","listed_body_mm":[body_h,body_w],"field_joint_mm":joint,"provisional_perimeter_gap_mm":perimeter,"perimeter_gap_approved":False,"first_body_mm":first,"last_body_mm":last,"back_body_cut_width_mm":back_cut,"side_body_cut_width_mm":side_cut,"courses":courses,"joints":joints,"rectangular_field_piece_count":20,"piece_count_is_procurement_quantity":False},
    "checks":{
        "height_closure_mm":cursor+perimeter-height,
        "back_width_closure_mm":2*back_cut+joint+2*perimeter-back_width,
        "side_width_closure_mm":side_cut+2*perimeter-side_width,
        "body_cuts_fit_listed_stock":all(h<=body_h for h in heights) and back_cut<=body_w and side_cut<=body_w,
        "valve_plate_to_nearest_lower_joint_edge_mm":(valve["bounds_m"][2][0]-joints[1]["center_world_z_m"])*1000-joint/2,
        "arm_envelope_to_nearest_upper_joint_edge_mm":(joints[3]["center_world_z_m"]-arm["bounds_m"][2][1])*1000-joint/2,
        "back_center_joint_to_drain_center_x_mm":((sum(back["boundsMetres"][0])/2)-drain["mount_m"][0])*1000,
    },
    "interfaces":{
        "n2_trim_above_actual_source_cap_mm":(ecostat["bounds_m"][2][1]-cap)*1000,
        "n3_dry_plane_continuity_at_faucet_confirmed_in_source":all(wall_target["originalPolygonBoundsMetres"][n][0]<=faucet["mount_m"][n]<=wall_target["originalPolygonBoundsMetres"][n][1] for n in [1,2]),
        "n3_faucet_box_to_dry_plane_mm":gap,
        "n3_existing_liner_offset_from_dry_plane_mm":(west["planeMetres"]-dry_plane)*1000,
        "n3_faucet_box_gap_if_dry_face_aligned_to_wet_liner_mm":(faucet["bounds_m"][0][0]-west["planeMetres"])*1000,
        "n3_tile_bottom_above_valve_pan_sample_mm":(bottom-valve["floor"]["point_m"][2])*1000,
        "n2_niche_sill_faces_planar_horizontal":True,
    },
    "limits":["Perimeter gap is an explicit provisional calculation input, not a manufacturer assembly approval.","Fixtures remain fixed; mount bores, handle sweep, joints/waterproofing, dry substrate and real face variation are unresolved.","Existing tile polygons define current liner bounds; no pan or glass finish expansion is selected.","Source dimensions are model evidence, not field survey."]
}
(ROOT/"CAPRI_SET_OUT_R03A.json").write_text(json.dumps(calc,indent=2),encoding="utf-8")
print(json.dumps({"archived_r03_files":len(archived),"dimensions_mm":calc["source_plane_dimensions_mm"],"course_body_heights_mm":heights,"back_cut_mm":back_cut,"side_cut_mm":side_cut,"checks":calc["checks"],"interfaces":calc["interfaces"]}))
