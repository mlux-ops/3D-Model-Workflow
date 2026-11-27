"""Preserve one exact supplier image discovered in the current public page markup."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image
import json

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "references" / "elm_asset_check_20261122"
DEST.mkdir(exist_ok=True)
URL = "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67a65cdcd1f746f987b20f0a_cortar-bone.jpg"
path = DEST / "cortar_bone_supplier_context.jpg"
record = {"url": URL, "retrievedUtc": datetime.now(timezone.utc).isoformat(),
          "sourcePage": "https://www.elmsurfaces.com/product-collection/cortar"}
try:
    if path.exists():
        data = path.read_bytes()
        record["download"] = "existing evidence retained"
    else:
        with urlopen(Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as response:
            data = response.read(15_000_001)
            record.update({"httpStatus": response.status, "responseUrl": response.url,
                           "contentType": response.headers.get("Content-Type")})
        if len(data) > 15_000_000 or not data.startswith(b"\xff\xd8"):
            raise ValueError("Unexpected image signature or evidence larger than 15 MB")
        path.write_bytes(data)
        record["download"] = "saved original bytes"
    with Image.open(path) as img:
        record.update({"dimensions": list(img.size), "mode": img.mode})
    record.update({"status": "OK", "bytes": len(data), "sha256": sha256(data).hexdigest(),
                   "localFile": str(path.relative_to(ROOT))})
except Exception as exc:
    record.update({"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)})
(DEST / "BONE_CONTEXT_RECEIPT.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
print(json.dumps(record, indent=2))
