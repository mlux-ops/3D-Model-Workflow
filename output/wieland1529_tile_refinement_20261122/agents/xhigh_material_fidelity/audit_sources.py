"""Read-only verification of captured product photos and immutable r01 review JPEGs.

Creates only bounded review contact sheets and a factual JSON receipt in this
reviewer's own directory; leaves all source files untouched.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SOURCES = HERE.parent / "visualization" / "source_candidates" / "r01"
BASELINE = ROOT / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "review"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def contact_pages(items: list[dict]) -> list[str]:
    pages = []
    for start in range(0, len(items), 4):
        subset = items[start : start + 4]
        page = Image.new("RGB", (1480, 1180), "#f7f7f6")
        draw = ImageDraw.Draw(page)
        draw.text((32, 16), f"Captured manufacturer/source references: {start+1}-{start+len(subset)} of {len(items)}", fill="#222222")
        for i, entry in enumerate(subset):
            x = 24 + (i % 2) * 740
            y = 60 + (i // 2) * 552
            with Image.open(SOURCES / "originals" / f"{entry['id']}.jpg") as raw:
                pic = ImageOps.exif_transpose(raw).convert("RGB")
                pic.thumbnail((696, 482), Image.Resampling.LANCZOS)
                page.paste(pic, (x + (696 - pic.width) // 2, y + (482 - pic.height) // 2))
            draw.text((x + 12, y + 487), entry["id"], fill="#222222")
            draw.text((x + 12, y + 510), f"{entry['size'][0]} x {entry['size'][1]} | {entry['sha256'][:16]} | {entry['type']}", fill="#444444")
        out = HERE / f"captured-reference-contact-{len(pages)+1:02d}.jpg"
        page.save(out, "JPEG", quality=88)
        pages.append(out.name)
    return pages


def main() -> None:
    capture = json.loads((SOURCES / "image_capture.json").read_text(encoding="utf-8"))
    manifest = json.loads((BASELINE / "review-manifest.json").read_text(encoding="utf-8"))
    assets = []
    failures = []
    for expected in capture["assets"]:
        path = SOURCES / "originals" / f"{expected['id']}.jpg"
        if not path.exists():
            failures.append(f"missing source {expected['id']}")
            continue
        got = sha256_file(path)
        with Image.open(path) as im:
            dimensions = [im.width, im.height]
        same = got.lower() == expected["sha256"].lower() and dimensions == [expected["width"], expected["height"]]
        if not same:
            failures.append(f"source mismatch {expected['id']}")
        assets.append({
            "id": expected["id"],
            "type": "JPEG",
            "size": dimensions,
            "bytes": path.stat().st_size,
            "sha256": got,
            "hashAndDimensionMatchCapture": same,
            "page": expected["observedOnPage"],
            "sourceUrl": expected["url"],
            "captureDateUtc": expected["dateUtc"],
        })
    views = []
    for entry in manifest["finalViews"]:
        path = BASELINE / entry["relativePath"]
        if not path.exists():
            failures.append(f"missing review {entry['relativePath']}")
            continue
        got = sha256_file(path)
        with Image.open(path) as im:
            dimensions = [im.width, im.height]
        same = got.lower() == entry["sha256"].lower()
        if not same:
            failures.append(f"review hash mismatch {entry['relativePath']}")
        views.append({
            "unit": entry["unit"], "label": entry["label"],
            "path": entry["relativePath"], "sha256": got,
            "hashMatchesManifest": same, "size": dimensions,
        })
    contacts = contact_pages(assets)
    receipt = {
        "scope": "read-only source verification; not physical material certification",
        "captureReceipt": str(SOURCES / "image_capture.json"),
        "baselineManifest": str(BASELINE / "review-manifest.json"),
        "sourceCount": len(assets),
        "galleryCount": len(views),
        "sourceHashMatches": sum(x["hashAndDimensionMatchCapture"] for x in assets),
        "galleryHashMatches": sum(x["hashMatchesManifest"] for x in views),
        "problems": failures,
        "contactSheets": contacts,
        "assets": assets,
        "gallery": views,
    }
    (HERE / "SOURCE_AND_GALLERY_READBACK.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt[key] for key in ("sourceCount", "sourceHashMatches", "galleryCount", "galleryHashMatches", "problems", "contactSheets")}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
