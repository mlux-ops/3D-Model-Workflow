"""Read-only color-proxy audit. No Blender / model / texture files altered.

ROI rectangles are original pixel coordinates [x0,y0,x1,y1], exclusive end.
Output is a numerical PHOTO RGB observation, not a measured product color.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ENTRIES = [
    {
        "id": "CURRENT_TONES_EMERALD",
        "path": ROOT / "visualization/evidence/r01/packed-tile-sources/2db3b55be321_0_Tones_Emerald_BaseColor.png",
        "expected_sha256": "2db3b55be321c4cadf5a0fcb6bc569ff5c5ba64c7315afb14bfc4a8f0b19dd10",
        "source": "r01 immutable packed Tones_Emerald_BaseColor.png",
        "rois": [
            [60, 320, 196, 720],
            [60, 860, 196, 1260],
            [60, 1400, 196, 1800],
        ],
    },
    {
        "id": "N3_R04_A_COZY_SAGE",
        "path": ROOT / "north_secondary/evidence/elm_cozy_sage.jpg",
        "expected_sha256": "22a62893789291a80c4f0facd6ab340513e63e24ffd6dcddb5727c4fc2650fdb",
        "source": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba7457ee7ce56a61bb1a1f_05222_COZY_SAGE_NR_60x120.jpg",
        "rois": [
            [1750, 760, 2750, 1360],
            [600, 760, 1600, 1360],
            [3100, 760, 4100, 1360],
        ],
    },
    {
        "id": "N3_R04_B_CAPRI_OYSTER",
        "path": ROOT / "north_secondary/evidence/capri_oyster_product.jpg",
        "expected_sha256": "f49281a6bd0723d8b60003ae406877bcb3760faed33cc04fb97ec0b3be193e16",
        "source": "https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_display?fmt=auto&qlt=85",
        "rois": [
            [1060, 535, 1470, 675],
            [580, 850, 960, 1000],
            [1510, 1140, 1910, 1280],
        ],
    },
]


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as reader:
        for block in iter(lambda: reader.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def srgb_to_lab(rgb: np.ndarray) -> list[float]:
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    xyz = lin @ np.array([
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ]).T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return [float(round(v, 3)) for v in (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))]


def main() -> None:
    output = {"purpose": "uncalibrated source-image color observations only", "whitePoint": "D65 assumed sRGB", "metric": "CIELAB deltaE76 across ROI median sRGB", "entries": []}
    for entry in ENTRIES:
        source = entry["path"]
        actual_sha = sha(source)
        if actual_sha != entry["expected_sha256"]:
            raise RuntimeError(f"SHA changed for {entry['id']}: {actual_sha}")
        with Image.open(source) as im:
            full = np.asarray(im.convert("RGB"), dtype=np.uint8)
        rows = []
        for box in entry["rois"]:
            x0, y0, x1, y1 = box
            if not (0 <= x0 < x1 <= full.shape[1] and 0 <= y0 < y1 <= full.shape[0]):
                raise RuntimeError(f"invalid ROI for {entry['id']}: {box}")
            patch = full[y0:y1, x0:x1]
            median = [int(x) for x in np.rint(np.median(patch.reshape(-1, 3), axis=0))]
            rows.append({"roi": box, "pixels": int((x1 - x0) * (y1 - y0)), "medianSrgb8": median, "medianHex": "#" + "".join(f"{v:02X}" for v in median), "labFromMedianSrgb": srgb_to_lab(np.array(median))})
        first = np.array(rows[0]["labFromMedianSrgb"])
        deltas = [float(round(np.linalg.norm(np.array(r["labFromMedianSrgb"]) - first), 3)) for r in rows[1:]]
        # <=5 is a screen for consistency within this photo, not a product acceptance limit.
        status = "PROVISIONAL_PHOTO_COLOR_ONLY" if max(deltas) <= 5.0 else "COLOR_UNCERTAIN_STOP"
        output["entries"].append({"id": entry["id"], "path": str(source), "source": entry["source"], "sha256": actual_sha, "imageDimensions": [int(full.shape[1]), int(full.shape[0])], "roiResults": rows, "deltaE76VsPrimary": deltas, "largestDeltaE76VsPrimary": max(deltas), "internalPhotoStatus": status, "physicalCalibration": "NONE; no supplied lot or controlled illuminant"})
    output["collectiveDiagnosticStatus"] = "COLOR_UNCERTAIN_STOP" if any(e["internalPhotoStatus"] == "COLOR_UNCERTAIN_STOP" for e in output["entries"]) else "THREE_PHOTO_SWATCHES_PROVISIONAL_ONLY"
    (HERE / "DIAGNOSTIC_COLOR_ROI_EVIDENCE.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"collectiveStatus": output["collectiveDiagnosticStatus"], "swatches": [{"name": e["id"], "primary": e["roiResults"][0]["medianHex"], "alternatives": [x["medianHex"] for x in e["roiResults"][1:]], "dE76": e["deltaE76VsPrimary"], "status": e["internalPhotoStatus"]} for e in output["entries"]]}, indent=2))


if __name__ == "__main__":
    main()
