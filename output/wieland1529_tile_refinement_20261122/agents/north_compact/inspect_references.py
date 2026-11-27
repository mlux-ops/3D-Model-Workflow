"""Make readable inspection copies of downloaded primary-source evidence."""
from pathlib import Path
import json
import pymupdf as fitz
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent / "references"
pdfs = []
for path in sorted(ROOT.glob("*.pdf")):
    doc = fitz.open(path)
    text_parts = []
    records = []
    for index, page in enumerate(doc):
        content = page.get_text()
        text_parts.append(f"\n--- PDF PAGE {index + 1} ---\n{content}")
        record = {"page": index + 1, "textCharacters": len(content), "firstText": content[:220]}
        if len(doc) <= 16:
            scale = 800 / max(page.rect.width, page.rect.height)
            target = ROOT / f"{path.stem}_p{index + 1:02d}.png"
            page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).save(target)
            record["inspectionImage"] = target.name
        records.append(record)
    text_path = ROOT / (path.stem + "_text.txt")
    text_path.write_text("\n".join(text_parts), encoding="utf-8")
    pdfs.append({"file": path.name, "pages": len(doc), "textFile": text_path.name, "pageRecords": records})
    doc.close()

files = [
    ("cortar_bone_800.jpg", "ELM Cortar Bone - supplier swatch"),
    ("cortar_clay_800.jpg", "ELM Cortar Clay - supplier swatch"),
    ("cortar_bone_reed_800.jpg", "ELM Bone Reed - inspect image type"),
    ("bottega_antracita_800.jpg", "Porcelanosa Antracita - inspect image type"),
    ("norm_residence_bathroom_47_800.jpg", "Norm Residence - photo 47"),
    ("longwood_0859_800.jpg", "Longwood - photo 0859"),
    ("vipp_chimney_22_800.jpg", "Vipp Chimney Guesthouse - photo 22"),
]
sheet = Image.new("RGB", (800, 4 * 340), "#f1efea")
draw = ImageDraw.Draw(sheet)
for index, (name, caption) in enumerate(files):
    path = ROOT / name
    if not path.exists():
        continue
    x, y = (index % 2) * 400, (index // 2) * 340
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((380, 300))
        sheet.paste(im, (x + (400 - im.width) // 2, y + 8))
    draw.text((x + 10, y + 314), caption, fill="#1b2528")
sheet.save(ROOT / "source_inspection_contact.jpg", quality=92)
(ROOT / "PDF_INSPECTION.json").write_text(json.dumps(pdfs, indent=2), encoding="utf-8")
print(json.dumps({"pdfs": pdfs, "photoContact": "source_inspection_contact.jpg"}, indent=2))
