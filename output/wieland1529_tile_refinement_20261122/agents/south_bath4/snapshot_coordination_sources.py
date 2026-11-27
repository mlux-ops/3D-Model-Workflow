"""Freeze read-only review inputs for the R04 palette revision."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import re

OWN = Path(__file__).resolve().parent
TASK = OWN.parent.parent
OUT = OWN / "evidence" / "coordination_r04"
INPUTS = [
    "agents/north_secondary/SCHEMES.md",
    "agents/north_compact/SCHEMES.md",
    "agents/south_secondary/SCHEMES.md",
    "agents/powder_rooms/SCHEMES.md",
    "agents/luxury_critic/GATE2_REVIEW_R01.md",
    "agents/luxury_critic/GATE2_SOUTH_SECONDARY_R01.md",
    "agents/luxury_critic/HOUSE_COHERENCE_REVIEW.md",
    "agents/luxury_critic/REVIEW_REGISTER.md",
    "agents/material_qa/MATERIAL_CANDIDATE_QA.md",
]

OUT.mkdir(parents=True, exist_ok=True)
receipt = {"captured_utc": datetime.now(timezone.utc).isoformat(), "purpose": "Read-only source snapshots for palette R04; no independent approval implied", "files": []}
for relative in INPUTS:
    source = TASK / relative
    before = source.stat()
    data = source.read_bytes()
    after = source.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise RuntimeError(f"Input changed during read: {relative}")
    decoded = data.decode("utf-8-sig")
    target = OUT / (source.parent.name + "__" + source.name)
    target.write_bytes(data)
    receipt["files"].append({
        "source": relative,
        "snapshot": target.name,
        "bytes": len(data),
        "sha256": sha256(data).hexdigest(),
        "source_modified_utc": datetime.fromtimestamp(after.st_mtime, timezone.utc).isoformat(),
        "opening_lines": decoded.splitlines()[:6],
    })
(OUT / "INPUT_RECEIPT.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps({"captured_utc": receipt["captured_utc"], "files": [{"snapshot": x["snapshot"], "bytes": x["bytes"], "sha256": x["sha256"], "opening_lines": x["opening_lines"]} for x in receipt["files"]]}, ensure_ascii=False, indent=2))
