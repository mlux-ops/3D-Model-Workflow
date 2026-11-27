"""Preserve explicitly observed public surface references; no model operations."""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
import hashlib
import json
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
ITEMS = {
    "msi-cordova-avorio-iso.jpg": "https://cdn.msisurfaces.com/images/porcelainceramic/iso/cordova-avorio-porcelain-iso.jpg",
    "msi-tile-touch-display-flyer.pdf": "https://cdn.msisurfaces.com/files/flyers/tile-touch-display-flyer.pdf",
    "msi-tiletouch-surface-page.html": "https://www.msisurfaces.com/tiletouch/",
    "milestone-resources-page.html": "https://www.milestonetiles.com/pages/resources-landing-page",
}

records = []
for name, url in ITEMS.items():
    path = (EVIDENCE / name).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError("Evidence path outside assigned folder")
    row = {"file": str(path.relative_to(ROOT)), "url": url,
           "checked_utc": datetime.now(timezone.utc).isoformat()}
    try:
        if path.exists():
            data = path.read_bytes()
            row["status"] = "existing_preserved"
        else:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
                data = response.read(20_000_001)
                if len(data) > 20_000_000:
                    raise ValueError("Unexpected resource size")
                row["http_status"] = response.status
                row["content_type"] = response.headers.get("Content-Type")
            path.write_bytes(data)
            row["status"] = "downloaded"
        row["bytes"] = len(data)
        row["sha256"] = hashlib.sha256(data).hexdigest()
        if path.suffix == ".jpg":
            with Image.open(path) as img:
                row["pixels"] = list(img.size)
        if path.suffix == ".pdf":
            with fitz.open(path) as doc:
                row["pages"] = len(doc)
                row["extracted_text"] = "\n".join(p.get_text() for p in doc)
                if len(doc) == 1:
                    page = doc[0]
                    scale = min(1000 / page.rect.width, 1000 / page.rect.height)
                    preview = EVIDENCE / (path.stem + "-page-1.png")
                    page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).save(preview)
                    row["preview"] = str(preview.relative_to(ROOT))
    except Exception as exc:
        row.update(status="failed", error=str(exc))
    records.append(row)
    print(json.dumps({key: value for key, value in row.items() if key != "extracted_text"}), flush=True)

(EVIDENCE / "surface-resource-receipts-r03.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
if any(row["status"] == "failed" for row in records):
    raise SystemExit(1)
