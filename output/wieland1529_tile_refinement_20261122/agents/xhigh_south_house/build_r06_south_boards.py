#!/usr/bin/env python3
"""Read-only 1529 N Wieland South R06 source boards and joint receipts.

Reads immutable gallery JPEGs and saved native/author receipt JSON. Writes only
R06-prefixed files in the worker-17 assigned folder. No Blender, Revit, or
Smartsheet access; no manufacturer-full-face or material-mapping inference.
"""
from pathlib import Path
import hashlib
import json
from statistics import median
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
AGENTS = HERE.parent
OUTPUT = HERE.parents[2]
ARCHIVE = OUTPUT / "wieland_bathroom_continuation_20261122/native/delivery/review"
SOURCE = OUTPUT / "wieland1529_tile_refinement_20261122"
NATIVE = AGENTS / "visualization/evidence/interfaces_r01/South-interface-probe.json"
MASK4 = AGENTS / "south_bath4/evidence/mask_layout_study.json"
POWDER = AGENTS / "powder_rooms/ELEVATION_BASIS.json"
R05_FROZEN = [
    "R05_SOUTH_BATH3_COMPOSITION_DETAIL.md",
    "R05_SOUTH_BATH3_VERTICAL_RHYTHM.png",
    "R05_SOUTH_BATH3_VERTICAL_RHYTHM.svg",
    "R05_SOURCE_GEOMETRY_AND_COURSE_RECEIPT.json",
]

VIEWS = {
    "south2_shower": ARCHIVE / "renders/South/South-Bath-2-shower.jpg",
    "south2_vanity_original": ARCHIVE / "renders/South/South-Bath-2-vanity.jpg",
    "south2_vanity_r02": ARCHIVE / "renders-r02/South/South-Bath-2-vanity.jpg",
    "south4_shower": ARCHIVE / "renders/South/South-Bath-4-shower.jpg",
    "south4_vanity": ARCHIVE / "renders/South/South-Bath-4-vanity.jpg",
    "south4_faucet": ARCHIVE / "renders/South/South-Bath-4-faucet-detail.jpg",
    "powder_vanity": ARCHIVE / "renders/South/South-Powder-vanity.jpg",
    "powder_faucet": ARCHIVE / "renders/South/South-Powder-faucet-detail.jpg",
}
PRODUCTS = {
    "dust_blue": AGENTS / "south_secondary/evidence/milestone-dust-blue-face04.jpg",
    "sand_wall": AGENTS / "south_secondary/evidence/milestone-sand-face03.jpg",
    "jasper_reference_only": AGENTS / "south_secondary/evidence/milestone-jasper-face04.jpg",
    "clay_square_swatch": AGENTS / "visualization/source_candidates/r01/originals/elm_cortar_clay_square.jpg",
    "bone_ribbed_reference_only": AGENTS / "south_bath4/evidence/cuit_official_archive_r01/pz-living-ceramics-cuit-wall-bone-ribbed-00-hr.png",
    "caliza_catalog_canvas": AGENTS / "visualization/source_candidates/r01/originals/porcelanosa_caliza_100280172.jpg",
    "bone_reed_reference_only": AGENTS / "powder_rooms/references/elm_cortar_bone_reed.jpg",
}
for p in [NATIVE, MASK4, POWDER, *VIEWS.values(), *PRODUCTS.values()]:
    assert p.is_file(), str(p)

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

frozen_start = {k:sha(HERE/k) for k in R05_FROZEN}
native=json.loads(NATIVE.read_text(encoding="utf8"))
mask4=json.loads(MASK4.read_text(encoding="utf8"))
powder=json.loads(POWDER.read_text(encoding="utf8"))
assert native["status"] == "READ_ONLY_INTERFACE_PROBE_PASS"
assert native["unit"]=="South"
source_sha=native["sourceSha256"]
assert source_sha=="fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864"
rooms={r["name"]:r for r in native["rooms"]}
ass=lambda name:[a for a in native["fixtureAssemblies"] if a["room"]==name]
def assembly_part(room_name, code):
    entries=[(a["name"],p["object"],p["worldBounds"]) for a in ass(room_name) for p in a["parts"] if code in p["object"]]
    assert len(entries)==1,(room_name,code,len(entries))
    return entries[0]

