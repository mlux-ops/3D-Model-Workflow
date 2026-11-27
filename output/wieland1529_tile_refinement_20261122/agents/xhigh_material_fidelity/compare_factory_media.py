"""Offline comparison of authoritative product-gallery files and small catalog."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

from PIL import Image
import numpy as np


HERE = Path(__file__).resolve().parent
DIR = HERE / "factory_face_evidence"
FILES = [DIR / f"fd_capri_{i}.jpg" for i in [1, 2, 3]]


def image_record(path: Path):
    with Image.open(path) as im:
        image = np.asarray(im.convert("RGB"), dtype=np.uint8)
    h, w, _ = image.shape
    # All three product photos display same isolated body in white canvas.
    # Explicit crop removes canvas for *analysis only*, never a shader asset.
    x0, x1 = round(w * .109), round(w * .888)
    y0, y1 = round(h * .307), round(h * .698)
    crop = image[y0:y1, x0:x1]
    return {
        "file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "size": [w, h], "interiorAnalyticalCrop": [x0+45, y0+45, x1-45, y1-45],
        "interior": crop[45:-45, 45:-45],
        "medianRgb": np.median(crop[45:-45, 45:-45].reshape(-1, 3), axis=0).tolist(),
    }


def main():
    records = [image_record(path) for path in FILES]
    comparisons = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            a = records[i]["interior"].astype(np.float32)
            b = records[j]["interior"].astype(np.float32)
            mae = float(np.mean(np.abs(a-b)))
            same_pixels = float(np.mean(np.all(a == b, axis=2)))
            comparisons.append({"a": records[i]["file"], "b": records[j]["file"], "meanAbsPerChannel": round(mae, 3), "fractionExactMatchingPixels": round(same_pixels, 7)})
    for r in records:
        r.pop("interior")
    pdf_result = {"path": str(DIR / "elm_cozy_catalog.pdf")}
    try:
        import fitz
        doc = fitz.open(pdf_result["path"])
        pdf_result["pages"] = len(doc)
        full = "\n".join(page.get_text() for page in doc)
        terms = ["Piemme", "Homey", "05222", "COZY", "Sage", "60X120", "60×120", "faces", "designs", "graphics"]
        pdf_result["termHits"] = {term: len(re.findall(re.escape(term), full, re.I)) for term in terms}
        lines = full.splitlines()
        pdf_result["sages"] = [" | ".join(lines[max(0, i-3):min(len(lines), i+4)])[:500] for i, line in enumerate(lines) if "sage" in line.lower()][:12]
        pdf_result["makerMentions"] = []
        for p in doc:
            tx = p.get_text()
            if re.search("piemme|homey", tx, re.I):
                segments = tx.splitlines()
                for i, line in enumerate(segments):
                    if re.search("piemme|homey", line, re.I):
                        pdf_result["makerMentions"].append({
                            "page": p.number + 1,
                            "term": line[:140],
                            "context": " | ".join(segments[max(0, i - 2):i + 3])[:340],
                        })
    except Exception as exc:
        pdf_result["error"] = type(exc).__name__ + ": " + str(exc)[:200]
    output = {"gallery": records, "galleryPairComparisons": comparisons, "elmCatalog": pdf_result}
    (HERE / "FACTORY_FACE_GALLERY_ANALYSIS.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2)[:12000])


if __name__ == "__main__":
    main()
