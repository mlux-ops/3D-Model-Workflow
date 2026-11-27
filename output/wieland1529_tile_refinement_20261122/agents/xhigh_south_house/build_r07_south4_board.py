#!/usr/bin/env python3
"""Offline South Bath4 R07 source-only review board and geometry receipt.
No native Blender, external network, Revit, or Smartsheet operations.
Write only NEW R07_* files in this worker folder; previous files are hashed read-only.
"""
from pathlib import Path
import json, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageOps

here=Path(__file__).resolve().parent
output=here.parents[2]
agents=here.parent
gallery=output/"wieland_bathroom_continuation_20261122/native/delivery/review/renders/South"
evidence=agents/"south_bath4/evidence"
photo_paths={
 "full_original_shower":gallery/"South-Bath-4-shower.jpg",
 "full_original_vanity":gallery/"South-Bath-4-vanity.jpg",
 "original_faucet_detail":gallery/"South-Bath-4-faucet-detail.jpg",
 "original_towel_fix":gallery/"South-Correction-south-3-24.jpg"
}
json_paths={
 "original_immutable_mask":evidence/"mask_layout_study.json",
 "original_fixed_mounts":evidence/"coordination_r07/Bath4-current-interface-summary.json",
 "original_course_screen":evidence/"coordination_r07/Bath4-course-interface-screen.json",
 "R06_reference_receipt":here/"R06_SOURCE_AND_JOINT_RECEIPT.json"
}
frozen=[p for p in here.iterdir() if p.is_file() and (p.name.startswith("R05_") or p.name.startswith("R06_"))]
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
 return h.hexdigest()
before={p.name:sha(p) for p in frozen}
for p in list(photo_paths.values())+list(json_paths.values()):assert p.is_file(),str(p)
mask=json.loads(json_paths["original_immutable_mask"].read_text(encoding="utf8"))
mounts=json.loads(json_paths["original_fixed_mounts"].read_text(encoding="utf8"))
screen=json.loads(json_paths["original_course_screen"].read_text(encoding="utf8"))
base_z=mask["source_wall_mask"]["Z"]["min_m"]
top_z=mask["source_wall_mask"]["Z"]["max_m"]
height=(top_z-base_z)*1000
width=mask["source_wall_mask"]["X"]["span_mm"]
assert abs(height-2431.4003)<0.01
assert mounts["assemblyCount"]==10

# Front 3D Line Beige 24x48 nominal: 1219.2mm long vertical, 609.6mm width.
# No manufacturer-calibrated actual work size, relief height or packing dimensions.
# 3mm illustrated joint; choose one middle body + balanced cuts by SOURCE MASK.
g=3.0
nominal_long=1219.2
nominal_short=609.6
upper_lower=(height-nominal_long-2*g)/2
joint_centers=[base_z+(upper_lower+g/2)/1000,base_z+(upper_lower+g+nominal_long+g/2)/1000]
# Across front: one central full short-axis tile + balanced side cut tile
front_cuts=(width-nominal_short-2*g)/2
front_seam_x=[-2.8452001+(front_cuts+g/2)/1000,-2.8452001+(front_cuts+g+nominal_short+g/2)/1000]
assert 400<front_cuts<500 and 500<upper_lower<650
# Original dark hardware is on WEST and EAST planes; front has no positively
# verified fitting contact, and that does NOT certify it free of all penetrations.
# Flat Bone Soft 598x1198 catalog: horizontal 1198 width/598 height; 2mm trial.
# Existing R06 variant's screened Z seams are intentionally carried on returns.
r06joints=[8.934500,9.534500,10.134500,10.734500]
front_joint_sep=[abs(joint_centers[i]-r06joints[k])*1000 for i in range(2) for k in range(4)]
# Distinct rhythms terminate at existing corners with movement joints; never
# draw these as a joint that turns around a corner.
assert min(front_joint_sep)>15

source_png=here/"R07_SOUTH_BATH4_TACTILE_ARCHITECTURE_BOARD.png"
W,H=2480,1640
canvas=Image.new("RGB",(W,H),"#f4f1eb")
d=ImageDraw.Draw(canvas)
def ft(n,bold=False):
 try:return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",n)
 except OSError:return ImageFont.load_default()
def text(x,y,s,size=29,color="#1b3330",bold=False):
 d.text((x,y),s,font=ft(size,bold),fill=color)