# R06 S2: source-mask module screen, never a measured installed width.
s2=rooms["Bath 2"]
s2_floor=median(p["floorOrShowerHost"]["point"][2] for p in s2["verticalClosureSamples"] if p.get("floorOrShowerHost"))
s2_ceil=median(p["overheadArchitecture"]["point"][2] for p in s2["verticalClosureSamples"] if p.get("overheadArchitecture"))
s2_tub=next(o for o in s2["fixedObjects"] if "Bath-Alcove" in o["object"])
s2_tub_top=s2_tub["worldBounds"][2][1]
s2_vanity=next(o for o in s2["fixedObjects"] if "Countertop" in o["object"])
s2_thermo=assembly_part("Bath 2","15757701 | Circular escutcheon")
s2_diverter=assembly_part("Bath 2","04232700 | Circular escutcheon")
s2_arm=assembly_part("Bath 2","04186703 | Round wall flange")
s2_shelf=assembly_part("Bath 2","500 mm wall holder and shelf")
s2_g=3.175
s2_short=609.6
s2_long=1219.2
s2_span_mm=(s2_ceil-s2_tub_top)*1000
# Balance the gap under the thermostat with the gap over the shower arm.
# Both are 1D AABB checks, not verified installation fixture separations.
s2_joint_first=(s2_thermo[2][2][0]+s2_arm[2][2][1]-2*(s2_short+s2_g)/1000)/2
s2_joints=[s2_joint_first+i*(s2_short+s2_g)/1000 for i in range(3)]
s2_bottom_cut=(s2_joint_first-s2_tub_top)*1000-s2_g/2
s2_top_cut=s2_span_mm -s2_bottom_cut -2*s2_short -3*s2_g
s2_thermo_gap=(s2_thermo[2][2][0]-s2_joints[0])*1000 - s2_g/2
s2_arm_gap=(s2_joints[2]-s2_arm[2][2][1])*1000 -s2_g/2
s2_middle_gap=(s2_joints[1]-s2_diverter[2][2][1])*1000-s2_g/2
assert 250<s2_bottom_cut<s2_short and 250<s2_top_cut<s2_short
assert min(s2_thermo_gap,s2_arm_gap,s2_middle_gap)>20
s2_blue_joint_x=-6.5
s2_shelf_gap=(s2_blue_joint_x-s2_shelf[2][0][1])*1000-s2_g/2
assert s2_shelf_gap>80
# Verified source wet mask rounded extents from archived NATIVE_COORDINATION.
s2_blue_length=( -5.929 -(-7.445))*1000
s2_blue_cuts=[(s2_blue_joint_x-(-7.445))*1000-s2_g/2,((-5.929)-s2_blue_joint_x)*1000-s2_g/2]
assert min(s2_blue_cuts)>400 and max(s2_blue_cuts)<s2_long
s2_v_y=(12.299758911132812,14.461934089660645)
s2_v_right_joint_y=13.85
s2_v_left_joint_y=s2_v_right_joint_y-(s2_long+s2_g)/1000
s2_v_outer_cuts=[(s2_v_left_joint_y-s2_v_y[0])*1000-s2_g/2,(s2_v_y[1]-s2_v_right_joint_y)*1000-s2_g/2]
assert min(s2_v_outer_cuts)>250
s2_low_dry_joint=(s2_floor+s2_joint_first)/2

# R06 S4: actual catalog 598 x1198 flat Soft+2mm joint, wet mask ONLY.
s4=rooms["Bath 4"]
s4_floor=median(p["floorOrShowerHost"]["point"][2] for p in s4["verticalClosureSamples"] if p.get("floorOrShowerHost"))
s4_ceil=median(p["overheadArchitecture"]["point"][2] for p in s4["verticalClosureSamples"] if p.get("overheadArchitecture"))
s4_m=mask4["source_wall_mask"]
s4_minz=s4_m["Z"]["min_m"]
s4_maxz=s4_m["Z"]["max_m"]
s4_width=s4_m["X"]["span_mm"]
s4_height=s4_m["Z"]["span_mm"]
s4_bodyw=1198
s4_bodyh=598
s4_g=2
s4_balanced=(s4_height-3*s4_bodyh-4*s4_g)/2
s4_offset=85
s4_bottom=s4_balanced+s4_offset
s4_top=s4_balanced-s4_offset
s4_joints=[s4_minz+(s4_bottom+(i+1)*s4_g+i*s4_bodyh-s4_g/2)/1000 for i in range(4)]
# formula above: first center = base+bottom+g/2, others advance 600mm
s4_joints=[s4_minz+(s4_bottom+s4_g/2+i*(s4_bodyh+s4_g))/1000 for i in range(4)]
assert abs(s4_joints[0]-8.9345)<.002
s4_front_cuts=[(s4_width-s4_g)/2]*2
s4_fixed_support_z_envelopes = {
 "west_valve_T755110":[9.657949,9.848450],
 "east_rail_lower_88798":[9.732199,9.777199],
 "east_rail_upper_88798":[10.336243,10.381243],
 "east_arm_RP71648":[10.591999,10.653999],
 "east_24in_bar_6924110":[10.024000,10.076000],
 "east_8in_bar_6947110":[9.744000,9.796000],
 "east_tissue_6950110":[9.144000,9.196000],
}
def gap_mm_center_to_aabb(j, lo, hi, joint_width):
    if j<lo:
        return (lo-j)*1000-joint_width/2
    if j>hi:
        return (j-hi)*1000-joint_width/2
    return -min((hi-j),(j-lo))*1000-joint_width/2
