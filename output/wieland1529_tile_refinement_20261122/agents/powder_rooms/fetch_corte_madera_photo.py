"""Retrieve the exact public photograph linked by the designer's portfolio index."""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
import hashlib
import json
from PIL import Image

role=Path(__file__).resolve().parent
url="https://aldenmillerinteriors.com/wp-content/uploads/28_Richardson_Miller_DelBalso-scaled.webp"
receipt={"dateUtc":datetime.now(timezone.utc).isoformat(),"sourcePage":"https://aldenmillerinteriors.com/portfolio/kitchens-baths/","url":url,"credit":"Thibault Cartier; Alden Miller Interiors; project credits in SOURCES.md"}
try:
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=40) as response:
        raw=response.read()
    target=role/"references/corte_madera_powder.webp"
    target.write_bytes(raw)
    with Image.open(target) as source:
        receipt["dimensions"]=list(source.size)
        preview=source.convert("RGB")
        preview.thumbnail((900,1100))
        preview.save(role/"references/corte_madera_powder_review.jpg",quality=92)
    receipt.update({"status":"FETCHED_FOR_VISUAL_REVIEW","bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"path":str(target)})
except Exception as exc:
    receipt.update({"status":"RETRIEVAL_FAILED_NO_RETRY","error":type(exc).__name__+": "+str(exc)})
(role/"CORTE_MADERA_PHOTO_FETCH.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
print(json.dumps(receipt))
