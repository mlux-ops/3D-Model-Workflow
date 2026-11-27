"""Fetch explicitly listed public powder-room research references; never alter source models."""
from __future__ import annotations
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

ROLE_DIR = Path(__file__).resolve().parent
REF_DIR = ROLE_DIR / "references"
REF_DIR.mkdir(exist_ok=True)
ITEMS = [
    ("elm_plaster_espresso.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe75083158_elm-porcelain-tile-plaster-2.0-espresso.jpg"),
    ("elm_plaster_catalog.pdf", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6a3c24cce68a41cc1ae91c57_Plaster%202.0.pdf.pdf"),
    ("elm_carved_burgundy.png", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/69a9f66255f3f15a1e5352ee_burgundy_01.png"),
    ("elm_carved_catalog.pdf", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/69a9f86ed41b7664a1268c78_Carved%20Catalog.pdf"),
    ("elm_cortar_bone_reed.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665f59519272c80ac644fc37_Cortar%20Bone%20Reed.jpg"),
    ("porcelanosa_bottega_caliza_100280172.jpg", "https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100280172_T_1.jpg"),
    ("norm_residence_basin.jpg", "https://normcph.com/wp-content/uploads/2026/10/Norm-Architects_Amaliegade-Office_Jonas-Bjerre-Poulsen_44B-1.jpg"),
    ("fontan_bathrooms.html", "https://fontanarchitecture.com/bathroom-renovations-in-nyc/"),
    ("pacific_house.html", "https://alexanderand.co/projects/pacific-house"),
    ("isabella_grove.html", "https://robertsimeoniarchitects.com/projects/private/isabella-grove-house/")
]
try:
    from PIL import Image
except ImportError:
    Image = None

def fetch(item):
    name, url = item
    target = REF_DIR / name
    record = {"name": name, "url": url, "checked_date": "2026-11-22"}
    try:
        if target.exists():
            payload = target.read_bytes()
            record["retrieval"] = "existing local reference retained"
        else:
            req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(req, timeout=20) as response:
                payload = response.read(25 * 1024 * 1024 + 1)
                record["content_type"] = response.headers.get("Content-Type", "")
                record["final_url"] = response.url
            if len(payload) > 25 * 1024 * 1024:
                raise ValueError("Reference exceeds 25 MiB per-file limit")
            target.write_bytes(payload)
            record["retrieval"] = "downloaded"
        record["bytes"] = len(payload)
        record["sha256"] = hashlib.sha256(payload).hexdigest()
        record["path"] = str(target)
        if name.lower().endswith((".jpg", ".png")) and Image is not None:
            with Image.open(target) as img:
                record["original_dimensions"] = list(img.size)
                preview = img.convert("RGB")
                preview.thumbnail((800, 800))
                thumb = REF_DIR / (target.stem + "_review.jpg")
                preview.save(thumb, quality=92)
                record["review_path"] = str(thumb)
        record["status"] = "OK"
    except Exception as exc:
        record["status"] = "ERROR"
        record["error"] = type(exc).__name__ + ": " + str(exc)
    return record

with ThreadPoolExecutor(max_workers=3) as pool:
    records = list(pool.map(fetch, ITEMS))
receipt = {"status": "research inputs only; no final product acceptance", "pillow_available": Image is not None, "records": records}
(ROLE_DIR / "REFERENCE_FETCH.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"pillow_available": Image is not None, "results": [{k: r.get(k) for k in ("name", "status", "bytes", "error", "review_path")} for r in records]}, indent=2))
