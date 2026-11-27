"""Bounded one-pass acquisition of exact first-party gallery and catalogue assets."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image
import requests

HERE = Path(__file__).resolve().parent
OUT = HERE / "factory_face_evidence"
CAP = 12 * 1024 * 1024

URLS = [
    ("fd_capri_1", "https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_1?fmt=jpg&qlt=85"),
    ("fd_capri_2", "https://i8.amplience.net/i/flooranddecor/101487718_2?fmt=jpg&qlt=85"),
    ("fd_capri_3", "https://i8.amplience.net/i/flooranddecor/101487718_3?fmt=jpg&qlt=85"),
    ("piemme_homey_catalog", "https://www.ceramiche-piemme.com/wp-content/uploads/PM_HOMEY.pdf"),
    ("elm_cozy_catalog", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d4d9f26a25c2ab98adf106_Cozy%20Catalog.pdf"),
]


def probe(item):
    label, url = item
    result = {"id": label, "url": url}
    try:
        response = requests.get(url, timeout=(5, 12), stream=True, headers={"User-Agent": "Mozilla/5.0"})
        result["status"] = response.status_code
        result["contentType"] = response.headers.get("Content-Type")
        if response.status_code != 200:
            return result
        raw = bytearray()
        for chunk in response.iter_content(65536):
            raw.extend(chunk)
            if len(raw) > CAP:
                result["error"] = "Exceeded bounded per-asset 12MiB cap"
                return result
        pdf = raw[:4] == b"%PDF"
        img = response.headers.get("Content-Type", "").startswith("image/")
        if not pdf and not img:
            result["error"] = "Unexpected media type"
            return result
        suffix = ".pdf" if pdf else ".jpg"
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{label}{suffix}"
        path.write_bytes(raw)
        result.update({"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "path": str(path)})
        if img:
            with Image.open(path) as im:
                result["imageDimensions"] = [im.width, im.height]
                result["imageFormat"] = im.format
    except Exception as exc:
        result["error"] = type(exc).__name__ + ": " + str(exc)[:230]
    return result


def main():
    results = [probe(item) for item in URLS]
    (HERE / "ADDITIONAL_FACTORY_MEDIA_RECEIPTS.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    for r in results:
        print({k: r.get(k) for k in ("id", "status", "bytes", "sha256", "imageDimensions", "error")})


if __name__ == "__main__":
    main()
