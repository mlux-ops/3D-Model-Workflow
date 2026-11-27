"""Capture only observed public Cuit source URLs; no product crosswalk is inferred."""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
import hashlib
import json
import pymupdf
from PIL import Image

role = Path(__file__).resolve().parent
items = [
    ("livingceramics_cuit_2026_ed2.pdf", "https://livingceramics.com/wp-content/uploads/2019/09/Cuit-Cat-EdII-2026.pdf", "2026 manufacturer catalogue; lineage lead only"),
    ("livingceramics_cuit_terra_fragment.webp", "https://livingceramics.com/wp-content/uploads/2022/09/Cuit_Terra_Livingceramics-1.webp", "Terra detail linked from the official Cuit product page"),
    ("livingceramics_cuit_bone_reed_fragment.webp", "https://livingceramics.com/wp-content/uploads/2022/09/Cuit_Bone_Reed_Livingceramics.webp", "Bone Reed detail linked from the official Cuit product page"),
]
receipt = {"capturedUtc": datetime.now(timezone.utc).isoformat(), "sourcePage": "https://livingceramics.com/en/productos/cuit-3/", "scope": "Supplemental manufacturer-lineage evidence; ELM order crosswalk unverified", "items": []}
for name, url, purpose in items:
    item = {"file": "references/" + name, "url": url, "purpose": purpose}
    target = role / item["file"]
    try:
        if target.exists():
            raise FileExistsError("Existing capture preserved; no overwrite or repeated download")
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as response:
            data = response.read()
        target.write_bytes(data)
        item.update({"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "status": "CAPTURED_REVIEW_PENDING"})
        if target.suffix == ".pdf":
            with pymupdf.open(target) as doc:
                item["pages"] = len(doc)
                (role / "references/livingceramics_cuit_2026_ed2.txt").write_text("\n".join(page.get_text() for page in doc), encoding="utf-8")
                item["previews"] = []
                for pageno in (4, 5):
                    preview = role / f"references/livingceramics_cuit_2026_ed2_p{pageno + 1}.png"
                    doc[pageno].get_pixmap(matrix=pymupdf.Matrix(1.4, 1.4), alpha=False).save(preview)
                    item["previews"].append(preview.name)
        else:
            with Image.open(target) as source:
                item["dimensions"] = list(source.size)
                preview = source.convert("RGB")
                preview.thumbnail((1000, 1000))
                preview.save(target.with_name(target.stem + "_review.jpg"), quality=92)
    except Exception as exc:
        item.update({"status": "CAPTURE_FAILED_NO_RETRY", "error": type(exc).__name__ + ": " + str(exc)})
    receipt["items"].append(item)
(role / "CUIT_LINEAGE_CAPTURE.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps(receipt, indent=2))
