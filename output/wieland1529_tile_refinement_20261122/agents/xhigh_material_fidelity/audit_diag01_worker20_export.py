"""Independent read-only export audit of worker20 DIAG01 stills and v002 sheet.

Inputs: already-produced source receipts and exported PNG/JPEG files.
Outputs: one worker19 JSON receipt only. This does not load or edit Blender.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
OTHER = HERE.parent / "xhigh_visualization_replacement"
RECEIPTS = OTHER / "evidence" / "DIAG01"
PANELS = OTHER / "renders" / "DIAG01" / "LABELED_NONRELEASE"
V2_RECEIPT = HERE / "DIAG01_CAPRI_ROI_V2_RECEIPT.json"
V1_RECEIPT = HERE / "DIAGNOSTIC_COLOR_ROI_EVIDENCE.json"
COMPARE_V2 = PANELS / "N3-DIAG01-THREE-COLUMN-TWO-VIEW-NONRELEASE-COMPARISON-v002.png"
PANEL_RECEIPT = RECEIPTS / "DIAG01_LABELED_IMAGES_AND_COMPARISON_RECEIPT.json"
SHEET_RECEIPT = RECEIPTS / "DIAG01_COMPARISON_V002_LAYOUT_FIX_RECEIPT.json"
SOURCE_IMAGE = HERE.parent / "north_secondary/evidence/capri_oyster_product.jpg"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def rgb_to_lab(v: list[int]) -> np.ndarray:
    a = np.asarray(v, dtype=np.float64) / 255.0
    s = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    xyz = s @ np.array([
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ]).T
    xyz /= [0.95047, 1.0, 1.08883]
    t = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz),
                 xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.asarray([116 * t[1] - 16, 500 * (t[0] - t[1]), 200 * (t[1] - t[2])])


def check(condition, detail: str, failures: list[str]):
    if not condition:
        failures.append(detail)


def main():
    v2, panels_receipt, sheet_receipt = read(V2_RECEIPT), read(PANEL_RECEIPT), read(SHEET_RECEIPT)
    failures = []
    assert sha(SOURCE_IMAGE) == v2["collage"]["sha256"], "original Capri source hash mismatch"
    check(sha(V1_RECEIPT) == v2["v1ReceiptSha256"], "v1 receipt no longer matches v2's locked original hash", failures)
    six_medians = [
        item["medianSrgb8"] for item in v2["collage"]["selectedOriginalPixelRects"]
    ] + [item["medianSrgb8"] for item in v2["retailerPhotoCrosscheck"]["photoRecords"]]
    recommended = [int(v) for v in np.rint(np.median(np.asarray(six_medians), axis=0))]
    recommended_hex = "#" + "".join(f"{v:02X}" for v in recommended)
    rendered_hex = "#EAE5E2"
    rendered = [int(rendered_hex[i:i+2], 16) for i in (1, 3, 5)]
    median_delta = float(np.linalg.norm(rgb_to_lab(recommended) - rgb_to_lab(rendered)))

    with Image.open(COMPARE_V2) as raw_sheet:
        sheet = np.asarray(raw_sheet.convert("RGB"), dtype=np.uint8)
    check(sha(COMPARE_V2) == sheet_receipt["sha256"], "v002 sheet SHA mismatch", failures)
    check([int(sheet.shape[1]), int(sheet.shape[0])] == sheet_receipt["sizePx"], "v002 sheet dimensions wrong", failures)
    check(sheet_receipt.get("rows") is None or sheet_receipt["rows"] == ["Bath-3-shower", "Bath-3-vanity"],
          "v002 sheet row mapping unexpected", failures)

    names = ["EMERALD", "SAGE", "CAPRI"]
    views = ["Bath-3-shower", "Bath-3-vanity"]
    matched_frames = []
    raw_checks = {}
    matched_raw_settings = {}
    pixel_views = {}
    expected_hexes = {"EMERALD": "#3F4122", "SAGE": "#657B6E", "CAPRI": rendered_hex}
    by_label = {(r["variant"], r["camera"]): r for r in panels_receipt["images"]}
    settings_canonical = None
    for col, variant in enumerate(names):
        render_receipt = read(RECEIPTS / f"DIAG01_{variant}_RENDER_RECEIPT.json")
        build = read(RECEIPTS / f"DIAG01_{variant}_BUILD_RECEIPT.json")
        back = read(RECEIPTS / f"DIAG01_{variant}_READBACK.json")
        settings = render_receipt["render_settings"]
        if settings_canonical is None:
            settings_canonical = settings
        else:
            check(settings == settings_canonical, f"render settings mismatch for {variant}", failures)
        check(build["photo_hex"] == expected_hexes[variant], f"shader photo hex mismatch for {variant}", failures)
        check(back["status"] == "SAVED_DERIVATIVE_NATIVE_READBACK_CONSISTENT",
              f"producer readback status not consistent for {variant}", failures)
        check(back["native"]["original_packed_bytes_checked"] is True,
              f"producer readback did not hash packed bytes for {variant}", failures)
        check(build["source_sha_before"] == build["source_sha_after"],
              f"immutable North source hashes differ in build {variant}", failures)
        check(build["derivative_sha"] == back["model_sha"],
              f"built and reopened derivative SHA mismatch for {variant}", failures)
        check(render_receipt["model_sha_unchanged"] == back["model_sha"],
              f"saved and post-render derivative SHA mismatch for {variant}", failures)
        check(len(back["native"]["wet_polygons"]) == 6,
              f"unexpected original liner polygon count {variant}", failures)
        check(back["native"]["original_cameras"] == 49 and back["native"]["original_lights"] == 141,
              f"producer readback camera/light count mismatch {variant}", failures)
        raw_checks[variant] = {
            "build": build["derivative_sha"],
            "reopened": back["model_sha"],
            "render_model": render_receipt["model_sha_unchanged"],
            "producerReadbackNative": back["status"],
            "producerOriginalPackedAssetsSHAReverified": back["native"]["original_packed_bytes_checked"],
            "photoHex": build["photo_hex"],
        }
        for row, view in enumerate(views):
            record = by_label[(variant, view)]
            label_path = PANELS / Path(record["path"]).name
            with Image.open(label_path) as im:
                image = np.asarray(im.convert("RGB"), dtype=np.uint8)
            label_digest = sha(label_path)
            check(label_digest == record["sha256"], f"labeled image SHA mismatch {variant}/{view}", failures)
            check([int(image.shape[1]), int(image.shape[0])] == [800, 600], f"labeled image dimensions {variant}/{view}", failures)
            check(record["photo_srgb_hex"] == expected_hexes[variant],
                  f"label receipt color mismatch {variant}/{view}", failures)
            y = sheet_receipt["row_locations_px"][row]
            x = 800 * col
            same_pixels = np.array_equal(image, sheet[y:y+600, x:x+800, :])
            check(same_pixels, f"v002 sheet panel does not pixel-match {variant}/{view}", failures)
            render_view = next(v for v in render_receipt["views"] if v["view"] == view)
            raw_path = Path(render_view["output"])
            check(sha(raw_path) == render_view["sha256"] == record["raw_input_sha256"],
                  f"raw image SHA mismatch {variant}/{view}", failures)
            check(record["render_camera_fill_sha256"] == render_view["cameraAndFillSha256"],
                  f"labeled and native camera receipt mismatch {variant}/{view}", failures)
            check(render_view["camera_full_matrix_max_residual"] == 0.0 and
                  render_view["fill_full_matrix_max_residual"] == 0.0,
                  f"camera/fill producer matrix residual nonzero {variant}/{view}", failures)
            check(render_view["photo_srgb_hex"] == expected_hexes[variant],
                  f"render shade differs from source-hex record for {variant}/{view}", failures)
            check(record["camera"] == view, f"wrong frame label {variant}/{view}", failures)
            key = view
            matched_raw_settings.setdefault(key, []).append({
                "variant": variant,
                "cameraFillSha256": render_view["cameraAndFillSha256"],
                "sourceCameraSha256": render_view["original_view_source_sha"],
                "worldDigest": render_view["world_digest_from_manifest"],
                "lightsDigest": render_view["lights_digest_from_manifest"],
                "lensMm": render_view["camera_lens_mm"],
                "samples": render_view["samples"],
                "seed": render_view["seed"],
            })
            # Matched image region only, exclude persistent banners.
            pixel_views[(variant, view)] = image[85:535].copy()
            matched_frames.append({
                "variant": variant, "view": view, "file": str(label_path),
                "sha256": label_digest, "v002PixelIdentical": same_pixels,
                "rawSha256": record["raw_input_sha256"],
                "cameraAndFillSha256": record["render_camera_fill_sha256"],
            })

    for view, rows in matched_raw_settings.items():
        for attr in ["cameraFillSha256", "sourceCameraSha256", "worldDigest",
                     "lightsDigest", "lensMm", "samples", "seed"]:
            check(len({json.dumps(row[attr], sort_keys=True) for row in rows}) == 1,
                  f"{view}: non-parity {attr} across variants", failures)
    # Only a numerical corroboration that selected vanity view is nearly
    # insensitive to the wet wall change; no visual fidelity score inferred.
    by_view_photo_diff = {}
    for view in views:
        a = pixel_views[("EMERALD", view)].astype(np.float32)
        b = pixel_views[("SAGE", view)].astype(np.float32)
        c = pixel_views[("CAPRI", view)].astype(np.float32)
        by_view_photo_diff[view] = {
            "emeraldSageMAEAcrossUnlabeledArea": round(float(np.abs(a - b).mean()), 3),
            "emeraldCapriMAEAcrossUnlabeledArea": round(float(np.abs(a - c).mean()), 3),
            "referenceLabel": "Pixel differences are render appearance only, not product-color deltaE",
        }
    output = {
        "audit": "worker19 independent source receipt / rendered PNG hash, composition and receipt-parity check",
        "v2PhotoReceiptSha256": sha(V2_RECEIPT),
        "v1PhotoReceiptSha256": sha(V1_RECEIPT),
        "v2SourceOriginalSha256": v2["collage"]["sha256"],
        "sixSourceRoiMedians": six_medians,
        "equalWeightMedianPerChannelSrgb8": recommended,
        "equalWeightMedianHex": recommended_hex,
        "worker20CurrentCapriHex": rendered_hex,
        "worker20CapriDeltaE76FromSixPhotoRepresentative": round(median_delta, 4),
        "worker20HexIsExactV2CollageR3": rendered_hex == v2["collage"]["selectedOriginalPixelRects"][2]["medianHex"],
        "worker20ImageCount": len(matched_frames),
        "v002ComparisonSha256": sha(COMPARE_V2),
        "v002ComparisonSizePx": [int(sheet.shape[1]), int(sheet.shape[0])],
        "v002AllPanelsPixelIdenticalToSixLabeledSources": all(x["v002PixelIdentical"] for x in matched_frames),
        "renderSourceCameraLightSettingsIdenticalAcrossStates": len(failures) == 0,
        "renderSettings": settings_canonical,
        "producerNativeReadbacksSummary": raw_checks,
        "cameraParityPerView": matched_raw_settings,
        "matchedFrames": matched_frames,
        "meanAbsolutePixelDifferences": by_view_photo_diff,
        "issues": failures,
        "dispositionScope": "nonrelease flat color-mass diagnostic only, NOT physical tile or full wet/dry room evaluation",
    }
    out = HERE / "DIAG01_WORKER20_EXPORT_READONLY_AUDIT.json"
    out.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "source_v2_receipt_sha": output["v2PhotoReceiptSha256"],
        "representative_srgb": recommended,
        "representative_hex": recommended_hex,
        "worker20_hex": rendered_hex,
        "worker20_deltaE76": output["worker20CapriDeltaE76FromSixPhotoRepresentative"],
        "v002_sheet_sha": output["v002ComparisonSha256"],
        "six_labeled_frames": len(matched_frames),
        "all_six_panels_pixel_identical_to_sheet": output["v002AllPanelsPixelIdenticalToSixLabeledSources"],
        "image_mae": by_view_photo_diff,
        "issues": failures,
    }, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
