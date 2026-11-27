"""Make bounded contact previews of unmodified packed source bytes for visual audit."""
from pathlib import Path
import hashlib
import json
import struct
import textwrap
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parents[1]
records={}
for unit in ("North","South"):
    data=json.loads((ROOT/"evidence/r01"/f"{unit}-surface-supplement.json").read_text(encoding="utf-8"))
    for image in data["imageExports"]:
        key=image["sha256"]
        if key in records:
            records[key]["units"].append(unit)
            continue
        path=Path(image["path"])
        content=path.read_bytes()
        assert hashlib.sha256(content).hexdigest()==key
        with Image.open(path) as source:
            row={**image,"units":[unit],"encodedFormat":source.format,"encodedMode":source.mode,"encodedPixelSize":list(source.size)}
        if content.startswith(b"\x89PNG\r\n\x1a\n"):
            width,height,bit_depth,color_type,compression,filter_method,interlace=struct.unpack(">IIBBBBB",content[16:29])
            row["pngHeader"]={"width":width,"height":height,"bitsPerChannel":bit_depth,"colorType":color_type}
        records[key]=row
rows=sorted(records.values(),key=lambda row:row["name"])
folder=ROOT/"evidence/r01/map-review"
folder.mkdir(exist_ok=True)
font=ImageFont.load_default(size=16)
small=ImageFont.load_default(size=13)
sheets=[]
for start in range(0,len(rows),4):
    group=rows[start:start+4]
    sheet=Image.new("RGB",(760,620),(245,245,241))
    draw=ImageDraw.Draw(sheet)
    draw.text((20,12),f"r01 packed tile source audit | sheet {start//4+1}",font=font,fill=(20,20,20))
    for index,row in enumerate(group):
        col=index%2;line=index//2
        x=20+col*370;y=45+line*280
        draw.rectangle((x,y,x+350,y+264),fill=(255,255,255),outline=(205,205,200))
        with Image.open(row["path"]) as source:
            preview=ImageOps.contain(source.convert("RGB"),(330,188),method=Image.Resampling.LANCZOS)
        sheet.paste(preview,(x+(350-preview.width)//2,y+8+(188-preview.height)//2))
        labels=textwrap.wrap(row["name"],width=38)[:2]
        labels.append(f"{row['encodedPixelSize'][0]} x {row['encodedPixelSize'][1]} | {row['encodedFormat']} | {row['colorSpace']}")
        for line_index,label in enumerate(labels):
            draw.text((x+8,y+202+line_index*18),label,font=small,fill=(30,30,30))
        row["contactSheet"]=f"map-sources-{start//4+1:02d}.jpg"
    destination=folder/f"map-sources-{start//4+1:02d}.jpg"
    assert not destination.exists()
    sheet.save(destination,quality=95)
    sheets.append(str(destination))
output=ROOT/"evidence/r01/source-map-review.json"
assert not output.exists()
output.write_text(json.dumps({"status":"SOURCE_BYTES_INVENTORIED; VISUAL_REVIEW_PENDING","maps":rows,"contactSheets":sheets,
                             "processing":"Contact previews only: proportional downsampling and RGB display conversion. Original packed bytes untouched.",
                             "faceCountLimit":"A unique packed bitmap is not proof of a distinct manufacturer tile face or an adequate face set."},indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"uniquePackedBitmaps":len(rows),"contactSheets":sheets,"allSourceBytesHashVerified":True},ensure_ascii=False))
for row in rows:
    print(json.dumps({key:row[key] for key in ("name","encodedPixelSize","encodedFormat","encodedMode","colorSpace","units")},ensure_ascii=False))
