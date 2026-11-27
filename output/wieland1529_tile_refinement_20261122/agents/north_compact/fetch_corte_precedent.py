"""Preserve one explicitly linked, public built-project photograph for review."""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
import hashlib
import json
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "references" / "corte_madera"
DEST.mkdir(parents=True, exist_ok=True)
URL = "https://aldenmillerinteriors.com/wp-content/uploads/28_Richardson_Miller_DelBalso-scaled.webp"
OUT = DEST / "28_Richardson_Miller_DelBalso-scaled.webp"
record = {
    "checked_utc": datetime.now(timezone.utc).isoformat(),
    "url": URL,
    "project_page": "https://aldenmillerinteriors.com/portfolio-items/corte-madera-powder-room/",
    "image_link_parent": "https://aldenmillerinteriors.com/portfolio-items/corte-madera-a-new-house-on-a-hill/",
    "credit_as_published": "Thibault Cartier",
    "source_processing": "Exact downloaded bytes; no edited/exported image.",
}
try:
    if OUT.exists():
        data = OUT.read_bytes()
        record["retrieval"] = "existing exact-named source retained"
    else:
        request = Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=45) as response:
            record["http_status"] = response.status
            data = response.read()
        OUT.write_bytes(data)
        record["retrieval"] = "downloaded direct public image linked under Powder Room"
    with Image.open(OUT) as source:
        record["dimensions_px"] = list(source.size)
        record["format"] = source.format
        record["mode"] = source.mode
        source.verify()
    record["file"] = str(OUT)
    record["bytes"] = len(data)
    record["sha256"] = hashlib.sha256(data).hexdigest()
    record["status"] = "source_saved_visual_review_pending"
except Exception as exc:
    record["status"] = "error"
    record["error"] = f"{type(exc).__name__}: {exc}"
(DEST / "SOURCE_RECEIPT.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(json.dumps(record, indent=2))
sys.exit(1 if record["status"] == "error" else 0)
