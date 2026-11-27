"""Prepare a precise, non-native layout study from published shader masks.
No Blender access, no model changes, and no finished-face measurements are implied.
"""
from pathlib import Path
import hashlib
import json
import math
import re
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "visualization" / "NATIVE_SURFACE_LAYERS.md"
OUT = HERE / "evidence"
OUT.mkdir(exist_ok=True)
text = SOURCE.read_text(encoding="utf-8")

def section(title):
    marker = "### " + title + "\n"
    block = text.split(marker, 1)[1]
    return block.split("\n### ", 1)[0]

def bounds(line, axes):
    result = {}
    for axis in axes:
        lo = float(re.search(r"Position\." + axis + r" > (-?\d+(?:\.\d+)?)", line).group(1))
        hi = float(re.search(r"Position\." + axis + r" < (-?\d+(?:\.\d+)?)", line).group(1))
        result[axis] = {"min_m": lo, "max_m": hi, "span_mm": (hi-lo)*1000}
    return result

wall_name = "Interior finish study | South Bath 4 | Cortar Bone Ribbed wall"
wall_block = section(wall_name)
wall_line = next(l for l in wall_block.splitlines() if "region 1:" in l)
wall = bounds(wall_line, ("X", "Z"))
floor_name = "Interior finish study | South primary bath, shower floor and WC | Capri Oyster 24 x 24"
floor_block = section(floor_name).split("Shader `Principled BSDF.002`", 1)[1]
floor_line = next(l for l in floor_block.splitlines() if "region 1:" in l)
floor = bounds(floor_line, ("X", "Y"))
w, h = wall["X"]["span_mm"], wall["Z"]["span_mm"]
fw, fl = floor["X"]["span_mm"], floor["Y"]["span_mm"]
joint = 2.0

def balanced(total, middle, joint_count):
    edge = (total-sum(middle)-joint*joint_count)/2
    return [edge, *middle, edge]

studies = [
    {"id": "A-W", "title": "A / horizontal Clay wall", "w": w, "h": h,
     "columns": balanced(w, [], 1), "rows": balanced(h, [598.0]*3, 4),
     "color": (171,163,151), "note": "Two equal cut columns; check centre joint against fixed fittings."},
    {"id": "B-W", "title": "B / vertical Bone wall", "w": w, "h": h,
     "columns": balanced(w, [598.0], 2), "rows": balanced(h, [1198.0], 2),
     "color": (220,215,203), "note": "Joint layout only. Ribbed profile and wet use remain unverified."},
    {"id": "A-F", "title": "A / square Clay floor mask", "w": fw, "h": fl,
     "columns": balanced(fw, [598.0], 2), "rows": balanced(fl, [598.0]*2, 3),
     "color": (171,163,151), "note": "Mask rectangle only; door, perimeter and pan cuts are not resolved."},
    {"id": "B-F", "title": "B / Charcoal floor mask", "w": fw, "h": fl,
     "columns": balanced(fw, [298.0]*4, 5), "rows": balanced(fl, [598.0]*2, 3),
     "color": (102,104,99), "note": "Long direction along model Y for comparison; confirm room orientation."},
]
for study in studies:
    assert math.isclose(sum(study["columns"])+joint*(len(study["columns"])-1), study["w"], abs_tol=1e-6)
    assert math.isclose(sum(study["rows"])+joint*(len(study["rows"])-1), study["h"], abs_tol=1e-6)

remaining = h-(4*598+3*joint)
receipt = {
    "status": "MASK-BASED STUDY ONLY; NOT FINISHED-FACE SURVEY OR ACCEPTED LAYOUT",
    "source": str(SOURCE),
    "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
    "source_wall_layer": wall_name,
    "source_floor_layer": floor_name,
    "source_wall_mask": wall,
    "source_floor_mask": floor,
    "joint_mm": joint,
    "catalog_body_mm": {"wall": [598,1198,9], "floor_A": [598,598,9], "floor_B": [298,598,9]},
    "uncovered_after_four_horizontal_or_two_vertical_full_bodies_mm": remaining,
    "resulting_extra_body_strip_after_another_2mm_joint_mm": remaining-joint,
    "studies": studies,
    "limitations": [
        "Shader masks are not independent finished-face surveys or area takeoffs.",
        "No fixture centres, niche outlines, exposed-edge build-up or thresholds have been measured here.",
        "Actual corners and returns require integrator confirmation before using these cuts.",
        "The level floor mask is not a point-drain pan or slope layout.",
        "Colors are diagram tones, not calibrated physical samples; line widths are diagrammatic.",
        "No Blender models, materials, lights, cameras or source images were modified."
    ]
}
(OUT/"mask_layout_study.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")

