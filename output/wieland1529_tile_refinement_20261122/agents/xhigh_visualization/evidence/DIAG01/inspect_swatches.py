"""Read-only source-photo ROI preview and independent robust RGB median check."""
from pathlib import Path
import hashlib, json
from PIL import Image, ImageOps, ImageDraw, ImageFont
from statistics import median

root = Path("E:/Claude/3D-Model-Workflow")
evidence = root / "output/wieland1529_tile_refinement_20261122/agents/xhigh_material_fidelity/DIAGNOSTIC_COLOR_ROI_EVIDENCE.json"
dest = root / "output/wieland1529_tile_refinement_20261122/agents/xhigh_visualization/evidence/DIAG01"
payload = json.loads(evidence.read_text(encoding="utf-8"))
font = ImageFont.truetype("arial.ttf", 22)
canvas = Image.new("RGB", (3 * 420, 3 * 285), "white")
results = []
for i, entry in enumerate(payload["entries"]):
    path = Path(entry["path"])
    h = hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
    assert h == entry["sha256"], (entry["id"], "SOURCE PHOTO HASH FAIL")
    with Image.open(path) as source:
        src = source.convert("RGB")
        assert src.size == tuple(entry["imageDimensions"]), entry["id"]
        for j, roi in enumerate(entry["roiResults"]):
            rect = tuple(roi["roi"])
            crop = src.crop(rect)
            # Median of all pixels by channel; deliberately not altering original photo.
            pixels = list(crop.getdata())
            medians = tuple(int(median([p[k] for p in pixels])) for k in range(3))
            assert medians == tuple(roi["medianSrgb8"]), (entry["id"], medians, roi["medianSrgb8"])
            tile = ImageOps.contain(crop, (390, 210))
            tile = ImageOps.expand(tile, border=2, fill="#111111")
            x, y = i * 420 + 15, j * 285 + 35
            canvas.paste(tile, (x, y))
            draw = ImageDraw.Draw(canvas)
            draw.rectangle((i * 420 + 15, j * 285 + 245, i * 420 + 95, j * 285 + 273), fill=tuple(medians))
            draw.text((i * 420 + 15, j * 285 + 5), entry["id"] + " ROI " + str(j+1), fill="black", font=font)
            draw.text((i * 420 + 110, j * 285 + 247), roi["medianHex"], fill="black", font=font)
            results.append({"id": entry["id"], "roi": list(rect), "medians": list(medians), "hash_ok": True, "local_photo_sha": h})
out = dest / "DIAG01_SOURCE_PHOTO_ROI_CONTACT.jpg"
assert not out.exists(), "Do not overwrite photo inspection output"
canvas.save(out, quality=94, subsampling=0)
report = dest / "DIAG01_SOURCE_PHOTO_MEDIAN_RECHECK.json"
assert not report.exists()
report.write_text(json.dumps({"roi_medians": results, "sheet": str(out), "not_color_calibrated": True}, indent=2), encoding="utf-8")
print(json.dumps({"status": "PASS", "roi_checks": len(results), "preview": str(out), "report": str(report)}))
