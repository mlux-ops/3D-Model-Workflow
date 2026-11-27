"""Freeze the actual second independent review intake without changing producers."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
import difflib
import json

OWN = Path(__file__).resolve().parent
AGENTS = OWN.parent
DEST = OWN / "evidence" / "coordination_r06"
DEST.mkdir(exist_ok=False)
CRITIC = AGENTS / "luxury_critic"
FROZEN = CRITIC / "evidence" / "gate2_revision_two"
items = [
    (FROZEN / "north_secondary__SCHEMES.md", "north_secondary__SCHEMES.md", "d62ebaa1ca56e1a76249635ac039b3426efa0cd736f2f916221086389f7b6ab0"),
    (FROZEN / "powder_rooms__SCHEMES.md", "powder_rooms__SCHEMES.md", "e19d16d25134a5a34a02848552f53861a41e910c9c8fff6bc5a30e566562ecfa"),
    (FROZEN / "powder_rooms__NATIVE_EVIDENCE_ADDENDUM_R02A.md", "powder_rooms__NATIVE_EVIDENCE_ADDENDUM_R02A.md", "0e0d61f97ecf345f97c5618162948f4e3990dad0847e7914b80811a1b162fec7"),
    (CRITIC / "REVISION_REVIEW_R02.md", "luxury_critic__REVISION_REVIEW_R02.md", None),
    (CRITIC / "REVISION_REVIEW_R03.md", "luxury_critic__REVISION_REVIEW_R03.md", None),
    (CRITIC / "HOUSE_COHERENCE_REVIEW_R02.md", "luxury_critic__HOUSE_COHERENCE_REVIEW_R02.md", None),
    (CRITIC / "REVIEW_REGISTER.md", "luxury_critic__REVIEW_REGISTER.md", None),
    (FROZEN / "INPUT_RECEIPT.json", "critic__INPUT_RECEIPT.json", None),
    (OWN / "HOUSE_PALETTE.md", "coordinator__HOUSE_PALETTE_R05.md", None),
]
receipt = {"captured_utc": datetime.now(timezone.utc).isoformat(), "purpose": "Second independent review intake and prior own revision; not gate acceptance", "files": []}
for source, name, expected in items:
    data = source.read_bytes()
    digest = sha256(data).hexdigest()
    if expected is not None and digest != expected:
        raise RuntimeError("Frozen source differs from the reviewed hash: " + name)
    (DEST / name).write_bytes(data)
    receipt["files"].append({"source": source.relative_to(AGENTS).as_posix(), "snapshot": name, "bytes": len(data), "sha256": digest, "source_modified_utc": datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).isoformat(), "expected_reviewed_hash": expected})
diffs = []
for name in ["north_secondary__SCHEMES.md", "powder_rooms__SCHEMES.md"]:
    previous = (OWN / "evidence" / "coordination_r04" / name).read_text(encoding="utf-8-sig").splitlines()
    current = (DEST / name).read_text(encoding="utf-8-sig").splitlines()
    diffs.extend(difflib.unified_diff(previous, current, fromfile="R04_freeze/" + name, tofile="critic_second_intake/" + name, n=2))
(DEST / "AUTHOR_CHANGES.diff").write_text("\n".join(diffs) + "\n", encoding="utf-8")
(DEST / "INPUT_RECEIPT.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"captured_utc": receipt["captured_utc"], "frozen_files": len(items), "author_diff_lines": len(diffs), "destination": "evidence/coordination_r06", "prior_house_revision_preserved": "R05"}, indent=2))