s4_support_gaps={label: min(gap_mm_center_to_aabb(j,*interval,s4_g) for j in s4_joints) for label,interval in s4_fixed_support_z_envelopes.items()}
assert min(s4_support_gaps.values())>45
assert s4_top>200 and s4_bottom>300
# Existing floor and point drain remain exactly source-flat, no created pan.
s4_drain_model=(-2.082999945,22.961799622,8.534399986)

# R06 South Powder: original returns, mirror/shelf measured and held.
sp=powder["units"]["South"]
sp_geo=sp["retainedGeometry"]
mirror=next(v for k,v in sp_geo.items() if "mirror" in k.lower())
shelf=next(v for k,v in sp_geo.items() if "shelf" in k.lower())
vessel=next(v for k,v in sp_geo.items() if "vessel" in k.lower())
sp_floor=sp["floorPlaneZ"]
sp_shelf_top=shelf["bounds"][2][1]
sp_mirror_top=mirror["bounds"][2][1]
sp_mirror_left,sp_mirror_right=mirror["bounds"][0]
sp_wall_left=-7.393092155
sp_wall_right=-6.121504784
sp_wall_width=(sp_wall_right-sp_wall_left)*1000
sp_flanks=[(sp_mirror_left-sp_wall_left)*1000,(sp_wall_right-sp_mirror_right)*1000]
sp_body=(596,1200,11.5)
sp_g=3
sp_j1=sp_shelf_top
sp_j2=sp_j1+(sp_body[1]+sp_g)/1000
sp_low_body=(sp_j1-sp_floor)*1000-sp_g/2
sp_upper_body=(sp_mirror_top-sp_j2)*1000-sp_g/2
assert 350<min(sp_flanks)<500
assert max(sp_flanks)<sp_body[0]
assert 700<sp_low_body<850 and 700<sp_upper_body<850
sp_mirror_gap_mm=(18.741834640503-18.741830825806)*1000
assert abs(sp_mirror_gap_mm-0.003814697)<0.00001
sp_cur_variant_diff_mm={"published_Earth_Lines_8p6":11.5-8.6,"live_schedule_Earth_Lines_7":11.5-7}

def round_obj(data):
    if isinstance(data,float):
        return round(data,6)
    if isinstance(data,dict):
        return {k:round_obj(v) for k,v in data.items()}
    if isinstance(data,list):
        return [round_obj(v) for v in data]
    return data

