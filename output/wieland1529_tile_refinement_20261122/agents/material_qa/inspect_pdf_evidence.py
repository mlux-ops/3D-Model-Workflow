"""Render only the technical pages from already downloaded public product PDFs."""
from pathlib import Path
import json
import pymupdf
ROOT = Path(__file__).resolve().parent / "evidence"
selected = {"tones": [1], "haze": [3, 13, 14], "vera_forma": [8]}
for name, pages in selected.items():
    with pymupdf.open(ROOT / (name + ".pdf")) as doc:
        for number in pages:
            page = doc[number - 1]
            scale = min(2.0, 1800 / page.rect.width)
            dest = ROOT / (name + "_p" + str(number).zfill(2) + ".png")
            page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).save(dest)
            print(json.dumps({"file": dest.name, "page": number, "width_limit": 1800}))
