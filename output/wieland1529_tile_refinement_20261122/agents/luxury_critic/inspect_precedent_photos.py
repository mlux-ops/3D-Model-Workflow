"""Download explicit public precedent photographs for internal visual criticism."""
import hashlib
import io
import json
import math
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
OUT.mkdir(exist_ok=True)
manifest_name = sys.argv[1] if len(sys.argv) > 1 else "BENCHMARK_PHOTOS.json"
if Path(manifest_name).name != manifest_name:
    raise ValueError("Manifest must be in the critic folder")
suffix = "-r02" if manifest_name != "BENCHMARK_PHOTOS.json" else ""
records = json.loads((ROOT / manifest_name).read_text(encoding="utf-8"))
results = []
for item in records:
    name = item["id"]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("Invalid reference identifier")
    target = OUT / (name + ".source")
    try:
        if target.exists():
            data = target.read_bytes()
            method = "existing"
        else:
            request = urllib.request.Request(item["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=25) as response:
                data = response.read(12 * 1024 * 1024 + 1)
            if len(data) > 12 * 1024 * 1024:
                raise ValueError("Reference exceeds 12 MiB limit")
            method = "downloaded"
        with Image.open(io.BytesIO(data)) as original:
            original.load()
            dimensions = list(original.size)
            fmt = original.format
            preview = original.convert("RGB")
            preview.thumbnail((1000, 1000))
            preview.save(OUT / (name + ".jpg"), quality=92)
        if not target.exists():
            target.write_bytes(data)
        results.append(dict(item, status="OK", method=method, bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), dimensions=dimensions, original_format=fmt))
    except Exception as error:
        results.append(dict(item, status="ERROR", error=str(error)))
    print(json.dumps({key: results[-1][key] for key in ("id", "status", "dimensions", "error") if key in results[-1]}, ensure_ascii=True), flush=True)

columns = 3
tile_w, tile_h = 264, 252
sheet = Image.new("RGB", (columns * tile_w, math.ceil(len(results) / columns) * tile_h), "#efede7")
draw = ImageDraw.Draw(sheet)
for index, record in enumerate(results):
    x, y = index % columns * tile_w, index // columns * tile_h
    if record["status"] == "OK":
        with Image.open(OUT / (record["id"] + ".jpg")) as im:
            im.thumbnail((tile_w - 16, tile_h - 34))
            sheet.paste(im, (x + (tile_w - im.width) // 2, y + 5))
    draw.text((x + 8, y + tile_h - 26), record["id"] + " | " + record["status"], fill="#202020")
sheet.save(OUT / ("reference-contact" + suffix + ".jpg"), quality=92)
receipt = {"checked_at_utc": datetime.now(timezone.utc).isoformat(), "purpose": "Internal precedent review, not design production or texture sourcing", "records": results}
(OUT / ("PHOTO_RECEIPT" + suffix + ".json")).write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps({"successful": sum(r["status"] == "OK" for r in results), "errors": sum(r["status"] != "OK" for r in results), "contact_sheet": str(OUT / ("reference-contact" + suffix + ".jpg"))}), flush=True)

