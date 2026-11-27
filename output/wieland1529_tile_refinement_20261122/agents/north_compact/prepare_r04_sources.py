"""Download the exact Topo sources and preserve the reviewed r03 writing before revision."""
from pathlib import Path
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from PIL import Image
import pymupdf

ROOT = Path(__file__).resolve().parent
REF = ROOT / "references"
ARCHIVE = ROOT / "review_archive" / "r03"
ARCHIVE.mkdir(parents=True, exist_ok=True)
for name in ["SCHEMES.md", "SOURCES.md", "LAYOUT_DETAILS.md", "REVIEW_STATUS.md", "PRODUCT_HOLDS.md", "REVIEW_RESPONSE.md", "SOURCE_SELECTION.md"]:
    target = ARCHIVE / name
    if not target.exists():
        target.write_bytes((ROOT / name).read_bytes())

SOURCES = [(f"bottega_topo_{suffix}.jpg", f"https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100308549_{suffix}.jpg") for suffix in ["T", "01", "02"]]
def fetch(source):
    name, url = source
    target = REF / name
    rec = {"file": name, "url": url, "product_page": "https://store.porcelanosa.com/us/bottega-topo-47x47", "sku": "100308549"}
    try:
        if not target.exists():
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as response:
                data = response.read(12_000_001)
            if len(data) > 12_000_000:
                raise ValueError("Source exceeds bounded size")
            target.write_bytes(data)
        rec["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        rec["bytes"] = target.stat().st_size
        with Image.open(target) as im:
            rec["dimensions"] = list(im.size)
            im.thumbnail((900, 900))
            im.convert("RGB").save(REF / f"{target.stem}_900.jpg", quality=92)
        rec["status"] = "OK"
    except Exception as exc:
        rec["status"] = "ERROR"
        rec["error"] = f"{type(exc).__name__}: {exc}"
    return rec
with ThreadPoolExecutor(max_workers=3) as pool:
    records = list(pool.map(fetch, SOURCES))
(REF / "TOPO_SOURCES_R04.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
with pymupdf.open(REF / "porcelanosa_ceramic_2026.pdf") as doc:
    page = doc[11]
    clip = pymupdf.Rect(page.rect.width/2, 0, page.rect.width, page.rect.height/1.7)
    page.get_pixmap(matrix=pymupdf.Matrix(2.4, 2.4), clip=clip, alpha=False).save(REF / "bottega_topo_catalogue_detail.png")
print(json.dumps({"sources": records, "preserved_revision": "review_archive/r03"}, indent=2))
