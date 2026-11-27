"""Freeze read-only review inputs in the integrator folder; this is not an accepted input manifest."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT.parent
TARGET = ROOT / "inputs/review_only/r02"
FILES = {
    "luxury_critic": ["REVISION_REVIEW_R02.md", "HOUSE_COHERENCE_REVIEW.md", "REVIEW_REGISTER.md"],
    "material_qa": ["MATERIAL_CANDIDATE_QA.md"],
    "north_secondary": ["REVIEW_PACKET_R03.md", "SCHEMES.md", "SOURCES.md", "REVIEW_RESPONSE.md", "SETOUT_AND_INTERFACES_R03.md", "setout_inputs_r03.json", "NORTH_BATH_2_VISUAL_BRIEF.md", "NORTH_BATH_3_VISUAL_BRIEF.md", "NORTH_BATH_2_VISUAL_BRIEF_R03.png", "NORTH_BATH_3_VISUAL_BRIEF_R03.png"],
    "north_compact": ["SCHEMES.md", "GATE2_RESPONSE_R04.md", "LAYOUT_DETAILS.md", "PRODUCT_HOLDS.md", "SUPPLEMENTAL_SOURCE_CHECK_R04.md", "REVIEW_STATUS.md"],
    "powder_rooms": ["SCHEMES.md", "SCHEME_MATRIX.json", "CRITIC_RESPONSE_R02.md", "NATIVE_EVIDENCE_ADDENDUM_R02A.md", "INTEGRATOR_REQUEST_R02.md", "REVIEW_HANDOFF.md"],
    "south_secondary": ["SCHEMES.md", "CRITIC_RESPONSE_R03.md", "QA_AND_NATIVE_ADDENDUM_R03.md", "NATIVE_COORDINATION.md"],
    "south_bath4": ["SCHEMES.md", "FACE_AND_MOUNT_REVIEW.md", "REVIEW_RESPONSE.md", "REVIEW_HANDOFF.md"],
}
assert not TARGET.exists(), "Preserve prior review snapshots"
TARGET.mkdir(parents=True)
rows = []
for author, names in FILES.items():
    for name in names:
        source = AGENTS / author / name
        before = source.stat()
        content = source.read_bytes()
        destination = TARGET / author / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
        after_content = source.read_bytes()
        after = source.stat()
        digest = hashlib.sha256(content).hexdigest()
        stable = content == after_content and before.st_mtime_ns == after.st_mtime_ns
        rows.append({"author": author, "name": name, "source": str(source), "snapshot": str(destination),
                     "bytes": len(content), "sha256": digest, "sourceModifiedUtc": datetime.fromtimestamp(before.st_mtime, timezone.utc).isoformat(),
                     "stableAcrossCapture": stable, "snapshotHashMatch": hashlib.sha256(destination.read_bytes()).hexdigest() == digest})
result = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "REVIEW_ONLY_NOT_AUTHORIZED_FOR_IMPLEMENTATION",
          "scriptSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "files": rows,
          "originalsWritten": False, "nativeModelOpened": False, "nativeModelChanged": False,
          "stableFiles": sum(row["stableAcrossCapture"] for row in rows)}
(TARGET / "INPUT_RECEIPT.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"status": result["status"], "files": len(rows), "stableFiles": result["stableFiles"], "path": str(TARGET)}))
for row in rows:
    if not row["stableAcrossCapture"] or not row["snapshotHashMatch"]:
        print(json.dumps({"unstable": row["source"], "sha256": row["sha256"]}))
