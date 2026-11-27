"""Download only the explicit public evidence URLs; write within this role folder."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
import hashlib
import importlib.util
import json

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "references"
DEST.mkdir(exist_ok=True)
ITEMS = [
    ("cortar_catalog.pdf", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d0d31d3c0948dcbe3488bf_Cortar%20Catalog%20%281%29.pdf"),
    ("cortar_bone_reed.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665f59519272c80ac644fc37_Cortar%20Bone%20Reed.jpg"),
    ("cortar_clay.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6658985c9e1b3e8a3f7c7c26_CUIT_CLAY_60X60_P48_%2072PP.jpg"),
    ("cortar_bone.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665897fced54da0f5d7a66cf_CUIT_BONE_60X60_P45_%2072PP.jpg"),
    ("bottega_antracita.jpg", "https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100307718_T.jpg"),
    ("norm_residence_bathroom_47.jpg", "https://normcph.com/wp-content/uploads/2026/10/Norm-Architects_Amaliegade-Office_Jonas-Bjerre-Poulsen_47.jpg"),
    ("longwood_0859.jpg", "https://studioprineas.com.au/wp-content/uploads/2020/04/191205EMPdarlingp-0859.jpg"),
    ("vipp_chimney_22.jpg", "https://cdn.sanity.io/images/o6at64gb/production/9b8374db2bda57ee30fb34c2cc2f3fc840752eb6-768x1024.jpg?auto=format&fit=max&q=85&w=1000"),
    ("praia_flyer.pdf", "https://cdn.msisurfaces.com/files/flyers/praia-porcelain-flyer.pdf"),
]

def fetch(item):
    name, url = item
    path = DEST / name
    record = {"file": name, "url": url, "retrievedDate": "2026-11-22"}
    try:
        if path.exists():
            data = path.read_bytes()
            record["download"] = "existing evidence retained"
        else:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as response:
                data = response.read(15_000_001)
                record["contentType"] = response.headers.get("Content-Type")
                record["responseUrl"] = response.url
            if len(data) > 15_000_000:
                raise ValueError("Evidence download exceeds 15MB bound")
            if path.suffix == ".pdf" and not data.startswith(b"%PDF"):
                raise ValueError("Expected PDF signature missing")
            if path.suffix == ".jpg" and not (data.startswith(b"\xff\xd8") or data.startswith(b"RIFF")):
                raise ValueError("Expected image signature missing")
            path.write_bytes(data)
            record["download"] = "saved"
        record.update({"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "status": "OK"})
        if path.suffix == ".jpg" and importlib.util.find_spec("PIL"):
            from PIL import Image
            with Image.open(path) as im:
                record["dimensions"] = list(im.size)
                im.convert("RGB").save(DEST / (path.stem + "_inspection.jpg"), quality=90)
                im.thumbnail((800, 800))
                im.convert("RGB").save(DEST / (path.stem + "_800.jpg"), quality=90)
    except Exception as exc:
        record.update({"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)})
    return record

with ThreadPoolExecutor(max_workers=3) as pool:
    results = list(pool.map(fetch, ITEMS))
(DEST / "SOURCE_DOWNLOADS.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
print(json.dumps({"dependencies": {name: importlib.util.find_spec(name) is not None for name in ["PIL", "fitz", "pypdf", "pdfplumber"]}, "downloads": results}, indent=2))