receipt={
 "status":"R06_ONLY_READ_ONLY_NATIVE_AND_SOURCE_GEOMETRY_BASIS_NOT_CONSTRUCTION_OR_RENDER",
 "source_blend_sha256":source_sha,
 "immutable_inputs":{
     "native_probe":str(NATIVE.relative_to(OUTPUT)).replace("\\","/"),
     "native_probe_sha256":sha(NATIVE),
     "bath4_mask_receipt":str(MASK4.relative_to(OUTPUT)).replace("\\","/"),
     "bath4_mask_receipt_sha256":sha(MASK4),
     "powder_elevation_basis":str(POWDER.relative_to(OUTPUT)).replace("\\","/"),
     "powder_elevation_basis_sha256":sha(POWDER),
 },
 "frozen_R05_sha256_before":frozen_start,
 "original_gallery_photos":{k:{"path":str(p.relative_to(OUTPUT)).replace("\\","/"),"sha256":sha(p),"dimensions":Image.open(p).size} for k,p in VIEWS.items()},
 "manufacturer_source_assets":{k:{"path":str(p.relative_to(OUTPUT)).replace("\\","/"),"sha256":sha(p),"dimensions":Image.open(p).size} for k,p in PRODUCTS.items()},
 "R06_designs":{
   "South_Bath_2":{
       "direction":"Dust Blue 1104437 long wet, Sand 1104433 2 ends and full bounded continuing dry X=-7.442; original Grey level floor; no Jasper",
       "official_Dust_Blue_older_brochure_code":"1102472 IDENTITY NOT RECONCILED",
       "wet_nominal_body_mm":[1219.2,609.6,8.0],
       "wet_horizontal_provisional_joint_mm":s2_g,
       "tub_whole_AABB_top_m_UNVERIFIED_RIM":s2_tub_top,
       "sampled_ceiling_m_UNVERIFIED_TILE_STOP":s2_ceil,
       "sampled_floor_m":s2_floor,
       "wet_provisional_course_body_heights_mm":[s2_bottom_cut,s2_short,s2_short,s2_top_cut],
       "wet_provisional_joint_centers_world_Z_m":s2_joints,
       "wet_1D_AABB_joint_gaps_mm":{"Ecostat":s2_thermo_gap,"diverter":s2_middle_gap,"arm":s2_arm_gap},
       "blue_long_original_mask_mm":s2_blue_length,
       "blue_long_vertical_joint_world_X_m":s2_blue_joint_x,
       "blue_long_vertical_cuts_mm":s2_blue_cuts,
       "rainfinity_500_holder_X_AABB_m":s2_shelf[2][0],
       "blue_joint_nearest_shelf_AABB_gap_mm":s2_shelf_gap,
       "Sand_V_source_Y_original_m":list(s2_v_y),
       "Sand_V_full_center_body_nominal_mm":s2_long,
       "Sand_V_two_joints_Y_m":[s2_v_left_joint_y,s2_v_right_joint_y],
       "Sand_V_outer_body_cuts_mm":s2_v_outer_cuts,
       "Sand_V_dry_supplementary_horizontal_joint_center_m":s2_low_dry_joint,
       "source_vanity_AABB_m":s2_vanity["worldBounds"],
       "floor":"Existing Cortar Grey shared-masked level room floor remains; NO Sand1104859 substitution",
       "niche":"Unverified in actual source, no new opening",
       "physical_assembly":"HOLD: both shower/tub end wall and dry V tile+adhesive around original fixtures, mirror and stone",
   },
   "South_Bath_4":{
       "direction":"Flat Cortar Clay Soft 598x1198x9mm strictly existing bounded wet masks, retained painted dry, original Charcoal Soft level floor; no Ribbed wet or new pan",
       "source_mask_front_X_mm":s4_width,
       "source_mask_bottom_top_Z_m":[s4_minz,s4_maxz],
       "sampled_floor_ceiling_m":[s4_floor,s4_ceil],
       "existing_upper_painted_band_approx_mm":(s4_ceil-s4_maxz)*1000,
       "flat_Cortar_actual_catalog_body_mm":[s4_bodyw,s4_bodyh,9],
       "joint_study_mm":s4_g,
       "wet_rows_body_heights_mm":[s4_bottom,s4_bodyh,s4_bodyh,s4_bodyh,s4_top],
       "wet_provisional_horizontal_joint_centers_world_Z_m":s4_joints,
       "front_center_seam_at_X_m":(-2.8452001+-1.3207999)/2,
       "front_two_body_widths_mm":s4_front_cuts,
       "source_fixture_support_and_AABB_vertical_screen_mm":s4_support_gaps,
       "west_valve_IFC":"16428619",
       "east_rail_accessories_IFC":"16428814",
       "front_wet_host_IFC":"16428805",
       "east_counter_rear_to_wall_model_mm":0.028,
       "existing_flat_point_drain_model_xyz_m":list(s4_drain_model),
       "original_floor_flatness_span_mm":0.008583,
       "floor":"Original dark Charcoal level floor mask kept, not a sloped shower pan",
       "niche":"Scheduled Caviar not established from exact source geometry",
       "physical_assembly":"HOLD: existing near-zero valve/rail/towel/contact and existing flat pan/drain; no physical overlay",
   },
   "South_Powder":{
       "direction":"Caliza 100280172 flat dry visible whole bounded vanity backing / mirror flanks; original stone vessel/shelf/mirror/bronze, no Bone Reed",
       "selected_actual_body_mm":list(sp_body),
       "joint_study_mm":sp_g,
       "original_inside_corner_wall_X_m":[sp_wall_left,sp_wall_right],
       "source_full_wall_width_mm":sp_wall_width,
       "original_mirror_X_m":[sp_mirror_left,sp_mirror_right],
       "source_flank_widths_mm":sp_flanks,
       "original_shelf_top_world_Z_m":sp_shelf_top,
       "original_mirror_top_world_Z_m":sp_mirror_top,
       "original_floor_world_Z_m":sp_floor,
       "proposed_horizontal_joint_centers_m":[sp_j1,sp_j2],
       "provisional_lower_and_upper_caliza_cuts_mm":[sp_low_body,sp_upper_body],
       "mirror_to_existing_wall_face_difference_mm":sp_mirror_gap_mm,
       "selected_body_thickness_change_before_adhesive_mm":sp_cur_variant_diff_mm,
       "floor":"Unchanged original powder floor",
       "wet":"DRY POWDER WALL ONLY; no shower, wet floor or pan proposal",
       "physical_assembly":"HOLD: 11.5mm Caliza body and all adhesive must coexist with fixed mirror effectively coplanar to Earth Lines",
   }
 },
 "limitations":[
   "All Bath2 module cuts use nominal 24x48 numeric dimensions, NOT an actual delivered calibrated work size.",
   "Bath2 source tub AABB top is not the true waterproof tile/tub rim junction; screen geometry only.",
   "All R06 wall masks still require exact room-only visible polygons and opening/corner subtraction.",
   "Bath4 mask dimensions do not certify room-side wet face limits; horizontal 1D contact checks do not verify gasket, bore, tile or membrane clearance.",
   "Bath4 shower drain/pan is not modeled with true slope, flange, pan cuts or waterproof assembly.",
   "Powder inside-corner/mirror source flanks do not prove adhesive, substrate recess or finishing to mirror edge.",
   "No product image has a complete verified delivered selected-format factory multi-face set, source data alone not an installation.",
   "Original photographs and reference-product images on boards remain visibly separate; no Photoshop material swap, recolor, image_generation or Blender.",
 ]
}
receipt=round_obj(receipt)

