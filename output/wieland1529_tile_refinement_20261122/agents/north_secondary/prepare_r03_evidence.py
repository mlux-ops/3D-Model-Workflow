"""Preserve review R02 and capture official public evidence for North secondary R03."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import html
import json
import re
import shutil
from PIL import Image
import pymupdf

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
ARCHIVE = ROOT / "revisions" / "r02"
ARCHIVE.mkdir(parents=True, exist_ok=True)
snapshots = []
for name in ["SCHEMES.md", "SOURCES.md", "NATIVE_BASELINE.md", "REVIEW_RESPONSE.md", "NORTH_BATH_2_VISUAL_BRIEF.md", "NORTH_BATH_3_VISUAL_BRIEF.md", "build_visual_briefs.py", "visual_brief_receipt.json"]:
    src = ROOT / name
    dst = ARCHIVE / name
    if dst.exists():
        raise FileExistsError("Existing review snapshot: " + str(dst))
    shutil.copy2(src, dst)
    snapshots.append({"file": name, "sha256": hashlib.sha256(dst.read_bytes()).hexdigest()})
(ARCHIVE / "manifest.json").write_text(json.dumps(snapshots, indent=2), encoding="utf-8")
records = []
assets = [
    ("msi_cordova_commercial_board", "https://cdn.msisurfaces.com/files/flyers/cordova-commercial-board.pdf", "pdf"),
    ("msi_cordova_porcelain_flyer", "https://cdn.msisurfaces.com/files/flyers/cordova-porcelain-flyer.pdf", "pdf"),
    ("msi_cordova_avorio_iso", "https://cdn.msisurfaces.com/images/porcelainceramic/iso/cordova-avorio-porcelain-iso.jpg", "jpg"),
    ("msi_cordova_avorio_edge", "https://cdn.msisurfaces.com/images/porcelainceramic/edge/cordova-avorio-porcelain-edge.jpg", "jpg"),
]
for name, url, extension in assets:
    target = OUT / (name + "." + extension)
    try:
        if not target.exists():
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
                data = response.read()
            with target.open("xb") as handle:
                handle.write(data)
        data = target.read_bytes()
        record = {"name": name, "url": url, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "date": "2026-11-22"}
        if extension == "pdf":
            doc = pymupdf.open(target)
            text_parts, rendered = [], []
            for number, page in enumerate(doc, start=1):
                text_parts.append("PAGE " + str(number) + "\n" + page.get_text())
                page_name = name + "_p" + str(number) + ".png"
                page.get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4)).save(OUT / page_name)
                rendered.append(page_name)
            (OUT / (name + "_text.txt")).write_text("\n\n".join(text_parts), encoding="utf-8")
            record.update({"pages": len(doc), "rendered_pages": rendered})
            doc.close()
        else:
            with Image.open(target) as source:
                record["dimensions"] = list(source.size)
                review = source.convert("RGB")
                review.thumbnail((1100, 850))
                review.save(OUT / (name + "_review.jpg"), quality=92)
        record["status"] = "captured; actual visual review pending"
    except Exception as error:
        record = {"name": name, "url": url, "status": "unresolved", "error": str(error)}
    records.append(record)
    print(json.dumps({key: value for key, value in record.items() if key in ["name", "bytes", "pages", "dimensions", "status", "error"]}))
for color in ["clay", "grey"]:
    url = "https://www.elmsurfaces.com/product/cortar-" + color
    try:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
            body = html.unescape(response.read().decode("utf-8", errors="replace"))
        candidates = sorted(set(re.findall(r'https://[^\s"<>]+\.(?:jpg|jpeg|png|webp)(?:\?[^\s"<>]*)?', body)))
        candidates = [item for item in candidates if "cortar" in item.lower() or ("cut" in item.lower() and color in item.lower())]
        index = {"page": url, "candidates": candidates}
        (OUT / ("cortar_" + color + "_asset_urls.json")).write_text(json.dumps(index, indent=2), encoding="utf-8")
        print(json.dumps({"color": color, "candidate_count": len(candidates), "candidate_urls": candidates[:8]}))
    except Exception as error:
        records.append({"name": "cortar_" + color + "_page", "url": url, "status": "unresolved", "error": str(error)})
        print(json.dumps({"color": color, "error": str(error)}))
(OUT / "r03_capture_receipts.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
print(json.dumps({"review_snapshots": len(snapshots), "artifact_records": len(records)}))

