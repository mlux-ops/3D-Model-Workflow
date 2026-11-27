"""Independent Capri ROI correction and first-party photo crosscheck.

Original source and original v1 receipt are read-only; this script creates
separate v2 evidence files only under the worker-19 folder. The drawn images
are review overlays, NEVER source textures or manufacturer face files.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIGINAL_PATH = ROOT / "north_secondary/evidence/capri_oyster_product.jpg"
ORIGINAL_URL = (
    "https://i8.amplience.net/i/flooranddecor/"
    "101487718_capri-oyster-matte-porcelain-tile_display?fmt=auto&qlt=85"
)
ORIGINAL_SHA256 = "f49281a6bd0723d8b60003ae406877bcb3760faed33cc04fb97ec0b3be193e16"
V1_PATH = HERE / "DIAGNOSTIC_COLOR_ROI_EVIDENCE.json"
V2_JSON = HERE / "DIAG01_CAPRI_ROI_V2_RECEIPT.json"
V2_CONTACT_PNG = HERE / "DIAG01_CAPRI_ROI_V2_CONTACT.png"
V2_CONTACT_JPG = HERE / "DIAG01_CAPRI_ROI_V2_CONTACT.jpg"
V2_GALLERY_CONTACT_JPG = HERE / "DIAG01_CAPRI_GALLERY_V2_CONTACT.jpg"

# Rectangles are [left, top, right, bottom), original 2500x2500 pixel space.
# All lie well inside three different full physical tile interiors, based on
# direct visual inspection of the staggered-tile photo.
COLLAGE_ROIS = [
    {
        "name": "R1",
        "rect": [545, 238, 1015, 555],
        "tile_extent_approximate": [370, 141, 1412, 728],
        "tile_zone": "row 2 central body",
    },
    {
        "name": "R2",
        "rect": [1315, 845, 1835, 1105],
        "tile_extent_approximate": [1070, 728, 2110, 1249],
        "tile_zone": "row 3 center body",
    },
    {
        "name": "R3",
        "rect": [875, 1390, 1505, 1615],
        "tile_extent_approximate": [724, 1250, 1768, 1771],
        "tile_zone": "row 4 center body",
    },
]
OLD_ROIS = [
    {"name": "V1-R1", "rect": [1060, 535, 1470, 675], "reason": "vertical baked grout near right"},
    {"name": "V1-R2", "rect": [580, 850, 960, 1000], "reason": "not disqualified by current visual complaint"},
    {"name": "V1-R3", "rect": [1510, 1140, 1910, 1280], "reason": "horizontal baked grout near bottom"},
]
GALLERY = [
    {
        "name": "official-gallery-1",
        "path": HERE / "factory_face_evidence/fd_capri_1.jpg",
        "url": "https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_1?fmt=jpg&qlt=85",
        "sha256": "c6c73e16d4b856fb5f263580bafb8b562bd9dc45208061d8f463ea97b53d6000",
        "roi": [760, 1010, 1700, 1430],
    },
    {
        "name": "official-gallery-2",
        "path": HERE / "factory_face_evidence/fd_capri_2.jpg",
        "url": "https://i8.amplience.net/i/flooranddecor/101487718_2?fmt=jpg&qlt=85",
        "sha256": "073d8154af3c37c7e5938028b868be946cafce01515eaab5fa0922e5460197fc",
        "roi": [760, 1010, 1700, 1430],
    },
    {
        "name": "official-gallery-3",
        "path": HERE / "factory_face_evidence/fd_capri_3.jpg",
        "url": "https://i8.amplience.net/i/flooranddecor/101487718_3?fmt=jpg&qlt=85",
        "sha256": "089b3182ef45515f832725df09c7311b2c2f1d50eb3e54bc6d214b8fde5c7379",
        "roi": [760, 1010, 1700, 1430],
    },
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def verified(path: Path, expected: str) -> Image.Image:
    actual = sha256(path)
    if actual != expected:
        raise RuntimeError(f"Source changed: {path}, actual {actual}, expected {expected}")
    im = Image.open(path)
    im.load()
    if im.size != (2500, 2500):
        raise RuntimeError(f"Unexpected image dimensions {im.size} for {path}")
    return im.convert("RGB")


def lab(rgb: np.ndarray) -> list[float]:
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    xyz = lin @ np.array(
        [[0.4124564, 0.3575761, 0.1804375],
         [0.2126729, 0.7151522, 0.0721750],
         [0.0193339, 0.1191920, 0.9503041]]
    ).T
    xyz /= np.array([0.95047, 1., 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz),
                 xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return [float(round(x, 3)) for x in [
        116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])
    ]]


def rect_metrics(image: Image.Image, rect: list[int]) -> dict:
    x0, y0, x1, y1 = rect
    if not (0 <= x0 < x1 <= image.width and 0 <= y0 < y1 <= image.height):
        raise RuntimeError(f"Invalid ROI {rect}")
    arr = np.asarray(image.crop(tuple(rect)), dtype=np.uint8)
    flat = arr.reshape(-1, 3)
    med = [int(x) for x in np.rint(np.median(flat, axis=0))]
    avg = [round(float(x), 2) for x in np.mean(flat, axis=0)]
    std = [round(float(x), 2) for x in np.std(flat, axis=0)]
    return {
        "rect": rect, "pixels": int((x1 - x0) * (y1 - y0)),
        "medianSrgb8": med, "medianHex": "#" + "".join(f"{c:02X}" for c in med),
        "meanSrgb": avg, "stdSrgb": std,
        "medianLabD65": lab(np.array(med)),
    }


def font(size: int, bold: bool = False):
    options = [
        Path("C:/Windows/Fonts/seguisb.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/calibri.ttf"),
    ]
    for path in options:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_contact(image: Image.Image, entries: list[dict], *, title: str,
                 caption: str, labels: list[str], path: Path) -> None:
    # Preserve the original full 2500x2500 bitmap in memory; draw on a copy.
    # Coordinate grid is 1:1 original pixels before assembling the contact.
    colors = [(235, 67, 67), (17, 132, 143), (139, 77, 206)]
    body = image.copy()
    draw = ImageDraw.Draw(body)
    for entry, color in zip(entries, colors):
        rect = entry["rect"]
        draw.rectangle(rect, outline=(255, 255, 255), width=12)
        draw.rectangle(rect, outline=color, width=6)
        label = entry["name"] + " " + str(rect)
        txt_w = int(draw.textlength(label, font=font(42, True)))
        x = min(rect[0], body.width - txt_w - 16)
        y = max(2, rect[1] - 61)
        draw.rounded_rectangle((x-7, y-3, x+txt_w+10, y+51), radius=10, fill=(255, 255, 255))
        draw.text((x, y), label, font=font(42, True), fill=color)

    contact = Image.new("RGB", (3700, 2780), (250, 250, 248))
    d = ImageDraw.Draw(contact)
    d.text((40, 23), title, fill=(15, 26, 31), font=font(55, True))
    d.text((40, 85), "ORIGINAL COLLAGE 2500x2500 px, boxes in exact pixel coordinates", fill=(40, 56, 63), font=font(33))
    contact.paste(body, (45, 155))
    crop_x, card_w, card_h = 2610, 1020, 795
    for i, (entry, color, subtitle) in enumerate(zip(entries, colors, labels)):
        top = 155 + i * 810
        rec = entry["rect"]
        d.rounded_rectangle((crop_x, top, crop_x + card_w, top + card_h), radius=18, fill=(255, 255, 255), outline=color, width=5)
        d.text((crop_x + 24, top + 19), f'{entry["name"]}  {rec}', fill=color, font=font(39, True))
        d.text((crop_x + 24, top + 70), subtitle, fill=(37, 51, 58), font=font(31))
        crop = image.crop(tuple(rec))
        # Scale uniformly without changing the source's aspect.
        crop.thumbnail((card_w - 54, 565), Image.Resampling.LANCZOS)
        contact.paste(crop, (crop_x + 28, top + 125))
        d.text((crop_x + 24, top + 704), f'Median: {entry["medianHex"]}  |  Source photograph only', fill=(43, 54, 60), font=font(31))
        d.rectangle((crop_x + card_w - 100, top + 690, crop_x + card_w - 33, top + 758), fill=tuple(entry["medianSrgb8"]), outline=(50, 60, 70), width=2)
    d.text((45, 2690), caption, fill=(70, 52, 50), font=font(29, True))
    contact.save(path, optimize=True)
    if path.suffix.lower() == ".png":
        contact.save(V2_CONTACT_JPG, quality=94, optimize=True, subsampling=0)


def draw_gallery(images: list[Image.Image], entries: list[dict]) -> None:
    output = Image.new("RGB", (3600, 2540), (251, 251, 250))
    d = ImageDraw.Draw(output)
    d.text((30, 20), "CAPRI / independent FIRST-PARTY product gallery crosscheck", font=font(48, True), fill=(15, 26, 31))
    d.text((30, 85), "Three different 2500x2500 retailer photos, each with a white canvas around the product", font=font(29), fill=(40, 49, 56))
    colors = [(215, 82, 48), (14, 134, 151), (145, 75, 199)]
    for i, (image, entry, color) in enumerate(zip(images, entries, colors)):
        left = 35 + 1190 * i
        top = 150
        thumb = image.copy()
        dd = ImageDraw.Draw(thumb)
        dd.rectangle(entry["rect"], outline=(255, 255, 255), width=17)
        dd.rectangle(entry["rect"], outline=color, width=10)
        thumb = thumb.resize((1125, 1125), Image.Resampling.LANCZOS)
        output.paste(thumb, (left, top))
        d.text((left, top + 1140), f'{entry["name"]}  {entry["medianHex"]}', font=font(40, True), fill=color)
        d.text((left, top + 1195), f'ROI {entry["rect"]}', font=font(30), fill=(27, 39, 44))
        crop = image.crop(tuple(entry["rect"]))
        crop.thumbnail((1095, 520), Image.Resampling.LANCZOS)
        output.paste(crop, (left + 15, top + 1255))
        d.text((left, top + 1795), 'Actual tile interior; white presentation border excluded', font=font(25), fill=(42, 58, 65))
        d.text((left, top + 1840), entry["sha256"][:28] + "...", font=font(25), fill=(42, 58, 65))
    d.text((30, 2460), "GALLERY IMAGES ARE PHOTOGRAPHS, NOT VERIFIED FACTORY TEXTURE FACES; NO PRODUCT/LOT COLOR CALIBRATION.", font=font(27, True), fill=(80, 47, 41))
    output.save(V2_GALLERY_CONTACT_JPG, quality=93, subsampling=0, optimize=True)


def main() -> None:
    original = verified(ORIGINAL_PATH, ORIGINAL_SHA256)
    v1_hash_before = sha256(V1_PATH)
    v1 = json.loads(V1_PATH.read_text(encoding="utf-8"))
    old = next(e for e in v1["entries"] if e["id"] == "N3_R04_B_CAPRI_OYSTER")
    assert [r["roi"] for r in old["roiResults"]] == [x["rect"] for x in OLD_ROIS]

    collage_entries = []
    for data in COLLAGE_ROIS:
        tile = data["tile_extent_approximate"]
        x0, y0, x1, y1 = data["rect"]
        margins = [x0 - tile[0], y0 - tile[1], tile[2] - x1, tile[3] - y1]
        if min(margins) < 95:
            raise RuntimeError(f"Insufficient conservative visual-grout margin {data['name']}: {margins}")
        metrics = rect_metrics(original, data["rect"])
        collage_entries.append({
            **data, **metrics, "visualTileBoundaryMarginsApproxPx": margins,
            "visualSourceCategory": "original photo tile-interior swatch, no detected grout or outer background in selected crop",
        })

    collage_de = [
        round(float(np.linalg.norm(np.array(e["medianLabD65"]) -
                                   np.array(collage_entries[0]["medianLabD65"]))), 3)
        for e in collage_entries[1:]
    ]
    gallery_images, gallery_entries = [], []
    for data in GALLERY:
        im = verified(data["path"], data["sha256"])
        gallery_images.append(im)
        gallery_entries.append({
            "name": data["name"], "url": data["url"],
            "sha256": data["sha256"], "path": str(data["path"]),
            "imageDimensions": [2500, 2500],
            "classification": "separate Floor & Decor isolated-body retail PHOTO; clean inner swatch, but NOT factory texture face",
            **rect_metrics(im, data["roi"]),
        })
    gallery_de = [
        round(float(np.linalg.norm(np.array(e["medianLabD65"]) -
                                   np.array(gallery_entries[0]["medianLabD65"]))), 3)
        for e in gallery_entries[1:]
    ]
    compare_all = collage_entries + gallery_entries
    all_de = [
        round(float(np.linalg.norm(np.array(e["medianLabD65"]) -
                                   np.array(collage_entries[0]["medianLabD65"]))), 3)
        for e in compare_all
    ]
    # Numerical repeatability is an uncertainty flag, never manufacturer face verification.
    consistent = max(all_de) <= 5.0
    receipt = {
        "scope": "correct prior Capri SOURCE-PHOTO ROI evidence; never a physical calibration or native map",
        "createdUtc": datetime.now(timezone.utc).isoformat(),
        "supersedesWithoutOverwriting": str(V1_PATH),
        "v1ReceiptSha256": v1_hash_before,
        "v1Correction": {
            "withdrawnClaim": "All 3 v1 rectangles are joint-free tile interiors.",
            "v1Invalid": [
                {"roi": OLD_ROIS[0]["rect"], "reason": OLD_ROIS[0]["reason"]},
                {"roi": OLD_ROIS[2]["rect"], "reason": OLD_ROIS[2]["reason"]},
            ],
            "v1Unflagged": OLD_ROIS[1]["rect"],
            "caution": "Equal #EAE5E2 medians did not detect grout contamination; ROI cleanliness requires visible crop inspection."
        },
        "collage": {
            "sourceUrl": ORIGINAL_URL, "path": str(ORIGINAL_PATH),
            "sha256": ORIGINAL_SHA256, "dimensionsPx": [2500, 2500],
            "selectedOriginalPixelRects": collage_entries,
            "deltaE76VsFirstCollageMedian": collage_de,
            "countVisualGroutFreeCrops": len(collage_entries),
            "visualBoundingZonesApproximateNotProductMeasurements": True
        },
        "retailerPhotoCrosscheck": {
            "purpose": "photographic color stability across three separate first-party isolated tile presentations",
            "photoRecords": gallery_entries,
            "deltaE76VsFirstGalleryMedian": gallery_de,
            "galleryAndCollageCompared": "No factory lot or exposure equivalence; comparison is diagnostic only"
        },
        "allSixDeltaE76VsFirstCollage": all_de,
        "consistencyThresholdDeltaE76": 5.0,
        "consistencyScreen": "PROVISIONAL_PHOTO_COLOR_ONLY" if consistent else "COLOR_UNCERTAIN_STOP",
        "manufacturerFaceCountVerified": 0,
        "physicalColorCalibration": "NONE",
        "advice": "Source-color proxy only if actual images visually grout-free and prime agrees; no release or photoreal PASS",
        "artifacts": [str(V2_CONTACT_PNG), str(V2_CONTACT_JPG), str(V2_GALLERY_CONTACT_JPG)],
    }
    V2_JSON.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    draw_contact(
        original,
        collage_entries,
        title="CAPRI OYSTER / corrected v2 original-photo regions",
        caption="ROIS ARE INSIDE VISIBLE BODIES; OLD V1 R1 + R3 HAD BAKED GROUT. NO FACTORY FACE/RENDER CLAIM.",
        labels=["Source collage / upper tile interior", "Source collage / center tile interior", "Source collage / lower tile interior"],
        path=V2_CONTACT_PNG
    )
    draw_gallery(gallery_images, gallery_entries)
    assert sha256(V1_PATH) == v1_hash_before, "v1 receipt was modified unexpectedly"
    print(json.dumps({
        "originalSha256": ORIGINAL_SHA256,
        "v1ReceiptUnmodifiedSha256": v1_hash_before,
        "collageRois": [{"name": x["name"], "rect": x["rect"], "median": x["medianHex"],
                         "tileBoundaryMarginsApproxPx": x["visualTileBoundaryMarginsApproxPx"]} for x in collage_entries],
        "collageDeltaE76": collage_de,
        "galleryMedians": [{"name": x["name"], "sha": x["sha256"], "rect": x["rect"], "hex": x["medianHex"]} for x in gallery_entries],
        "galleryDeltaE76": gallery_de,
        "allSixDeltaE76VsCollage": all_de,
        "status": receipt["consistencyScreen"],
        "artifacts": receipt["artifacts"],
    }, indent=2))


if __name__ == "__main__":
    main()
