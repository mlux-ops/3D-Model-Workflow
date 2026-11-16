"""Compare prime's pre/post 1533 roof review captures without accessing Unreal.

Reads screenshots from prime-owned folders, creates audit outputs only here.
The numerical result is a descriptive image-statistic check, not a material or
source-fidelity certificate.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PRE = ROOT / "previews" / "1533_roof_repaired_saved_realtime.jpg"
POST = ROOT / "pilot_postfix" / "1533_roof_post_xy_atlas_pilot_realtime.0000.png"
PREVIEW = ROOT / "previews" / "1533_roof_post_xy_atlas_pilot.jpg"


def metadata(path):
    data = path.read_bytes()
    with Image.open(path) as img:
        width, height = img.size
        mode = img.mode
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data), "width": width, "height": height, "mode": mode,
            "modified_utc": datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()}


def roof_roi_metric(path):
    with Image.open(path) as original:
        # Normalized center of large roof plane, avoiding foreground obstruction,
        # parapet and brick edges; aligns same approximate view before/after.
        im = original.convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)
    bounds = (326, 219, 548, 364)
    roi = im.crop(bounds)
    rgb = np.asarray(roi, dtype=np.float32)
    mono = np.asarray(roi.convert("L"), dtype=np.float32)
    column_average = mono.mean(axis=0)
    # The low-pass removes camera/lighting gradients. This statistic reports
    # small-scale vertical-striping energy only, without setting a hard gate.
    width = 31
    padded = np.pad(column_average, (width // 2, width // 2), mode="reflect")
    smooth = np.convolve(padded, np.ones(width, dtype=np.float32)/width, mode="valid")
    return {"roi_normalized_at_960x540": list(bounds),
            "mean_luma_8bit": round(float(mono.mean()), 3),
            "luma_sd_8bit": round(float(mono.std()), 3),
            "column_mean_sd_8bit": round(float(column_average.std()), 4),
            "detrended_column_mean_sd_8bit": round(float((column_average - smooth).std()), 4),
            "detrended_column_mean_cv": round(float((column_average - smooth).std()/max(float(mono.mean()), 1)), 6),
            "mean_rgb": [round(float(v), 2) for v in rgb.mean(axis=(0,1))]}


details = {"pre_capture": metadata(PRE), "post_capture": metadata(POST),
           "post_preview": metadata(PREVIEW), "roi_pre": roof_roi_metric(PRE),
           "roi_post": roof_roi_metric(POST)}

with Image.open(POST) as original:
    full = original.convert("RGB")
    full.resize((1400, 788), Image.Resampling.LANCZOS).save(
        HERE / "1533_post_xy_fullframe_private_QA.jpg", quality=87, optimize=True)
    full.crop((410, 360, 1110, 700)).save(
        HERE / "1533_post_xy_native_roof_crop_private_QA.jpg", quality=94, optimize=True)

(HERE / "1533_roof_post_xy_image_stats.json").write_text(
    json.dumps(details, indent=2), encoding="utf-8")
print(json.dumps(details, indent=2))
