"""Append this task's confirmed document corrections to central memory once."""
from pathlib import Path
import json

OWN = Path(__file__).resolve().parent
PROJECT = OWN.parents[3]
MARKER = "2026-11-22 South Bath4 worker-9 R03 source-identity correction"
entries = [
    "- 2026-11-22 South Bath4 worker-9 R03 source-identity correction: SCHEMES R02a called the retained toilet White TOTO without distinguishing schedule from model. Fresh integrator room-face/static evidence labels the native object Plumbing_Fixtures_Toilet_1_270AA_101_10 with an American Standard vitreous-china material; the schedule lists TOTO Aquia ST446EMNA#01 / CT446CEFGNT40#01 / SS124#01. Cause: schedule/native identity conflation. Solution: SCHEMES R03, HOUSE_PALETTE R04 and FACE_AND_MOUNT_REVIEW now state both identities, keep purchase identity unverified and preserve all source fixture geometry. Basin K-5400 is likewise a model label only. Status: document correction applied; no model/schedule substitution. Prevention: distinguish schedule, model label and purchased item in every retained-fixture claim.",
    "- 2026-11-22 South Bath4 worker-9 palette revision-control correction: independent house critic found HOUSE_PALETTE R03 still cited North compact/South secondary r01 and retained obsolete 3/16-inch Metra/Sand design joints after South r02 changed them to conditional 1/8 inch. Cause: mutable producer revisions were not frozen at intake. Solution: R04 source snapshot and INPUT_RECEIPT capture actual current author versions/hashes; matrix now incorporates Northsecondary r03, Northcompact r04, Southsecondary r03 and Powder r02, separates the older exact critic/QA versions and replaces active joint claims with conditional 1/8 inch. Superseded products/scores remain historical. Status: correction applied; current changed candidates still require independent readback, not inherited PASS.",
    "- 2026-11-22 South Bath4 worker-9 display-budget recurrence, continuing the earlier read/output incidents: the FACE_AND_MOUNT_REVIEW add-file response exceeded remaining model context. The mutation result was not visible, so it was not replayed. A bounded read confirmed the completed 70-line file and its modification time2026-11-22T23:03:46.499Z. Status: resolved output visibility; original successful write preserved. Prevention: bounded single-result emission and readback of unknown outcomes before any repeated mutation. The freshly found zero-clearance tile-overlay condition is a design/assembly limitation, not a tool or source-model failure.",
]
memory = PROJECT / "PROJECT_MEMORY.md"
existing = memory.read_text(encoding="utf-8-sig")
if MARKER in existing:
    print(json.dumps({"status": "already recorded; no write", "entries": 0}))
else:
    payload = "\n".join(entries) + "\n"
    with memory.open("a", encoding="utf-8") as stream:
        if existing and not existing.endswith("\n"):
            stream.write("\n")
        stream.write(payload)
    print(json.dumps({"status": "appended", "entries": len(entries), "file": "PROJECT_MEMORY.md"}))
