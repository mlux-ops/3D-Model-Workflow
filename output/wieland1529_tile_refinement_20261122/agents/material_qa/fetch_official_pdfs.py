"""Read official public tile PDFs into this QA folder; never opens a project model."""
from pathlib import Path
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
import pymupdf as fitz

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
SOURCES = {
    "tones": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/69a9ef220c900a43fb9cbaa0_Tones%20Spec%20Sheet.pdf",
    "haze": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/691faab1eeeab0bd67bf342c_Haze%20Catalog.pdf",
    "vera_forma": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6a7911391a91a8112d5266a9_Vera%20Forma%20Catalog.pdf",
}
OUT.mkdir(exist_ok=True)
receipts = []
for name, url in SOURCES.items():
    path = OUT / (name + ".pdf")
    item = {"name": name, "url": url, "observed_utc": datetime.now(timezone.utc).isoformat()}
    try:
        if path.exists():
            body = path.read_bytes()
            item["retrieval"] = "existing local evidence reused"
        else:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=20) as response:
                body = response.read(20000001)
                item["http_status"] = response.status
                item["content_type"] = response.headers.get("Content-Type", "")
            if len(body) > 20000000 or not body.startswith(b"%PDF"):
                raise ValueError("Response is not a PDF within the 20 MB evidence limit")
            path.write_bytes(body)
            item["retrieval"] = "downloaded official PDF"
        item.update(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
        with fitz.open(stream=body, filetype="pdf") as doc:
            item["pages"] = len(doc)
            text = "\n".join("PAGE " + str(i + 1) + "\n" + page.get_text() for i, page in enumerate(doc))
            (OUT / (name + ".txt")).write_text(text, encoding="utf-8")
        item["status"] = "readable"
    except Exception as exc:
        item["status"] = "error"
        item["error"] = type(exc).__name__ + ": " + str(exc)
    receipts.append(item)
    print(json.dumps(item))
(OUT / "official_pdf_receipts.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")