# Boards: original, unchanged resized JPEGs beside separately identified public
# supplier images and a schematic color/zone diagram, NOT a simulated after-view.
W,H=2240,1510
PALETTE={"ink":"#192a27","bg":"#f3f1eb","line":"#d6d9d1","forest":"#1b3e38","muted":"#536b63","sand":"#d5c3a9","dust":"#7e8a97","jasper":"#92978e","clay":"#a9a297","charcoal":"#666863","white":"#e9e9e3","caliza":"#d4d0c6"}
def font(sz=28,bold=False):
    f="C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
    try: return ImageFont.truetype(f,sz)
    except OSError:return ImageFont.load_default()
def txt(draw,x,y,s,sz=27,color=None,bold=False):
    draw.text((int(x),int(y)),str(s),font=font(sz,bold),fill=color or PALETTE["ink"])
def wrapped(draw,x,y,s,maxw,sz=23,lead=32,color=None,bold=False):
    fs=font(sz,bold)
    words=s.split()
    current=""
    for w in words:
        nxt=(current+" "+w).strip()
        if draw.textbbox((0,0),nxt,font=fs)[2]<=maxw:
            current=nxt
        else:
            if current: txt(draw,x,y,current,sz,color,bold);y+=lead
            current=w
    if current:txt(draw,x,y,current,sz,color,bold);y+=lead
    return y
def box(d,xy,fill,outline=None,r=12,width=1):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=width)
def img_box(canvas,d,path,x,y,w,h,name,subline):
    box(d,(x,y,x+w,y+h+60),"#ffffff",PALETTE["line"],12,2)
    # Entire original field, unchanged content/brightness; proportionally contained.
    with Image.open(path) as im:
        im=ImageOps.exif_transpose(im)
        im.thumbnail((w-16,h-16),Image.Resampling.LANCZOS)
        xx=x+(w-im.width)//2
        yy=y+(h-im.height)//2
        if im.mode not in ("RGB","RGBA"):im=im.convert("RGB")
        canvas.paste(im,(xx,yy))
    txt(d,x+16,y+h+6,name,22,PALETTE["ink"],True)
    txt(d,x+16,y+h+34,subline,15,PALETTE["muted"])
