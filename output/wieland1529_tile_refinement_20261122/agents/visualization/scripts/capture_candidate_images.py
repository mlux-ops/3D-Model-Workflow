"""Capture exact observed public image bytes for source QA; never apply or synthesize a material."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from PIL import Image
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "source_candidates/r01"
pages = json.loads((OUTPUT / "asset_inventory.json").read_text(encoding="utf-8"))["pages"]
observed = {asset["url"]: page["pageUrl"] for page in pages for asset in page.get("observedAssets", [])}
SELECTED = [
    ("milestone_sand_2448_face03", "https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGSAND24X4803.jpg?v=1727085622&width=2504"),
    ("milestone_sand_2424_face09", "https://www.milestonetiles.com/cdn/shop/files/MILE_stone_UrbanLiving_Sand_24x24_09.jpg?v=1727085584&width=1252"),
    ("milestone_dustblue_2448_face04", "https://www.milestonetiles.com/cdn/shop/files/URBANLIVINGDUSTBLUE24X4804.jpg?v=1727083883&width=2504"),
    ("msi_soreno_ivory_2448_reference", "https://cdn.msisurfaces.com/images/porcelainceramic/soreno-ivory-porcelain-24x48.jpg"),
    ("msi_soreno_taupe_2448_reference", "https://cdn.msisurfaces.com/images/porcelainceramic/soreno-taupe-porcelain-24x48.jpg"),
    ("elm_cortar_clay_square", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6658985c9e1b3e8a3f7c7c26_CUIT_CLAY_60X60_P48_%2072PP.jpg"),
    ("elm_cortar_bone_square", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665897fced54da0f5d7a66cf_CUIT_BONE_60X60_P45_%2072PP.jpg"),
    ("elm_cortar_bone_additional", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67a65cdcd1f746f987b20f0a_cortar-bone.jpg"),
    ("elm_bone_reed_crop", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665f59519272c80ac644fc37_Cortar%20Bone%20Reed.jpg"),
    ("elm_cozy_sage_05222", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba7457ee7ce56a61bb1a1f_05222_COZY_SAGE_NR_60x120.jpg"),
    ("elm_cozy_dove_05218", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba797d2bd87ed869f36451_05218_COZY_DOVE_NR_60x120.jpg"),
    ("elm_espresso_swatch", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe75083158_elm-porcelain-tile-plaster-2.0-espresso.jpg"),
    ("elm_espresso_additional2", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67b0f75a5478f311b2304d2b_plaster-espresso2.jpg"),
    ("elm_espresso_additional1", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67b0f75b9fa12985d15ba044_plaster-espresso.jpg"),
    ("porcelanosa_caliza_100280172", "https://media-prod.porcelanosa.com/media/catalog/product/cache/74c1057f7991b4edb2bc7bdaa94de933/1/0/100280172_T_1.jpg"),
]
assert all(url in observed for _, url in SELECTED), "Every requested asset must be observed on a captured official page"
assert not (OUTPUT / "image_capture.json").exists()
(OUTPUT / "originals").mkdir(exist_ok=True)


def capture(item):
    name, url = item
    result = {"id": name, "url": url, "observedOnPage": observed[url], "dateUtc": datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
            content = response.read(40*1024*1024+1)
            assert len(content) <= 40*1024*1024, "Image exceeds bounded capture"
            result.update({"httpStatus": response.status, "resolvedUrl": response.url, "contentType": response.headers.get("Content-Type")})
        image = Image.open(io.BytesIO(content))
        extension = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp", "TIFF": ".tif"}[image.format]
        path = OUTPUT / "originals" / (name+extension)
        assert not path.exists(), "Preserve source image"
        path.write_bytes(content)
        result.update({"status": "SOURCE_BYTES_CAPTURED_VISUAL_REVIEW_PENDING", "path": str(path), "bytes": len(content),
                       "sha256": hashlib.sha256(content).hexdigest(), "width": image.width, "height": image.height,
                       "format": image.format, "mode": image.mode,
                       "qualification": "Exact public source bytes; no crop, recolor, new face, derived map or scene application. Filename suffix is not a face-count claim."})
    except Exception as error:
        result.update({"status": "CAPTURE_FAILED", "errorType": type(error).__name__, "error": str(error), "retryPerformed": False})
    return result


with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(capture, SELECTED))
receipt = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "CANDIDATE_SOURCE_IMAGE_CAPTURE_NOT_APPROVAL",
           "scriptSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "assets": results,
           "modelOpened": False, "modelChanged": False, "mapsGenerated": False}
(OUTPUT / "image_capture.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
failures = [row for row in results if row["status"] == "CAPTURE_FAILED"]
if failures:
    with (ROOT / "EVIDENCE_ERRORS.md").open("a", encoding="utf-8") as stream:
        stream.write("\n- Candidate public-image capture had unresolved retrieval errors on 2026-11-22: " + "; ".join(row["id"]+": "+row["errorType"]+" / "+row["error"] for row in failures) + ". No retry; exact evidence in source_candidates/r01/image_capture.json. Status: unresolved retrieval limitation, not product failure.\n")
for row in results:
    print(json.dumps({key: row.get(key) for key in ("id", "status", "width", "height", "bytes", "sha256", "error")}), flush=True)
