"""Read research sources and create small inspection previews within this role."""
from pathlib import Path
import importlib.util
import re
import json

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
available = {name: importlib.util.find_spec(name) is not None for name in ["PIL", "pypdf", "fitz"]}
print(json.dumps({"available_modules": available}))
if available["pypdf"]:
    from pypdf import PdfReader
    reader = PdfReader(EVIDENCE / "elm-metra-catalog.pdf")
    pages = [page.extract_text() or "" for page in reader.pages]
    (EVIDENCE / "elm-metra-catalog.txt").write_text("\n".join(f"PAGE {i+1}\n{text}" for i, text in enumerate(pages)), encoding="utf-8")
    print(json.dumps({"catalog_pages": len(pages), "matching_pages": [i+1 for i,text in enumerate(pages) if any(term in text.lower() for term in ["dust blue", "technical", "matte", "60x120"])]}))
elif available["fitz"]:
    import fitz
    doc = fitz.open(EVIDENCE / "elm-metra-catalog.pdf")
    pages = [page.get_text() for page in doc]
    (EVIDENCE / "elm-metra-catalog.txt").write_text("\n".join(f"PAGE {i+1}\n{text}" for i, text in enumerate(pages)), encoding="utf-8")
    print(json.dumps({"catalog_pages": len(pages), "matching_pages": [i+1 for i,text in enumerate(pages) if "dust blue" in text.lower()]}))
if available["PIL"]:
    from PIL import Image
    for path in EVIDENCE.glob("*.jpg"):
        if path.stem.endswith("-preview"):
            continue
        with Image.open(path) as im:
            original = im.size
            im.thumbnail((800,800))
            target = path.with_name(path.stem + "-preview.jpg")
            im.convert("RGB").save(target, quality=92)
            print(json.dumps({"source":path.name,"original_size":original,"preview":target.name,"preview_size":im.size}))
html = (EVIDENCE / "elm-metra-dust-blue.html").read_text(encoding="utf-8")
urls = sorted(set(re.findall(r'https://cdn\.prod\.website-files\.com/[^\s"<>]+?\.(?:jpg|png|jpeg|webp|avif)', html)))
(EVIDENCE / "elm-image-url-index.json").write_text(json.dumps(urls, indent=2), encoding="utf-8")
print(json.dumps({"elm_image_urls": urls[:35]}, ensure_ascii=False))