def draw_panel(d,x,y,w,h,fill,title,note):
    box(d,(x,y,x+w,y+h),fill,PALETTE["line"],12,2)
    txt(d,x+20,y+18,title,25,PALETTE["ink"],True)
    wrapped(d,x+20,y+h-63,note,w-38,19,23,PALETTE["muted"])
def new_board(title,subtitle):
    canvas=Image.new("RGB",(W,H),PALETTE["bg"])
    d=ImageDraw.Draw(canvas)
    d.rectangle((0,0,W,140),fill=PALETTE["forest"])
    txt(d,54,33,title,45,"#ffffff",True)
    txt(d,56,93,subtitle,24,"#d4e1d9")
    return canvas,d
def draw_course_elev(d,rect,fill,joints,bottom,top,footer=None):
    x,y,w,h=rect
    box(d,(x,y,x+w,y+h),fill,PALETTE["forest"],0,2)
    for j in joints:
        if bottom<j<top:
            yy=y+(top-j)/(top-bottom)*h
            d.line((x,yy,x+w,yy),fill="#f6f7f4",width=5)
    if footer:
        txt(d,x+12,y+h+14,footer,21,PALETTE["muted"])
def footer(d,lines):
    box(d,(54,1365,W-54,1480),"#e1e9e3",None,9)
    for i,s in enumerate(lines):
        txt(d,78,1382+29*i,s,22,PALETTE["forest"],i==0)

# SOUTH BATH 2
canvas,d=new_board("SOUTH BATH 2   /   R06 MINERAL BLUE + SAND","ORIGINAL-SOURCE DESIGN BOARD | no after image | original geometry retained")
img_box(canvas,d,VIEWS["south2_shower"],50,170,755,410,"SOURCE r01  /  full shower","Original glossy Sapphire + white controls on END / shelf on LONG")
img_box(canvas,d,VIEWS["south2_vanity_original"],50,678,755,410,"SOURCE r01  /  broad bath + tub + vanity","Original pale monolithic sink and untouched Grey level floor")
img_box(canvas,d,PRODUCTS["dust_blue"],840,190,590,245,"SOURCE  /  Dust Blue 1104437 Matte","One 24x48 factory photo. Not a supplied face pack.")
img_box(canvas,d,PRODUCTS["sand_wall"],1470,190,590,245,"SOURCE  /  Sand 1104433 Matte","One 24x48 factory photo. No face variation claim.")
txt(d,850,533,"R06 SCHEMATIC WALL ZONES  /  NOT A RENDER",32,PALETTE["forest"],True)
# wet panels y612-1000, long separate blue, returns Sand
for x,w,fc,label in [(850,285,PALETTE["dust"],"W-L BLUE"),(1150,175,PALETTE["sand"],"W-E1"),(1340,175,PALETTE["sand"],"W-E2"),(1530,500,PALETTE["sand"],"V SAND")]:
    box(d,(x,590,x+w,1005),fc,"#5b6f68",0,2)
    txt(d,x+13,610,label,24,PALETTE["ink"],True)
    # horizontal joints approximate positions, same across wet
    for z in s2_joints:
        yi=590+(s2_ceil-z)/(s2_ceil-s2_tub_top)*415
        if yi>605 and yi<1000:d.line((x,yi,x+w,yi),fill="#eff2ed",width=5)
# Blue vertical seam to right of true held shelf range
center_blue=850+(s2_blue_joint_x-(-7.445))/(s2_blue_length/1000)*285
d.line((center_blue,592,center_blue,1003),fill="#f1f2f0",width=5)
d.rectangle((850+(-7.1075-(-7.445))/(s2_blue_length/1000)*285,808,850+(-6.6125-(-7.445))/(s2_blue_length/1000)*285,829),fill="#eff0e9",outline="#557166",width=2)
txt(d,850,1033,"Blue seam X = -6.500m, beside real 500mm shelf envelope",21,PALETTE["forest"],True)
wrapped(d,850,1073,"Sand returns and full bounded vanity act as one continuous mineral host. Retain existing Cortar Grey level floor; Jasper belongs to the frozen Bath3 R05 backdrop.",1200,23,31,PALETTE["muted"])
footer(d,["SOURCE PHOTO + ISOLATED PRODUCT PHOTOS ONLY  |  no Blender, no Photoshop material overlay",
          f"S2 provisional: J1 {s2_joints[0]:.4f}m / J2 {s2_joints[1]:.4f}m / J3 {s2_joints[2]:.4f}m; original tub top AABB NOT verified rim",
          "Dust Blue factory code 1104437 vs historical 1102472 HOLD; tile caliber, lot, mirror/stone edges, wet assembly HOLD"])
