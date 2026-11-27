"""Capture exact scheduled Earth Lines source evidence for fair baseline review."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import re
import pymupdf
from PIL import Image

role = Path(__file__).resolve().parent
refs = role / "references"
assets = [
    ("elm_veraforma_earth_lines.webp", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6a79185711b5a04473ec0c84_earth-lines-glossy-pressed.webp"),
    ("elm_veraforma_catalog.pdf", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6a7911391a91a8112d5266a9_Vera%20Forma%20Catalog.pdf")
]
results = []
for name, url in assets:
    record = {"source_url": url, "name": name, "checked_date": "2026-11-22"}
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=30) as response:
            payload = response.read()
            record["content_type"] = response.headers.get("Content-Type")
        path = refs / name
        path.write_bytes(payload)
        record.update({"status": "OK", "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
        if path.suffix == ".pdf":
            document = pymupdf.open(path)
            texts = [page.get_text() for page in document]
            (refs / "elm_veraforma_catalog.txt").write_text("\n\f\n".join(texts), encoding="utf-8")
            record["page_count"] = len(document)
            selected = [i for i, text in enumerate(texts) if re.search(r"Earth|technical|thickness", text, re.I)][:4]
            record["preview_pages"] = []
            for i in selected:
                page = document[i]
                factor = min(800 / page.rect.width, 800 / page.rect.height)
                output = refs / ("elm_veraforma_catalog_p" + str(i + 1) + ".png")
                page.get_pixmap(matrix=pymupdf.Matrix(factor, factor), alpha=False).save(output)
                record["preview_pages"].append(output.name)
            document.close()
        else:
            with Image.open(path) as source:
                record["original_dimensions"] = list(source.size)
                preview = source.convert("RGB")
                preview.thumbnail((800, 800))
                review = refs / "elm_veraforma_earth_lines_review.jpg"
                preview.save(review, quality=90)
                record["review"] = review.name
    except Exception as exc:
        record.update({"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)})
    results.append(record)
(role / "EARTH_LINES_FETCH.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(json.dumps(results))

