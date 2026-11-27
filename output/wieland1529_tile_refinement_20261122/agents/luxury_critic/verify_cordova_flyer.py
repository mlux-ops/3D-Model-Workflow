"""Inspect the exact public Cordova flyer behind a newly observed source conflict."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import pymupdf

root = Path(__file__).resolve().parent
dest = root / "evidence" / "cordova_flyer_check"
dest.mkdir(parents=True, exist_ok=True)
url = "https://cdn.msisurfaces.com/files/flyers/cordova-porcelain-flyer.pdf"
pdf = dest / "cordova-porcelain-flyer.pdf"
if pdf.exists():
    data = pdf.read_bytes()
    status = "preserved existing bytes"
else:
    with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
        data = response.read()
        status = response.status
    pdf.write_bytes(data)
document = pymupdf.open(stream=data, filetype="pdf")
pages = []
for number in range(len(document)):
    target = dest / f"page_{number+1:02d}.png"
    page = document[number]
    page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False).save(target)
    pages.append({"page": number + 1, "image": str(target), "text": page.get_text()})
receipt = {"url": url, "http_status_or_cache": status, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "pages": pages}
(dest / "RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"source": url, "bytes": len(data), "sha256": receipt["sha256"], "pages": len(pages), "images": [x["image"] for x in pages]}, indent=2))