path2=HERE/"R06_SOUTH_BATH2_SOURCE_BOARD.png";canvas.save(path2,optimize=True)

# SOUTH BATH 4
canvas,d=new_board("SOUTH BATH 4   /   R06 FLAT CLAY + CHARCOAL","ORIGINAL-SOURCE DESIGN BOARD | opposing BNX fitting walls frozen | no pan proposed")
img_box(canvas,d,VIEWS["south4_shower"],50,167,755,408,"SOURCE r01  /  shower","Existing Bone Ribbed-looking wet textures and opposing fittings")
img_box(canvas,d,VIEWS["south4_vanity"],50,673,755,408,"SOURCE r01  /  vanity, wood and level floor","Roccesco pale stone, dark BNX mounts and original Charcoal floor")
img_box(canvas,d,PRODUCTS["clay_square_swatch"],840,190,590,245,"SOURCE  /  Cortar Clay Soft candidate","Square sample ONLY. Cannot be stretched to 598x1198.")
img_box(canvas,d,PRODUCTS["bone_ribbed_reference_only"],1470,190,590,245,"SOURCE  /  Bone Ribbed reserve fragment","Ductile relief. Exact wet category unproven.")
txt(d,840,533,"R06 SCHEMATIC  /  WET ONLY  /  ALL JOINTS PROVISIONAL",30,PALETTE["forest"],True)
for x,w,label in [(860,260,"WEST VALVE"),(1150,480,"FRONT"),(1660,260,"EAST RAIL")]:
    box(d,(x,600,x+w,1030),PALETTE["clay"],"#51635a",0,2)
    txt(d,x+12,609,label,21,PALETTE["ink"],True)
    for z in s4_joints:
        yy=600+(s4_maxz-z)/(s4_maxz-s4_minz)*430
        d.line((x,yy,x+w,yy),fill="#f4f5f0",width=5)
    if label=="FRONT":
        d.line((x+w/2,601,x+w/2,1029),fill="#f4f5f0",width=5)
    elif label=="WEST VALVE":
        d.ellipse((x+120,815,x+154,849),fill="#202e30")
    else:
        d.line((x+120,744,x+120,905),fill="#202e30",width=12)
# dry side/paint block and floor strip
box(d,(1962,600,2038,1030),PALETTE["white"],"#9cafa5",0,2)
txt(d,1988,643,"DRY",16,PALETTE["forest"],True)
d.rectangle((860,1037,2038,1090),fill=PALETTE["charcoal"])
txt(d,875,1046,"ORIGINAL CHARCOAL LEVEL FLOOR — NOT A SHOWER PAN",25,"#ffffff",True)
wrapped(d,850,1138,"Flat Clay Soft 598x1198x9mm on original wet shader masks, final visible faces UNVERIFIED; 2mm grout, one control-screened +85mm course offset. White Dove dry wall and upper painted band retained; valve WEST and rail/arm EAST.",1190,24,32,PALETTE["muted"])
footer(d,["SOURCE PHOTO + ISOLATED REFERENCE PHOTOS ONLY  |  no real tile mapping or new pan",
          f"S4 provisional joints model Z: {', '.join(f'{z:.4f}' for z in s4_joints)} m; 1D minimum hardware-envelope gap {min(s4_support_gaps.values()):.1f}mm",
          "Clay wet category listed / Ribbed exact wet absent; 9mm tile+adhesive cannot overlay near-zero existing mount clearances"])
path4=HERE/"R06_SOUTH_BATH4_SOURCE_BOARD.png";canvas.save(path4,optimize=True)

