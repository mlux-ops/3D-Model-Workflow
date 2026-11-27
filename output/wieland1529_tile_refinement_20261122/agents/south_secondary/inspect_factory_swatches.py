"""Preserve and preview selected image URLs observed in manufacturer product HTML."""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
from PIL import Image
import hashlib
import json

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
ITEMS = {
    "milestone-dust-blue-face04.jpg": "https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGDUSTBLUE24X4804.jpg",
    "milestone-sand-face03.jpg": "https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGSAND24X4803.jpg",
    "milestone-sand-24x24-face09.jpg": "https://www.milestonetiles.com/cdn/shop/files/MILE_stone_UrbanLiving_Sand_24x24_09.jpg",
    "milestone-jasper-face04.jpg": "https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGJASPER24X4804.jpg",
    "milestone-tan-face06.jpg": "https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGTAN24X4806.jpg",
    "msi-soreno-taupe-24x48.jpg": "https://cdn.msisurfaces.com/images/porcelainceramic/soreno-taupe-porcelain-24x48.jpg",
    "msi-cordova-avorio-edge.jpg": "https://cdn.msisurfaces.com/images/porcelainceramic/edge/cordova-avorio-porcelain-edge.jpg",
}
records = []
for name, url in ITEMS.items():
    target = EVIDENCE / name
    row = {"file": name, "url": url, "checked_utc": datetime.now(timezone.utc).isoformat()}
    try:
        if target.exists():
            data = target.read_bytes()
            row["status"] = "existing_preserved"
        else:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
                data = response.read()
                row["http_status"] = response.status
            target.write_bytes(data)
            row["status"] = "downloaded"
        with Image.open(target) as original:
            row["pixel_size"] = list(original.size)
            preview = original.convert("RGB")
            preview.thumbnail((800, 800))
            preview.save(EVIDENCE / (target.stem + "-preview.jpg"), quality=93)
        row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    except Exception as exc:
        row.update(status="failed", error=str(exc))
    records.append(row)
    print(json.dumps(row), flush=True)
(EVIDENCE / "factory-swatch-receipts.json").write_text(json.dumps(records, indent=2), encoding="utf-8")

