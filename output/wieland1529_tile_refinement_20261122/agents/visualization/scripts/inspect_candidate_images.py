"""Read captured image metadata and test one observed layout repeat; no image or model edits."""
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source_candidates/r01"
receipt = json.loads((SOURCE / "image_capture.json").read_text(encoding="utf-8"))
output = SOURCE / "image_metadata_review.json"
assert not output.exists(), "Retain each evidence revision"
results = []
for asset in receipt["assets"]:
    if asset["status"] == "CAPTURE_FAILED":
        continue
    path = Path(asset["path"])
    content = path.read_bytes()
    assert hashlib.sha256(content).hexdigest() == asset["sha256"], "Captured bytes changed"
    with Image.open(path) as image:
        exif = image.getexif()
        orientation = exif.get(274, 1)
        result = {"id": asset["id"], "sha256": asset["sha256"], "encodedDimensions": list(image.size),
                  "exifOrientation": orientation,
                  "displayDimensions": list(reversed(image.size)) if orientation in (5, 6, 7, 8) else list(image.size),
                  "iccProfilePresent": bool(image.info.get("icc_profile")), "mode": image.mode,
                  "qualification": "Metadata and raw bytes only; not color calibration, physical size, face count, wet-use or approval evidence."}
        if asset["id"].startswith("msi_soreno_"):
            rgb = image.convert("RGB")
            # Visual inspection found a matching motif in upper and lower complete tiles.
            # Test the same interior pixel region over narrowly bounded vertical offsets.
            first = list(rgb.crop((300, 25, 775, 240)).getdata())
            best = None
            for offset in range(532, 542):
                second = list(rgb.crop((300, 25+offset, 775, 240+offset)).getdata())
                squares = sum((a-b)**2 for p, q in zip(first, second) for a, b in zip(p, q))
                error = math.sqrt(squares/(len(first)*3))
                if best is None or error < best["rgbRmse255"]:
                    best = {"verticalOffsetPixels": offset, "rgbRmse255": error}
            result["observedRepeatProbe"] = {"firstCropXYXY": [300, 25, 775, 240], "bestMatch": best,
                "qualification": "Interior raw pixel comparison of one visually suspected repeat. Does not enumerate physical product faces or create a usable texture."}
        results.append(result)
review = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "SOURCE_METADATA_REVIEW_NOT_MATERIAL_APPROVAL",
          "scriptSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "assets": results,
          "imagesModified": False, "mapsGenerated": False, "modelChanged": False}
output.write_text(json.dumps(review, indent=2, ensure_ascii=False), encoding="utf-8")
for row in results:
    print(json.dumps(row), flush=True)
