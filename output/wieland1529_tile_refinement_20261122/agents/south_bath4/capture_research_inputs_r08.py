"""Freeze actual author and research evidence for the R08 identity disposition."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
import difflib
import json

OWN = Path(__file__).resolve().parent
AGENTS = OWN.parent
TASK = AGENTS.parent
DEST = OWN / "evidence" / "coordination_r08"
SOURCES = [
    (TASK / "audit/DEEP_RESEARCH_EVIDENCE_REVIEW_20261122.md", "prime__DEEP_RESEARCH_EVIDENCE_REVIEW.md"),
    (AGENTS / "north_secondary/SCHEMES.md", "north_secondary__SCHEMES.md"),
    (AGENTS / "north_secondary/SOURCES.md", "north_secondary__SOURCES.md"),
    (AGENTS / "north_secondary/R03A_MEASURED_ADDENDUM.md", "north_secondary__R03A_MEASURED_ADDENDUM.md"),
    (AGENTS / "north_compact/SCHEMES.md", "north_compact__SCHEMES.md"),
    (AGENTS / "north_compact/SOURCES.md", "north_compact__SOURCES.md"),
    (AGENTS / "north_compact/LAYOUT_ADDENDUM_R04A.md", "north_compact__LAYOUT_ADDENDUM_R04A.md"),
    (AGENTS / "north_compact/INTERFACE_DISPOSITION_R04B.md", "north_compact__INTERFACE_DISPOSITION_R04B.md"),
    (AGENTS / "north_compact/SOURCE_SELECTION.md", "north_compact__SOURCE_SELECTION.md"),
    (AGENTS / "south_secondary/SCHEMES.md", "south_secondary__SCHEMES.md"),
    (AGENTS / "south_secondary/SOURCES.md", "south_secondary__SOURCES.md"),
    (AGENTS / "powder_rooms/SCHEMES.md", "powder_rooms__SCHEMES.md"),
    (AGENTS / "powder_rooms/SOURCES.md", "powder_rooms__SOURCES.md"),
    (AGENTS / "powder_rooms/NATIVE_EVIDENCE_ADDENDUM_R02B.md", "powder_rooms__NATIVE_EVIDENCE_ADDENDUM_R02B.md"),
    (AGENTS / "luxury_critic/HOUSE_COHERENCE_REVIEW_R03.md", "luxury_critic__HOUSE_COHERENCE_REVIEW_R03.md"),
    (OWN / "SCHEMES.md", "coordinator__SCHEMES_R03b.md"),
    (OWN / "HOUSE_PALETTE.md", "coordinator__HOUSE_PALETTE_R07.md"),
    (AGENTS / "north_secondary/evidence/reference_receipts.json", "north_secondary__reference_receipts.json"),
    (AGENTS / "north_compact/references/SOURCE_DOWNLOADS.json", "north_compact__SOURCE_DOWNLOADS.json"),
    (AGENTS / "north_compact/references/TOPO_SOURCES_R04.json", "north_compact__TOPO_SOURCES_R04.json"),
    (AGENTS / "south_secondary/evidence/factory-swatch-receipts.json", "south_secondary__factory-swatch-receipts.json"),
    (AGENTS / "powder_rooms/REFERENCE_FETCH.json", "powder_rooms__REFERENCE_FETCH.json"),
    (AGENTS / "powder_rooms/NORTH_B_REPLACEMENT_FETCH.json", "powder_rooms__NORTH_B_REPLACEMENT_FETCH.json"),
    (OWN / "evidence/swatch_sources.json", "coordinator__swatch_sources.json"),
]
prepared = []
for source, name in SOURCES:
    before = source.stat()
    data = source.read_bytes()
    after = source.stat()
    if before.st_mtime_ns != after.st_mtime_ns or before.st_size != after.st_size:
        raise RuntimeError("Source changed during intake: " + str(source))
    prepared.append((source, name, data, after))
DEST.mkdir(exist_ok=False)
receipt = {
    "captured_utc": datetime.now(timezone.utc).isoformat(),
    "purpose": "Exact current candidate and completed-research disposition; no palette, native, schedule, procurement or construction authorization",
    "files": [],
}
for source, name, data, stat in prepared:
    (DEST / name).write_bytes(data)
    receipt["files"].append({
        "source": source.relative_to(TASK).as_posix(),
        "snapshot": name,
        "bytes": len(data),
        "sha256": sha256(data).hexdigest(),
        "source_modified_utc": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
    })
comparisons = [
    (OWN / "evidence/coordination_r06/north_secondary__SCHEMES.md", DEST / "north_secondary__SCHEMES.md"),
    (OWN / "evidence/coordination_r04/north_compact__SCHEMES.md", DEST / "north_compact__SCHEMES.md"),
    (OWN / "evidence/coordination_r04/south_secondary__SCHEMES.md", DEST / "south_secondary__SCHEMES.md"),
    (OWN / "evidence/coordination_r06/powder_rooms__SCHEMES.md", DEST / "powder_rooms__SCHEMES.md"),
]
changes = []
for old, new in comparisons:
    changes.extend(difflib.unified_diff(
        old.read_text(encoding="utf-8-sig").splitlines(True),
        new.read_text(encoding="utf-8-sig").splitlines(True),
        fromfile=old.relative_to(OWN).as_posix(),
        tofile=new.relative_to(OWN).as_posix(),
        n=2,
    ))
(DEST / "AUTHOR_CHANGES.diff").write_text("".join(changes), encoding="utf-8")
(DEST / "INPUT_RECEIPT.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps({
    "captured_utc": receipt["captured_utc"],
    "frozen_files": len(receipt["files"]),
    "scheme_identities": [x for x in receipt["files"] if "SCHEMES" in x["snapshot"]],
    "diff_lines": len("".join(changes).splitlines()),
}, indent=2, ensure_ascii=False))