def wrap(x,y,s,width=650,size=24,lineheight=35,color="#43544e"):
 cur=""
 for w in s.split():
  trial=(cur+" "+w).strip()
  if d.textbbox((0,0),trial,font=ft(size))[2]<=width:cur=trial
  else:
   text(x,y,cur,size,color);y+=lineheight;cur=w
 if cur:text(x,y,cur,size,color)
 return y+lineheight
def rect(x1,y1,x2,y2,color,outline="#728078",rad=0):
 d.rounded_rectangle((x1,y1,x2,y2),radius=rad,fill=color,outline=outline,width=2)
def image_panel(p,x,y,w,h,title,sub):
 rect(x,y,x+w,y+h+83,"#fff",rad=12)
 with Image.open(p) as img:
  img=ImageOps.exif_transpose(img).convert("RGB")
  img.thumbnail((w-18,h-16),Image.Resampling.LANCZOS)
  canvas.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))
 text(x+16,y+h+7,title,25,"#18382e",True)
 text(x+16,y+h+45,sub,17,"#53675b")
rect(0,0,W,154,"#183a33",outline="#183a33")
text(55,34,"SOUTH BATH 4  /  R07 TACTILE FRONT PLANE",49,"#fff",True)
text(58,104,"Original source photography + schematic surface hierarchy only  |  no invented manufacturer relief",24,"#d0e0d7")
image_panel(photo_paths["full_original_shower"],55,188,760,460,"IMMUTABLE ORIGINAL  /  SHOWER","Actual ribbed-looking source + WEST valve / EAST rail")
image_panel(photo_paths["full_original_vanity"],55,787,760,450,"IMMUTABLE ORIGINAL  /  VANITY","Pale Roccesco basin, warm wood, BNX metal, charcoal floor")

# Diagram right: physically correct host adjacency, NOT reconstructed relief.
x0=883; y0=245; rowH=555
text(x0,195,"R07 MATERIAL PLANE DIAGRAM  |  not an after render",33,"#183a33",True)
rect(x0,y0,x0+340,y0+rowH,"#dcd8cf")
rect(x0+359,y0,x0+1100,y0+rowH,"#c8c1b4")
rect(x0+1119,y0,x0+1465,y0+rowH,"#dcd8cf")
text(x0+17,y0+17,"WEST / VALVE",24,"#183a33",True)
text(x0+397,y0+17,"FRONT / TACTILE LINE BEIGE",27,"#183a33",True)
text(x0+1140,y0+17,"EAST / RAIL",24,"#183a33",True)
text(x0+20,y0+54,"BONE SOFT / FLAT",19,"#53675b")
text(x0+1140,y0+54,"BONE SOFT / FLAT",19,"#53675b")
text(x0+396,y0+59,"24 x 48 / 3D / MATTE / WET CATEGORY",19,"#53675b")
# Only joints, not depicted relief; FRONT VERTICAL means long tile axis upright.
def zh(z):
 return y0+(top_z-z)/(top_z-base_z)*rowH
for z in r06joints:
 py=zh(z)
 if y0<py<y0+rowH:
  d.line((x0,py,x0+340,py),fill="#f6f2ec",width=4)
  d.line((x0+1119,py,x0+1465,py),fill="#f6f2ec",width=4)
for z in joint_centers:
 py=zh(z)
 d.line((x0+359,py,x0+1100,py),fill="#f3eee7",width=5)
for xx in front_seam_x:
 px=x0+359+(xx+2.8452001)/(width/1000)*741
 d.line((px,y0,px,y0+rowH),fill="#f3eee7",width=5)
# Original fixture host assignment only, not actual bore/hole projection.
d.ellipse((x0+146,y0+283,x0+198,y0+335),fill="#2d393a")
d.line((x0+1285,y0+225,x0+1285,y0+435),fill="#2d393a",width=15)
text(x0+32,y0+rowH+17,"WEST 16428619",22,"#1b3932",True)
text(x0+414,y0+rowH+17,"FRONT 16428805",22,"#1b3932",True)
text(x0+1140,y0+rowH+17,"EAST 16428814",22,"#1b3932",True)
rect(883,880,2348,959,"#5c615c")
text(906,898,"ORIGINAL CHARCOAL LEVEL FLOOR  /  BNX 4-IN POINT DRAIN",27,"#fff",True)
text(909,933,"SOURCE FALL: 0.008583 mm  |  NOT A VALID SLOPED PAN",21,"#fff",True)

