"""Capture the exact South-secondary review files and source evidence, without modeling."""
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
FILES = [
    "SCHEMES.md", "SOURCES.md", "CRITIC_RESPONSE_R03.md", "NATIVE_COORDINATION.md",
    "SCHEMES_R01.md", "SOURCES_R01.md", "SCHEMES_R02.md", "SOURCES_R02.md",
    "evidence/milestone-dust-blue-face04.jpg",
    "evidence/milestone-sand-face03.jpg",
    "evidence/milestone-sand-24x24-face09.jpg",
    "evidence/milestone-jasper-face04.jpg",
    "evidence/msi-cordova-porcelain-flyer.pdf",
]
records = []
for name in FILES:
    path = ROOT / name
    data = path.read_bytes()
    row = {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if path.suffix.lower() == ".jpg":
        with Image.open(path) as im:
            row["pixels"] = list(im.size)
    records.append(row)
response_text = (ROOT / "CRITIC_RESPONSE_R03.md").read_text(encoding="utf-8")
items = re.findall(r"^\| (S[23]-[AB]\.\d) ", response_text, flags=re.MULTILINE)
expected = {f"S{room}-{option}.{number}" for room in (2,3) for option in ("A","B") for number in range(1,5)}
if set(items) != expected or len(items) != 16:
    raise ValueError("Critic-response item coverage is not exactly 16 unique items.")
by_name = {r["path"]: r for r in records}
if by_name["SCHEMES_R02.md"]["sha256"] != "9be0c38de8ad9569c93fc2551e79d05d2f2e68a304b0b164395cfc0504baf572":
    raise ValueError("Preserved r02 scheme differs from the critic's named snapshot.")
receipt = {
    "captured_utc": datetime.now(timezone.utc).isoformat(),
    "revision": "r03",
    "status": "submitted_for_independent_re_review",
    "scope": "South Bath 2 and South Bath 3; role-folder documents and evidence only",
    "files": records,
    "critic_items": items,
    "native_candidate_authoring": "not performed",
    "technical_QA": "pending independent r03 review",
    "critic_re_review": "pending",
    "external_deep_research": "started_pending_report",
    "prime_final_signoff": "not received",
}
target = ROOT / "evidence" / "r03-review-receipt.json"
target.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps({"receipt": str(target), "files": len(records), "critic_items": len(items), "r02_preserved": True, "r03_documents": records[:4]}, indent=2))

