"""Prepare small source-verification excerpts from already downloaded evidence."""
from pathlib import Path
import json
import re
import hashlib
import pymupdf

ROOT = Path(__file__).resolve().parent / "references"
gallery = ROOT / "precedent_galleries"
records = json.loads((gallery / "INDEX.json").read_text(encoding="utf-8"))
chosen = {"norm_17.jpg", "norm_18.jpg", "norm_19.jpg", "longwood_12.jpg", "magnolia_02.jpg", "magnolia_03.jpg", "magnolia_04.jpg", "magnolia_05.jpg", "vipp_03.jpg"}
selected = []
for rec in records:
    if rec["file"] in chosen:
        rec["sha256"] = hashlib.sha256((gallery / rec["file"]).read_bytes()).hexdigest()
        selected.append(rec)
(ROOT / "SELECTED_PHOTOGRAPHS.json").write_text(json.dumps(selected, indent=2), encoding="utf-8")
print(json.dumps({"selected_photographs": len(selected), "manifest": "references/SELECTED_PHOTOGRAPHS.json"}, indent=2))

with pymupdf.open(ROOT / "porcelanosa_ceramic_2026.pdf") as doc:
    notes = []
    for index, page in enumerate(doc):
        body = page.get_text()
        if re.search(r"\b(matt|matte|lappato|symbols|simbolog[ií]a|matt-gloss)\b", body, re.I):
            matches = []
            for match in re.finditer(r"\b(matt|matte|lappato|symbols|simbolog[ií]a|matt-gloss)\b", body, re.I):
                matches.append(body[max(0, match.start()-70):match.end()+140])
            notes.append({"page": index+1, "excerpts": matches[:10]})
            if index == 168 or re.search(r"symbols|simbolog[ií]a", body, re.I):
                (ROOT / f"porcelanosa_symbols_p{index+1:03d}.txt").write_text(body, encoding="utf-8")
                scale = min(1200 / page.rect.width, 1200 / page.rect.height)
                page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).save(ROOT / f"porcelanosa_symbols_p{index+1:03d}.png")
    (ROOT / "BOTTEGA_SYMBOL_SEARCH.json").write_text(json.dumps(notes, indent=2), encoding="utf-8")
    page = doc[11]
    clip = pymupdf.Rect(0, 0, page.rect.width/2, page.rect.height/1.7)
    page.get_pixmap(matrix=pymupdf.Matrix(2.4, 2.4), clip=clip, alpha=False).save(ROOT / "bottega_catalogue_detail.png")
print(json.dumps({"symbol_search_pages": [r["page"] for r in notes]}, indent=2))
