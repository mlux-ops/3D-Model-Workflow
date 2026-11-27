"""Capture public product sheets supporting unresolved North-bath material decisions."""
from pathlib import Path
import hashlib
import html
import json
import re
import shutil
import urllib.request
import pymupdf as fitz

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
DOCUMENTS = {
    "msi_soreno_static_flyer": "https://cdn.msisurfaces.com/files/flyers/soreno-porcelain-flyer.pdf",
    "msi_soreno_dcof_20250625": "https://cdn.msisurfaces.com/files/fact-sheet/pc/soreno-dcof.pdf",
    "piemme_homey_current_extract": "https://www.ceramiche-piemme.com/wp-content/uploads/Homey_Piemme_Generale.pdf",
}
receipts = []
for name, url in DOCUMENTS.items():
    target = OUT / (name + ".pdf")
    try:
        if not target.exists():
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=25) as response:
                data = response.read()
            with target.open("xb") as handle:
                handle.write(data)
        data = target.read_bytes()
        document = fitz.open(target)
        text = []
        pages = []
        for index, page in enumerate(document):
            page_text = page.get_text()
            text.append("PAGE " + str(index + 1) + "\n" + page_text)
            if "soreno" in name or "05218A" in page_text or "05222A" in page_text:
                image_path = OUT / (name + "_p" + str(index + 1) + ".png")
                page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6)).save(image_path)
                pages.append(image_path.name)
        (OUT / (name + "_text.txt")).write_text("\n\n".join(text), encoding="utf-8")
        receipt = {"name": name, "url": url, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "pages": len(document), "rendered_pages": pages, "date": "2026-11-22", "status": "captured; visual review pending"}
        document.close()
    except Exception as error:
        receipt = {"name": name, "url": url, "status": "unresolved", "error": str(error)}
    receipts.append(receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key in ("name", "bytes", "pages", "rendered_pages", "status", "error")}))

chalk_url = "https://www.elmsurfaces.com/product/cozy-chalk"
try:
    request = urllib.request.Request(chalk_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        content = html.unescape(response.read().decode("utf-8", errors="replace"))
    image_urls = sorted(set(re.findall(r'https://[^\s"<>]+\.(?:jpg|jpeg|png|webp)(?:\?[^\s"<>]*)?', content)))
    candidates = [url for url in image_urls if any(word in url.lower() for word in ("chalk", "05216", "05224"))]
    (OUT / "cozy_chalk_asset_urls.json").write_text(json.dumps({"page": chalk_url, "candidates": candidates}, indent=2), encoding="utf-8")
    print(json.dumps({"chalk_candidates": candidates[:10], "count": len(candidates)}))
except Exception as error:
    print(json.dumps({"chalk_page_error": str(error)}))
(OUT / "product_hold_receipts.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")
print(json.dumps({"pdftoppm_available": bool(shutil.which("pdftoppm")), "renderer_used": "PyMuPDF"}))

