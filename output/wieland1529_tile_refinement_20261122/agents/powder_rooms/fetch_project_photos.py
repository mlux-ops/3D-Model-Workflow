"""Download observed project-photo URLs for internal visual research and build a contact sheet."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps, ImageDraw
import hashlib, json, math, io

role=Path(__file__).resolve().parent
refs=role/"references"
pacific=json.loads((role/"PACIFIC_IMAGES.json").read_text(encoding="utf-8"))
items=[]
for item in pacific:
    src=item.get("src") or item.get("data-src","")
    if "/projects/pacific-house/" in src and "-plan" not in src and src.lower().endswith(".jpg"):
        name="pacific_"+src.rsplit("/",1)[-1]
        items.append((name,urljoin("https://alexanderand.co",src)))
items += [
    ("isabella_grove_powder.webp","https://estliving.com/wp-content/uploads/2022/09/est-living-isabella-grove-robert-simeoni-01.webp"),
    ("isabella_grove_entry.webp","https://estliving.com/wp-content/uploads/2022/09/est-living-isabella-grove-robert-simeoni-03.webp"),
    ("fontan_green_powder.jpg","https://fontanarchitecture.com/wp-content/uploads/2020/03/Color-Drenching-a-Modern-Bathroom.jpg")
]
def fetch(item):
    name,url=item
    target=refs/name
    rec={"name":name,"source_url":url,"retrieved_date":"2026-11-22"}
    try:
        if target.exists():
            data=target.read_bytes()
        else:
            with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=20) as r:
                data=r.read(20*1024*1024+1)
            if len(data)>20*1024*1024: raise ValueError("Reference too large")
            target.write_bytes(data)
        with Image.open(io.BytesIO(data)) as image:
            rec["dimensions"]=list(image.size)
            preview=image.convert("RGB")
            preview.thumbnail((800,800))
            preview_path=refs/(target.stem+"_review.jpg")
            preview.save(preview_path,quality=92)
        rec.update(status="OK",bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),review_path=str(preview_path))
    except Exception as exc:
        rec.update(status="ERROR",error=type(exc).__name__+": "+str(exc))
    return rec
with ThreadPoolExecutor(max_workers=3) as pool:
    records=list(pool.map(fetch,items))
contact_records=[r for r in records if r["status"]=="OK" and r["name"].startswith("pacific_")]
if contact_records:
    sheet=Image.new("RGB",(800,math.ceil(len(contact_records)/4)*200),(247,246,243))
    draw=ImageDraw.Draw(sheet)
    for i,r in enumerate(contact_records):
        image=Image.open(r["review_path"])
        image.thumbnail((184,168))
        x=(i%4)*200+(200-image.width)//2
        y=(i//4)*200+6
        sheet.paste(image,(x,y))
        draw.text(((i%4)*200+8,(i//4)*200+177),r["name"].replace("pacific_pacific-house-","Photo "),fill=(30,30,30))
    sheet.save(refs/"pacific_contact_review.jpg",quality=92)
(role/"PROJECT_PHOTO_FETCH.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"images_downloaded":sum(r["status"]=="OK" for r in records),"errors":[r for r in records if r["status"]=="ERROR"],"contact_sheet":"references/pacific_contact_review.jpg"},indent=2))
