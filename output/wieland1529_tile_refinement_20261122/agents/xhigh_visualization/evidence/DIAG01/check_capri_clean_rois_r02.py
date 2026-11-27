"""Read-only independent Capri marketing-image crop diagnostics; no shader or Blender authoring."""
from pathlib import Path
import json
import hashlib
import statistics
from PIL import Image, ImageDraw, ImageOps, ImageFont

root = Path("E:/Claude/3D-Model-Workflow")
outdir = root / "output/wieland1529_tile_refinement_20261122/agents/xhigh_visualization/evidence/DIAG01"
official = root / "output/wieland1529_tile_refinement_20261122/agents/xhigh_material_fidelity/DIAGNOSTIC_COLOR_ROI_EVIDENCE.json"
evidence = json.loads(official.read_text(encoding="utf-8"))
capri = next(x for x in evidence["entries"] if x["id"] == "N3_R04_B_CAPRI_OYSTER")
path = Path(capri["path"])
hash_actual = hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
assert hash_actual == capri["sha256"]

# Source coordinates only. New ROIs deliberately avoid the confirmed baked
# vertical joint in original ROI1 and horizontal joint in original ROI3.
proposed = [
    [1080, 545, 1240, 665],
    [580, 850, 960, 1000],
    [1520, 1145, 1880, 1190],
]
output = outdir / "DIAG01_CAPRI_ROI_REVIEW_R02.json"
contact = outdir / "DIAG01_CAPRI_ROI_CONTACT_R02.jpg"
source_map = outdir / "DIAG01_CAPRI_SOURCE_MAP_R02.jpg"
assert all(not x.exists() for x in (output,contact,source_map)), "Refuse output overwrite"

with Image.open(path) as inp:
    photo = inp.convert("RGB")
    assert photo.size == (2500,2500)
    display = ImageOps.contain(photo, (1000,1000))
    draw = ImageDraw.Draw(display)
    kx,ky = display.size[0]/photo.size[0], display.size[1]/photo.size[1]
    for j,roi in enumerate(proposed):
        x0,y0,x1,y1=roi
        draw.rectangle((x0*kx,y0*ky,x1*kx,y1*ky), outline=(230,0,0), width=4)
        draw.text((x0*kx,y0*ky-18), "NEW CLEAN CANDIDATE "+str(j+1),fill=(200,0,0), stroke_width=2,stroke_fill="white")
    display.save(source_map,quality=92)
    sheet=Image.new("RGB",(900,3*295),"white")
    pen=ImageDraw.Draw(sheet)
    font=ImageFont.truetype("arial.ttf", 22)
    records=[]
    for j,roi in enumerate(proposed):
        x0,y0,x1,y1=roi
        crop=photo.crop(tuple(roi))
        pixels=list(crop.getdata())
        med=tuple(int(statistics.median(p[ch] for p in pixels)) for ch in range(3))
        hexcode="#"+''.join(f"{c:02X}" for c in med)
        frame=ImageOps.contain(crop,(760,225))
        frame=ImageOps.expand(frame,border=3,fill="black")
        sheet.paste(frame,(20,j*295+42))
        pen.rectangle((790,j*295+60,870,j*295+140),fill=med)
        pen.text((20,j*295+8),f"Capri candidate ROI {j+1}: {roi} {hexcode}",font=font,fill="black")
        # Compare stripe-average spread to flag suspicious nearly-solid joint.
        grayscale=crop.convert("L")
        rows=[sum(grayscale.crop((0,y,grayscale.width,y+1)).getdata())/grayscale.width for y in range(grayscale.height)]
        cols=[sum(grayscale.crop((x,0,x+1,grayscale.height)).getdata())/grayscale.height for x in range(grayscale.width)]
        records.append({
           "roi": roi, "pixels": len(pixels), "medianSrgb8":list(med), "medianHex":hexcode,
           "row_mean_range":round(max(rows)-min(rows),2),
           "column_mean_range":round(max(cols)-min(cols),2),
           "screen_review_required":True,
        })
    sheet.save(contact,quality=95,subsampling=0)
new={
 "status":"PROVISIONAL_CLEAN_CANDIDATES_AWAITING_INDEPENDENT_WORKER19_REVIEW",
 "not_authorized_for_blender":True,
 "original_roi_evidence_sha256":hashlib.file_digest(official.open("rb"),"sha256").hexdigest(),
 "source_path":str(path),"source_sha256":hash_actual,"source_dimensions":[2500,2500],
 "confirmed_original_roi_faults":{"roi1":"vertical baked joint","roi3":"horizontal and vertical baked joints"},
 "new_rois":records,"contact_path":str(contact),"source_map_path":str(source_map),
 "source_identity":"Floor & Decor Capri Oyster 101487718 product marketing collage only",
 "color_claim":"uncalibrated website-photo medians, not physical tile albedo or a texture",
}
output.write_text(json.dumps(new,indent=2),encoding="utf-8")
print(json.dumps({"status":new["status"],"records":records,"paths":[str(output),str(contact),str(source_map)]}))
