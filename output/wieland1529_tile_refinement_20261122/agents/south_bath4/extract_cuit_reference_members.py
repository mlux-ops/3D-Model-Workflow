"""Retrieve four identified Cuit reference images from the public ZIP by range."""
from pathlib import Path
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
import zipfile
from PIL import Image
from inspect_relief_archive_contents import PublicRangeReader, META

OWN = Path(__file__).resolve().parent
OUT = OWN / "evidence" / "cuit_official_archive_r01"
MEMBERS = [
    "Cuit/pz-living-ceramics-cuit-wall-bone-reed-00-hr.png",
    "Cuit/pz-living-ceramics-cuit-wall-bone-ribbed-00-hr.png",
    "Cuit/pz-living-ceramics-cuit-wall-clay-ribbed-00-hr.png",
    "Cuit/amb-living-ceramics-cuit-wall-clay-ribbed-00-hr.png",
]

OUT.mkdir(parents=True, exist_ok=True)
remote = PublicRangeReader(META)
receipt = {"retrieved_utc": datetime.now(timezone.utc).isoformat(), "source_page": META["source_page"], "archive_url": META["resolved_url"], "archive_bytes": remote.length, "archive_etag": remote.etag, "complete_archive_downloaded": False, "archive_full_sha256": None, "files": []}
with zipfile.ZipFile(remote) as archive:
    for name in MEMBERS:
        info = archive.getinfo(name)
        if info.file_size > 10 * 1024 * 1024:
            raise ValueError("Selected member exceeds image inspection cap")
        data = archive.read(info)
        filename = Path(name).name
        (OUT / filename).write_bytes(data)
        with Image.open(io.BytesIO(data)) as picture:
            dimensions, mode = list(picture.size), picture.mode
            picture.verify()
        receipt["files"].append({"archive_member": name, "local_file": filename, "bytes": len(data), "sha256": sha256(data).hexdigest(), "zip_crc32": f"{info.CRC:08x}", "zip_crc_verified": True, "dimensions": dimensions, "mode": mode})
receipt["http_ranges"] = remote.receipts
receipt["downloaded_bytes"] = sum(x["bytes"] for x in remote.receipts)
(OUT / "RECEIPT.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"files": receipt["files"], "downloaded_bytes": receipt["downloaded_bytes"], "complete_archive_downloaded": False}, indent=2))

memory = OWN.parents[3] / "PROJECT_MEMORY.md"
marker = "2026-11-22 South Bath4 worker-9 official relief-archive retrieval resolved"
if marker not in memory.read_text(encoding="utf-8-sig"):
    entry = "- " + marker + ": exact public ZIP metadata returned HTTP200,162701155bytes and byte-range support. Read-only HTTP206 ranges retrieved its7279-byte directory and four selected Cuit PNG members, with ZIP CRC and image decode checks plus SHA256 receipts in agents/south_bath4/evidence/cuit_official_archive_r01. No full ZIP download, executable asset, form submission, authentication or model edit occurred. Status: web-reader format limitation recovered through the public linked archive. Actual image usefulness and Elm/Cuit equivalence remain separate unverified design/product questions.\n"
    with memory.open("a", encoding="utf-8") as stream:
        stream.write(entry)
