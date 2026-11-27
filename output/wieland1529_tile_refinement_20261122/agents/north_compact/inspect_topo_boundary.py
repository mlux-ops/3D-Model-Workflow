"""Read source pixel profiles to bound Topo's canvas/face; never write or alter an image."""
from pathlib import Path
from PIL import Image
import hashlib
import json
import statistics

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "references" / "bottega_topo_T.jpg"
before = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
with Image.open(SOURCE) as im:
    dimensions = im.size
    mode = im.mode
    icc_present = bool(im.info.get("icc_profile"))
    exif_count = len(im.getexif())
    grey = im.convert("L")
    background = statistics.median([grey.getpixel(point) for point in [(30,30),(1890,30),(30,1410),(1890,1410)]])
    x_profile = [statistics.mean(grey.getpixel((x, y)) for y in range(240,1200,8)) for x in range(im.width)]
    y_profile = [statistics.mean(grey.getpixel((x, y)) for x in range(480,1440,8)) for y in range(im.height)]
    thresholds = []
    for deficit in [20, 30, 35, 40, 50]:
        xs = [x for x, value in enumerate(x_profile) if background-value >= deficit]
        ys = [y for y, value in enumerate(y_profile) if background-value >= deficit]
        thresholds.append({"backgroundLumaDeficit": deficit, "profileSpanInclusive": [min(xs),min(ys),max(xs),max(ys)],
                           "widthPixels": max(xs)-min(xs)+1, "heightPixels": max(ys)-min(ys)+1})
after = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
if before != after:
    raise ValueError("Source bytes unexpectedly changed")
result = {
    "source": SOURCE.name, "sourceUrl": "https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100308549_T.jpg",
    "productPage": "https://store.porcelanosa.com/us/bottega-topo-47x47", "sku": "100308549",
    "sha256": before, "dimensions": dimensions, "mode": mode, "iccProfilePresent": icc_present,
    "exifEntries": exif_count, "cornerBackgroundLuma": background, "profileThresholds": thresholds,
    "method": "Mean luma across central vertical/horizontal bands, excluding corner rounding. Threshold spans include a changing fraction of edge/shadow and are not physical tile calibration.",
    "sourceBytesUnchanged": True, "imageExportedOrEdited": False,
    "status": "BOUNDARY_INSPECTION_ONLY_NOT_A_RELEASED_TEXTURE",
    "holds": ["Decide actual face/canvas/bevel boundaries by independent source review.",
              "A threshold does not establish exact physical print scale, stock caliber or a color profile.",
              "No extra faces, normal/roughness maps, grain removal or image recoloring are created."]
}
(ROOT / "references" / "TOPO_BOUNDARY_INSPECTION.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps(result, indent=2))
