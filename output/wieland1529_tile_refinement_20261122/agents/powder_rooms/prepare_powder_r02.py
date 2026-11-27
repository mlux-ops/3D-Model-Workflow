"""Preserve the reviewed powder draft and fetch exact replacement-product references."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import shutil
from PIL import Image

role = Path(__file__).resolve().parent
archive = role / "revisions" / "r01b"
archive.mkdir(parents=True, exist_ok=True)
names = ["SCHEMES.md", "SOURCES.md", "PRESENTATION_DIRECTION.md", "REVIEW_HANDOFF.md", "SCHEME_MATRIX.json",
         "NORTH_POWDER_ELEVATIONS.svg", "SOUTH_POWDER_ELEVATIONS.svg", "MIRROR_EDGE_CONTROL.md"]
snapshots = []
for name in names:
    source = role / name
    target = archive / name
    if target.exists():
        raise RuntimeError("Refusing to overwrite archived revision: " + str(target))
    shutil.copy2(source, target)
    snapshots.append({"file": name, "source_path": str(source), "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
(archive / "ARCHIVE_RECEIPT.json").write_text(json.dumps({"date": "2026-11-22", "note": "Historical record; relative research links resolve from the original powder_rooms folder.", "files": snapshots}, indent=2) + "\n", encoding="utf-8")
assets = [
    ("elm_cortar_terra_face.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/66589875d38ecd1355db88f4_CUIT_TERRA_%2060X60_%20P47_%2072PP.jpg"),
    ("elm_cortar_terra_room.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67a65c805070a87e2cb0ab80_cortar-terra.jpg")
]
results = []
for name, url in assets:
    record = {"name": name, "source_url": url, "date": "2026-11-22"}
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            payload = response.read()
        source = role / "references" / name
        source.write_bytes(payload)
        record.update({"status": "OK", "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
        with Image.open(source) as bitmap:
            record["dimensions"] = list(bitmap.size)
            preview = bitmap.convert("RGB")
            preview.thumbnail((800, 800))
            target = source.with_name(source.stem + "_review.jpg")
            preview.save(target, quality=90)
            record["review"] = target.name
    except Exception as exc:
        record.update({"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)})
    results.append(record)
(role / "NORTH_B_REPLACEMENT_FETCH.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"archive_files": len(snapshots), "replacement_references": results}))

