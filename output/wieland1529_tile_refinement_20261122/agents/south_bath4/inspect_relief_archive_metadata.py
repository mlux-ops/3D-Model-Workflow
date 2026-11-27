"""Inspect the publicly linked manufacturer's ZIP metadata without downloading it."""
from pathlib import Path
from datetime import datetime, timezone
import json
import requests

OWN = Path(__file__).resolve().parent
PROJECT = OWN.parents[3]
URL = "https://livingceramics.com/wp-content/uploads/2023/04/Ductile-Reliefs-Livingceramics-ZP.zip"
MARKER = "2026-11-22 South Bath4 worker-9 official relief-archive retrieval"
memory = PROJECT / "PROJECT_MEMORY.md"
entry = "- " + MARKER + ": the official manufacturer's article links Ductile-Reliefs-Livingceramics-ZP.zip, but the web reader returned HTTP400 Unsupported content-type application/zip. Cause: web text-reader format limitation, not an access denial or product failure. Recovery: inspect the exact publicly linked archive using a named read-only metadata/range workflow, writing only owned evidence. No form, login or supplier message is submitted. Status: metadata/contents inspection pending; no face/profile approval claimed.\n"
if MARKER not in memory.read_text(encoding="utf-8-sig"):
    with memory.open("a", encoding="utf-8") as stream:
        stream.write(entry)
response = requests.head(URL, allow_redirects=True, timeout=(15, 30))
receipt = {"checked_utc": datetime.now(timezone.utc).isoformat(), "source_page": "https://livingceramics.com/it/rilievi-ductile/", "observed_zip_url": URL, "resolved_url": response.url, "status": response.status_code, "headers": {name: response.headers.get(name) for name in ("Content-Type", "Content-Length", "Accept-Ranges", "Last-Modified", "ETag")}}
(OWN / "evidence" / "official_relief_archive_metadata.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps(receipt, indent=2))
response.raise_for_status()