def font(size, bold=False):
    choices = ["C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"]
    for choice in choices:
        try: return ImageFont.truetype(choice,size)
        except OSError: pass
    try: return ImageFont.load_default(size=size)
    except TypeError: return ImageFont.load_default()

img = Image.new("RGB",(1900,1800),(248,247,243))
draw = ImageDraw.Draw(img)
ink=(39,42,40); grey=(98,102,99)
draw.text((55,40),"SOUTH BATH 4  /  MASK-BASED TILE SETTING-OUT STUDY",font=font(33,True),fill=ink)
draw.text((55,90),"Derived from native shader bounds. Finished faces, fittings and pan geometry still require verification.",font=font(22),fill=grey)
draw.text((55,125),"Cortar actual bodies + 2 mm joints. Colors and joint-line widths are diagrammatic.",font=font(22),fill=grey)
for index, study in enumerate(studies):
    left = 55 + (index%2)*930
    top = 200 + (index//2)*760
    draw.text((left,top),study["title"],font=font(27,True),fill=ink)
    draw.text((left,top+39),f'Mask: {study["w"]:.1f} x {study["h"]:.1f} mm',font=font(21),fill=grey)
    scale=0.208
    ox=left+50; oy=top+105
    yy=oy
    for row in study["rows"]:
        xx=ox
        for col in study["columns"]:
            x2=xx+col*scale; y2=yy+row*scale
            draw.rectangle((round(xx),round(yy),round(x2),round(y2)),fill=study["color"],outline=(245,243,237),width=1)
            xx=x2+joint*scale
        yy=yy+row*scale+joint*scale
    draw.rectangle((ox,oy,ox+study["w"]*scale,oy+study["h"]*scale),outline=ink,width=2)
    xx=ox
    for col in study["columns"]:
        label=f"{col:.1f}"
        tw=draw.textlength(label,font=font(15))
        draw.text((xx+(col*scale-tw)/2,oy-24),label,font=font(15),fill=ink)
        xx+= (col+joint)*scale
    yy=oy
    for row in study["rows"]:
        draw.text((ox+study["w"]*scale+14,yy+row*scale/2-10),f"{row:.1f}",font=font(18),fill=ink)
        yy+=(row+joint)*scale
    note_y = top+635
    words=study["note"].split(); lines=[]; line=""
    for word in words:
        trial=(line+" "+word).strip()
        if draw.textlength(trial,font=font(20))>835:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    for li,line in enumerate(lines):
        draw.text((left,note_y+li*26),line,font=font(20),fill=grey)
draw.text((55,1730),f"Full-course trap: {remaining:.1f} mm uncovered; after one added 2 mm joint the extra tile strip is {remaining-joint:.1f} mm.",font=font(22,True),fill=ink)
draw.text((55,1762),"Balance cuts before proof. This diagram supplies no authorization to move fixtures, change walls or design a new pan.",font=font(20),fill=grey)
img.save(OUT/"mask_layout_study.png")

checks=[]
for name in ("SCHEMES.md","HOUSE_PALETTE.md"):
    path=HERE/name
    data=path.read_text(encoding="utf-8")
    local=[]
    for link in re.findall(r"!?\[[^\]]*\]\(([^)]+)\)",data):
        if link.startswith(("http:","https:","mailto:","#")): continue
        target=(HERE/link.split("#",1)[0]).resolve()
        local.append({"link":link,"exists":target.exists()})
    checks.append({"file":name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"lines":len(data.splitlines()),"local_links":local})
(OUT/"document_link_check.json").write_text(json.dumps({"status":"READ-ONLY LINK CHECK; NOT REVIEW-GATE ACCEPTANCE","documents":checks},indent=2),encoding="utf-8")
missing=[{"file":c["file"],"link":l["link"]} for c in checks for l in c["local_links"] if not l["exists"]]
print(json.dumps({"wall_mask_mm":[round(w,4),round(h,4)],"floor_mask_mm":[round(fw,4),round(fl,4)],"extra_strip_mm":round(remaining-joint,4),"local_links_checked":sum(len(c["local_links"]) for c in checks),"missing_local_links":missing,"outputs":["evidence/mask_layout_study.json","evidence/mask_layout_study.png","evidence/document_link_check.json"]},indent=2))

