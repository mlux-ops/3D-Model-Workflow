"""Render the two original SVG coordination diagrams for visual review only."""
from pathlib import Path
import json
import pymupdf

role = Path(__file__).resolve().parent
results = []
for name in ("NORTH_POWDER_ELEVATIONS", "SOUTH_POWDER_ELEVATIONS"):
    source = role / (name + ".svg")
    document = pymupdf.open(source)
    page = document[0]
    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False)
    output = role / (name + "_review.png")
    pixmap.save(output)
    results.append({"source": source.name, "preview": output.name, "width": pixmap.width, "height": pixmap.height})
    document.close()
(role / "ELEVATION_PREVIEW_RECEIPT.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
print(json.dumps(results))

