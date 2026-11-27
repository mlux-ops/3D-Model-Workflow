"""Check local review links and structured files without modifying source deliverables."""
from pathlib import Path
from urllib.parse import unquote
import json
import re
import xml.etree.ElementTree as ET

role = Path(__file__).resolve().parent
documents = ["SCHEMES.md", "SOURCES.md", "PRESENTATION_DIRECTION.md", "REVIEW_HANDOFF.md", "MIRROR_EDGE_CONTROL.md", "CRITIC_RESPONSE_R02.md", "INTEGRATOR_REQUEST_R02.md", "NATIVE_EVIDENCE_ADDENDUM_R02A.md", "NATIVE_EVIDENCE_ADDENDUM_R02B.md", "CRITIC_READBACK_R03.md", "RESEARCH_STATUS_NOTE.md"]
broken = []
links = 0
for name in documents:
    content = (role / name).read_text(encoding="utf-8")
    for destination in re.findall(r"\]\(([^)]+)\)", content):
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", destination) or destination.startswith("#"):
            continue
        path = destination.split("#", 1)[0]
        if not path:
            continue
        links += 1
        target = role / unquote(path)
        if not target.exists():
            broken.append({"document": name, "destination": destination})
structured = []
for path in (role / "SCHEME_MATRIX.json", role / "MIRROR_INTERFACE_EVIDENCE.json", role / "ELEVATION_DIMENSIONS.json", role / "POWDER_FACE_EVIDENCE_R02A.json", role / "POWDER_INTERFACE_EVIDENCE_R02B.json", role / "CUIT_LINEAGE_CAPTURE.json"):
    json.loads(path.read_text(encoding="utf-8"))
    structured.append(path.name)
for path in (role / "NORTH_POWDER_ELEVATIONS.svg", role / "SOUTH_POWDER_ELEVATIONS.svg", role / "MIRROR_EDGE_CONTROL.svg", role / "POWDER_FACE_EVIDENCE_R02A.svg", role / "POWDER_INTERFACE_EVIDENCE_R02B.svg"):
    ET.parse(path)
    structured.append(path.name)
receipt = {"date": "2026-11-22", "scope": "local link and file-readability check only; not critic or technical acceptance",
           "local_links_checked": links, "broken_links": broken, "structured_files_read": structured,
           "status": "PASS" if not broken else "REVISE"}
(role / "HANDOFF_LINK_CHECK.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
print(json.dumps(receipt))
raise SystemExit(0 if not broken else 1)

