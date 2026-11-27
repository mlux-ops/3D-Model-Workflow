"""Inspect the current factory brochure linked from the exact Dust Blue product."""
from pathlib import Path
from urllib.request import Request, urlopen
from datetime import datetime, timezone
import hashlib
import json
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
URL = "https://www.milestonetiles.com/cdn/shop/files/MILE_stone_Urban_Living_Brochure_WEB.pdf?v=6126296916419429894"
target = EVIDENCE / "milestone-urban-living-current.pdf"
receipt = {"url": URL, "checked_utc": datetime.now(timezone.utc).isoformat()}
try:
    if target.exists():
        data = target.read_bytes()
        receipt["status"] = "existing_preserved"
    else:
        with urlopen(Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
            data = response.read()
            receipt["http_status"] = response.status
        target.write_bytes(data)
        receipt["status"] = "downloaded"
    receipt.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    pages = PdfReader(target).pages
    texts = []
    matches = []
    for i, page in enumerate(pages, start=1):
        content = page.extract_text() or ""
        texts.append(f"PAGE {i}\n{content}")
        lines = [line.strip() for line in content.splitlines()
                 if any(k in line.lower() for k in ["1104437", "1104859", "1104433", "1102472", "rectified", "joint", "grout", "24x48", "dust blue"])]
        if lines:
            matches.append({"page": i, "matches": lines[:14]})
    (EVIDENCE / "milestone-urban-living-current.txt").write_text("\n\n".join(texts), encoding="utf-8")
    receipt["page_count"] = len(pages)
    receipt["matching_pages"] = matches
except Exception as exc:
    receipt.update(status="failed", error=str(exc))
(EVIDENCE / "milestone-current-receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps(receipt, ensure_ascii=False))

