"""Fetch the newly discovered public Cortar catalog and inspect relevant pages."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import re
import pymupdf

role = Path(__file__).resolve().parent
refs = role / "references"
url = "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d0d31d3c0948dcbe3488bf_Cortar%20Catalog%20%281%29.pdf"
record = {"checked_date": "2026-11-22", "source_url": url}
try:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        payload = response.read()
        record["content_type"] = response.headers.get("Content-Type")
        record["final_url"] = response.geturl()
    source = refs / "elm_cortar_catalog.pdf"
    source.write_bytes(payload)
    record.update({"status": "OK", "file": source.name, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
    document = pymupdf.open(source)
    texts = [page.get_text() for page in document]
    (refs / "elm_cortar_catalog.txt").write_text("\n\f\n".join(texts), encoding="utf-8")
    record["page_count"] = len(document)
    selected = [i for i, text in enumerate(texts) if re.search(r"Reed|thickness|technical|installation|Bone", text, re.I)]
    previews = []
    for i in selected:
        page = document[i]
        factor = min(800 / page.rect.width, 800 / page.rect.height)
        image = page.get_pixmap(matrix=pymupdf.Matrix(factor, factor), alpha=False)
        target = refs / ("elm_cortar_catalog_p" + str(i + 1) + ".png")
        image.save(target)
        previews.append({"page": i + 1, "file": target.name})
    record["preview_pages"] = previews
    document.close()
except Exception as exc:
    record.update({"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)})
(role / "CORTAR_CATALOG_FETCH.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(json.dumps(record))

