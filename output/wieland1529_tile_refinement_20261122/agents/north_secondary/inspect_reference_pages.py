"""Inspect named public reference pages and catalog without touching source models."""
from pathlib import Path
import html
import json
import re
import urllib.request

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
OUT.mkdir(exist_ok=True)
PAGES = {
    "cozy_sage_page": "https://www.elmsurfaces.com/product/cozy-sage",
    "cozy_dove_page": "https://www.elmsurfaces.com/product/cozy-dove",
    "archipelago_page": "https://normcph.com/project/archipelago-house/",
    "aperture_page": "https://www.studiomcw.co.uk/projects/aperture-house/",
    "archipelago_bath_gallery": "https://www.archdaily.com/952022/the-archipelago-house-norm-architects/5fbcf1af63c017d62c000982-the-archipelago-house-norm-architects-photo",
}
PDFS = {
    "elm_cozy_catalog": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d4d9f26a25c2ab98adf106_Cozy%20Catalog.pdf",
    "elm_cozy_sage_spec": "https://assets-global.website-files.com/6508c8490fee3dfe75080d5e/65ba74cb92ebbc08d1d185e9_ELM%20SPEC%20-%20COZY%20SAGE.pdf",
}

def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()

records = []
for name, url in PAGES.items():
    try:
        text = html.unescape(fetch(url).decode("utf-8", errors="replace"))
        urls = list(dict.fromkeys(re.findall(r'https?://[^\s<>"\']+\.(?:jpg|jpeg|png)(?:\?[^\s<>"\']*)?', text, flags=re.I)))
        record = {"name": name, "url": url, "image_urls": urls, "status": "read"}
        print(json.dumps({"name": name, "total_image_urls": len(urls), "status": "asset URLs saved to page_asset_index.json"}))
    except Exception as error:
        record = {"name": name, "url": url, "error": str(error), "status": "unresolved"}
        print(json.dumps(record))
    records.append(record)

for name, url in PDFS.items():
    try:
        target = OUT / (name + ".pdf")
        if not target.exists():
            data = fetch(url)
            with target.open("xb") as handle:
                handle.write(data)
        record = {"name": name, "url": url, "file": str(target), "bytes": target.stat().st_size, "status": "downloaded"}
        try:
            import fitz
            doc = fitz.open(target)
            texts = []
            for page_number, page in enumerate(doc):
                page_text = page.get_text()
                texts.append("PAGE " + str(page_number + 1) + "\n" + page_text)
                if name == "elm_cozy_sage_spec" or any(word in page_text.lower() for word in ("sage", "dove", "technical")):
                    scale = min(800 / page.rect.width, 800 / page.rect.height)
                    page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).save(OUT / (name + "_p" + str(page_number + 1) + ".png"))
            (OUT / (name + "_text.txt")).write_text("\n\n".join(texts), encoding="utf-8")
            record.update({"pages": len(doc), "text": str(OUT / (name + "_text.txt")), "status": "downloaded and extracted"})
            doc.close()
        except ImportError:
            record["render_status"] = "PyMuPDF unavailable; retained exact PDF for later review"
        print(json.dumps(record))
    except Exception as error:
        record = {"name": name, "url": url, "error": str(error), "status": "unresolved"}
        print(json.dumps(record))
    records.append(record)

(OUT / "page_asset_index.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