# SOUTH POWDER
canvas,d=new_board("SOUTH POWDER   /   R06 CALIZA STONE GALLERY","ORIGINAL-SOURCE DESIGN BOARD | retained Pietra Grey, Taj Mahal and Brushed Bronze")
img_box(canvas,d,VIEWS["powder_vanity"],50,170,755,410,"SOURCE r01  /  full vanity and mirror flanks","Current Earth Lines glossy relief around fixed 18-inch mirror")
img_box(canvas,d,VIEWS["powder_faucet"],50,678,755,410,"SOURCE r01  /  stone vessel and faucet","Existing figured Pietra Grey, bright Taj Mahal shelf and bronze")
img_box(canvas,d,PRODUCTS["caliza_catalog_canvas"],840,190,590,245,"CATALOG CANVAS  /  Caliza 100280172","Entire supplier image; not clean albedo or full face.")
img_box(canvas,d,PRODUCTS["bone_reed_reference_only"],1470,190,590,245,"SOURCE  /  Bone Reed reserve fragment","Relief profile not a complete full-format set.")
txt(d,842,533,"R06 ELEVATION  /  MIRROR-EDGE + SHELF DATUM",32,PALETTE["forest"],True)
px,py,pw,ph=904,605,1005,522
flank_total=sp_wall_width
def xpow(mm):return px+mm/flank_total*pw
xl=xpow(sp_flanks[0])
xr=xpow(sp_flanks[0]+(sp_mirror_right-sp_mirror_left)*1000)
# 3 columns, mirror visible white, original full room outer return boundaries
d.rectangle((px,py,px+pw,py+ph),fill=PALETTE["caliza"],outline="#63766e",width=2)
d.rectangle((xl,py,xr,py+ph),fill="#e8eceb",outline="#7b968c",width=3)
# horizontal joint at shelf top is visible only on flanks; second within mirror height
def pow_y(z):return py+(sp_mirror_top-z)/(sp_mirror_top-sp_floor)*ph
for z in (sp_j1,sp_j2):
    yy=pow_y(z)
    d.line((px,yy,xl,yy),fill="#f5f6f1",width=5)
    d.line((xr,yy,px+pw,yy),fill="#f5f6f1",width=5)
d.rectangle((px,pow_y(sp_shelf_top)-8,px+pw,pow_y(sp_shelf_top)+8),fill="#e7ded2")
d.rounded_rectangle((px+pw*0.37,pow_y(sp_shelf_top)-44,px+pw*.63,pow_y(sp_shelf_top)-3),8,fill="#343638",outline="#b5a99d",width=2)
txt(d,px+pw*.43,py+20,"MIRROR",24,PALETTE["forest"],True)
txt(d,px+8,py+18,"CALIZA",20,PALETTE["forest"],True)
txt(d,xr+14,py+18,"CALIZA",20,PALETTE["forest"],True)
wrapped(d,850,1161,f"One 596mm tile CUT per visible flank course; left {sp_flanks[0]:.1f}mm / right {sp_flanks[1]:.1f}mm source widths. Joints study-aligned at shelf top Z {sp_j1:.4f} and +1203mm. Full wall/mirror section held.",1200,23,32,PALETTE["muted"])
footer(d,["SOURCE PHOTO + CALIZA CATALOG IMAGE + REED FRAGMENT  |  no projected material finish",
          f"Caliza 596x1200x11.5mm; original wall/mirror front discrepancy {sp_mirror_gap_mm:.6f}mm — no available assembly depth established",
          "Caliza body +2.9mm vs Earth Lines published 8.6mm (or +4.5mm vs schedule 7mm), before adhesive: HARD HOLD"])
pathp=HERE/"R06_SOUTH_POWDER_SOURCE_BOARD.png";canvas.save(pathp,optimize=True)

outputs=[path2,path4,pathp]
receipt["R06_generated_boards"]={p.name:{"sha256":sha(p),"dimensions":Image.open(p).size} for p in outputs}
receipt["frozen_R05_sha256_after"]={k:sha(HERE/k) for k in R05_FROZEN}
assert receipt["frozen_R05_sha256_before"]==receipt["frozen_R05_sha256_after"]
rpath=HERE/"R06_SOURCE_AND_JOINT_RECEIPT.json"
rpath.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n",encoding="utf8")
for p in [*outputs,rpath]:
    print(p.name, p.stat().st_size,"bytes",sha(p)[:16])
print("Frozen R05 4/4 hash unchanged; source photos",len(VIEWS),"product originals",len(PRODUCTS))
print("S2",round_obj({"horizontal joint Z":s2_joints,"1D gaps":(s2_thermo_gap,s2_arm_gap,s2_shelf_gap),"wall cuts":s2_blue_cuts}))
print("S4",round_obj({"joint Z":s4_joints,"min fixture Z gap mm":min(s4_support_gaps.values()),"bottom/top cuts":(s4_bottom,s4_top)}))
print("Powder",round_obj({"mirror flanks mm":sp_flanks,"joint Z":(sp_j1,sp_j2),"upper/lower cuts mm":(sp_low_body,sp_upper_body)}))

