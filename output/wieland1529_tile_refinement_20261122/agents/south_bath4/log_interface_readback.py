"""Append the corrected draft identifier and distinguish new study limitations."""
from pathlib import Path
import json

own = Path(__file__).resolve().parent
memory = own.parents[3] / "PROJECT_MEMORY.md"
marker = "2026-11-22 South Bath4 worker-9 current-interface draft correction"
entry = (
    "- " + marker + ": the first saved CURRENT_INTERFACE_DISPOSITION draft briefly contained an unfinished return identifier before the already correct IFC15803155 reference. Cause: drafting slip, not native evidence ambiguity. Solution: removed the unfinished token and retained the exact evaluated return IFC15803155 before handoff; current native receipts were independently hash-checked. Status: document corrected; no model/schedule action. Prevention: use only receipt-derived identifiers in current findings.\n"
    "- 2026-11-22 South Bath4 worker-9 evaluated-interface limitation update, not a failed native iteration: new current footprints show that the old mask-only horizontal courses would cross three A and two B fitting envelopes if continued unchanged onto side/dry planes. The old diagram was expressly provisional. R03b records conditional intersections and unselected +40/+60mm offset examples; neither is a physical clearance or accepted layout. North powder's old17.746-inch raw-polygon concern is now superseded by actual12.996/13.879-inch inside-return flanks. These are evidence-driven design/quantity refinements, not a source-model alteration or construction PASS. Exact product, real assembly, native appearance, Deep Research and prime gates remain open.\n"
)
existing = memory.read_text(encoding="utf-8-sig")
if marker not in existing:
    with memory.open("a", encoding="utf-8") as stream:
        if existing and not existing.endswith("\n"):
            stream.write("\n")
        stream.write(entry)
    state="appended"
else:
    state="already recorded; no write"
print(json.dumps({"status":state,"file":"PROJECT_MEMORY.md"}))
