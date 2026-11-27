from pathlib import Path
import hashlib, json, urllib.request
from PIL import Image

here = Path(__file__).resolve().parent
out = here / "evidence"
url = "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665f5a267300f4d7d54139e3_Cortar%20Bone%20Ribbed.jpg"
request = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"})
with urllib.request.urlopen(request, timeout=30) as response:
    data = response.read(12000000)
target = out / "bone_ribbed_reference.jpg"
target.write_bytes(data)
with Image.open(target) as im:
    size = list(im.size)
    preview = im.convert("RGB")
    preview.thumbnail((1000,1000))
    preview.save(out / "bone_ribbed_reference_preview.jpg", quality=93)
receipt = {"url":url,"path":str(target),"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"dimensions_px":size,"scope":"Exact public product reference; visual profile evidence, not a dimensioned face or wet-use approval"}
(out/"bone_ribbed_reference_receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print(json.dumps({"file":target.name,"bytes":len(data),"dimensions_px":size,"sha256":receipt["sha256"]}))

