"""Inspect downloaded reference PDFs and parse public reference-image metadata."""
from pathlib import Path
from html.parser import HTMLParser
import importlib.util
import json

role = Path(__file__).resolve().parent
refs = role / "references"
result = {"pdf_backends": {name: importlib.util.find_spec(name) is not None for name in ("fitz", "pypdf", "pdfplumber")}}
reader = None
if result["pdf_backends"]["fitz"]:
    import fitz
    result["pdfs"] = []
    for name in ("elm_plaster_catalog.pdf", "elm_carved_catalog.pdf"):
        with fitz.open(refs / name) as doc:
            pages = [p.get_text() for p in doc]
            (refs / (Path(name).stem + ".txt")).write_text("\n\f\n".join(pages), encoding="utf-8")
            result["pdfs"].append({"name": name, "pages": len(pages), "characters": sum(map(len, pages))})
            for i, p in enumerate(doc):
                if any(term in pages[i].lower() for term in ("technical", "espresso", "burgundy", "caliza")):
                    pix = p.get_pixmap(matrix=fitz.Matrix(min(800/p.rect.width, 800/p.rect.height),min(800/p.rect.width,800/p.rect.height)))
                    pix.save(refs / (Path(name).stem + "_p" + str(i+1) + ".png"))
elif result["pdf_backends"]["pypdf"]:
    from pypdf import PdfReader
    result["pdfs"] = []
    for name in ("elm_plaster_catalog.pdf", "elm_carved_catalog.pdf"):
        doc = PdfReader(refs / name)
        pages = [p.extract_text() or "" for p in doc.pages]
        (refs / (Path(name).stem + ".txt")).write_text("\n\f\n".join(pages), encoding="utf-8")
        result["pdfs"].append({"name": name, "pages": len(pages), "characters": sum(map(len, pages))})
class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images=[]
    def handle_starttag(self,tag,attrs):
        if tag != "img":
            return
        d=dict(attrs)
        self.images.append({k:v for k,v in d.items() if k in ("src","alt","data-src","srcset")})
target=refs/"pacific_house.html"
if target.exists():
    parser=Images()
    parser.feed(target.read_text(encoding="utf-8",errors="replace"))
    unique=[]
    seen=set()
    for item in parser.images:
        src=item.get("src") or item.get("data-src")
        if src and src not in seen:
            seen.add(src)
            unique.append(item)
    (role/"PACIFIC_IMAGES.json").write_text(json.dumps(unique,indent=2)+"\n",encoding="utf-8")
    result["pacific_images"]=[{"src":p.get("src"),"alt":p.get("alt")} for p in unique if "pacific" in json.dumps(p).lower()][:28]
(role/"INPUT_INSPECTION.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
print(json.dumps(result,indent=2))
