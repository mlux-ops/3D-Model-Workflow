"""Preserve public manufacturer leads without asserting an Elm SKU crosswalk."""
from pathlib import Path
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent / "references"
SOURCES = [
    ("living_cuit_catalogue_2026.pdf", "https://livingceramics.com/wp-content/uploads/2019/09/Cuit-Cat-EdII-2026-1.pdf", [5, 6]),
    ("living_cuit_9mm_0526.pdf", "https://livingceramics.com/wp-content/uploads/2022/09/TECHNICAL-DATA-SHEET-EN-Cuit-9mm-1.pdf", [1]),
    ("living_cuit_bone_reed.webp", "https://livingceramics.com/wp-content/uploads/2022/09/Cuit_Bone_Reed_Livingceramics.webp", []),
    ("living_cuit_bone.webp", "https://livingceramics.com/wp-content/uploads/2022/09/Cuit_Bone_Livingceramics.webp", []),
]

def fetch(source):
    name, url, pages = source
    target = ROOT / name
    rec = {"file": name, "url": url, "identity_status": "Livingceramics source verified; equivalence to Elm Cortar and Elm order code not confirmed"}
    try:
        if not target.exists():
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as response:
                data = response.read(30_000_001)
            if len(data) > 30_000_000:
                raise ValueError("Source above bounded size")
            if name.endswith(".pdf") and not data.startswith(b"%PDF"):
                raise ValueError("Unexpected PDF content")
            target.write_bytes(data)
        rec["bytes"] = target.stat().st_size
        rec["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        if name.endswith(".pdf"):
            with pymupdf.open(target) as doc:
                rec["pages"] = len(doc)
                (ROOT / f"{target.stem}_text.txt").write_text("\n\n".join(f"PAGE {i+1}\n{page.get_text()}" for i, page in enumerate(doc)), encoding="utf-8")
                for number in pages:
                    page = doc[number-1]
                    scale = min(1000/page.rect.width, 1000/page.rect.height)
                    page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).save(ROOT / f"{target.stem}_p{number:02d}.png")
        else:
            with Image.open(target) as im:
                rec["dimensions"] = list(im.size)
                im.thumbnail((900, 900))
                im.convert("RGB").save(ROOT / f"{target.stem}_900.jpg", quality=92)
        rec["status"] = "OK"
    except Exception as exc:
        rec["status"] = "ERROR"
        rec["error"] = f"{type(exc).__name__}: {exc}"
    return rec

with ThreadPoolExecutor(max_workers=3) as pool:
    records = list(pool.map(fetch, SOURCES))
(ROOT / "CORTAR_LINEAGE.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
print(json.dumps(records, indent=2))