# Key: source-verified category versus unresolved appearance.
rect(884,1005,2345,1241,"#fff",outline="#d8dbd5",rad=12)
text(915,1033,"WHAT IS VERIFIED",25,"#173e35",True)
wrap(915,1076,"ELM Marseille Line Beige: 24x48 nominal, Matte, 3D porcelain, 9 mm body, listing says Walls and Wet Areas. Two side walls: ELM Cortar Bone Soft flat 598x1198x9mm, Walls / Wet Areas.",1320,23,34)
text(915,1169,"WHAT IS NOT VERIFIED",25,"#843f34",True)
wrap(915,1205,"No actual Line Beige selected-format face atlas, relief profile, factory lot, caliber, supplied tile edge, physical valve/arm/rail section or grout-match proof. Diagram has no rendered grooves.",1338,21,31,"#734a42")
rect(55,1420,W-55,1600,"#e0e8e2",outline="#e0e8e2",rad=12)
text(80,1445,"BOUNDARY REQUIREMENTS",28,"#193d33",True)
text(80,1488,"FRONT: one 3D plane  |  WEST / EAST: flat, fixture-bearing planes  |  DRY WHITE: retained",23,"#284d42")
text(80,1526,f"Front nominal study: balanced top/bottom {upper_lower:.1f}mm; side {front_cuts:.1f}mm; 3mm illustrative joints. Actual tile work size HOLD.",22,"#284d42")
text(80,1562,"All contacts, fixtures, warm wood, pale basin, Charcoal level floor and original world/lights are FROZEN. No native output.",20,"#284d42")
canvas.save(source_png,optimize=True)

receipt={
 "status":"R07_NONCONSTRUCTION_CONCEPT_ONLY",
 "author_original_scene_sha256":"fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864",
 "source_gallery":{k:{"path":str(p.relative_to(output)).replace("\\","/"),"sha256":sha(p)} for k,p in photo_paths.items()},
 "existing_geometry_receipts":{k:{"path":str(p.relative_to(output)).replace("\\","/"),"sha256":sha(p)} for k,p in json_paths.items()},
 "selected_sources":[
 {"product":"ELM Marseille Line Beige","url":"https://www.elmsurfaces.com/product/line-beige-marseille","nominal_format":"24x48 inches","body_mm":9,"finish":"Matte 3D porcelain","listing_application":["Walls","Wet Areas"],"selected_format_factory_images_verified":0,"actual_relief_profile_verified":False,"wet_assembly_approved":False},
 {"product":"ELM Cortar Bone Soft","url":"https://www.elmsurfaces.com/product/cortar-bone","actual_format_mm":[598,1198,9],"finish":"Soft flat porcelain","listing_application":["Walls","Wet Areas"],"selected_format_factory_images_verified":0,"wet_assembly_approved":False}
 ],
 "original_unchanged_hosts":{"WEST_valve":"IFC16428619","FRONT":"IFC16428805","EAST_rail_arm":"IFC16428814"},
 "front_original_shader_mask_m":{"X":mask["source_wall_mask"]["X"],"Z":mask["source_wall_mask"]["Z"]},
 "front_3D_provisional":{"source_mask_width_mm":width,"source_mask_height_mm":height,"nominal_body_mm":[609.6,1219.2,9],"trial_joint_mm":g,"balanced_top_bottom_cuts_mm":upper_lower,"front_vertical_side_cuts_mm":front_cuts,"joint_centers_world_Z_m":joint_centers,"front_vertical_joint_X_m":front_seam_x,"verified_finished_surface":False},
 "returns_flat_provisional":{"retained_R06_flat_support_screen_Z_m":r06joints,"format_body_mm":[1198,598,9],"trial_joint_mm":2,"physical_fixture_gasket_clearance_approved":False},
 "original_drain":{"SKU":"BT062415-BNX","center_world_m":[-2.082999945,22.961799622,8.534399986],"level_floor_sample_variation_mm":0.008583,"sloped_pan_present":False},
 "review_image":{"file":source_png.name,"sha256":sha(source_png),"resolution":canvas.size,"authentic_tile_after":False},
 "new_files_only":True,
 "prior_R05_R06_sha256_before":before,
 "prior_R05_R06_sha256_after":{p.name:sha(p) for p in frozen}
}
assert receipt["prior_R05_R06_sha256_before"]==receipt["prior_R05_R06_sha256_after"]
rpath=here/"R07_SOUTH_BATH4_EVIDENCE_AND_MODULE_RECEIPT.json"
rpath.write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n",encoding="utf8")
for p in (source_png,rpath):
 print(p.name, p.stat().st_size,sha(p))
print("Frozen previous R05/R06 files",len(frozen),"hashes unchanged.")
print("Front module 3mm",upper_lower,front_cuts,joint_centers,front_seam_x)

