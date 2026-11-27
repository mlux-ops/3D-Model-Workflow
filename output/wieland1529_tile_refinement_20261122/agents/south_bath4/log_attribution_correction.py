"""Record an attribution qualification and verify the preserved reviewed bytes."""
from pathlib import Path
from hashlib import sha256
import json

own = Path(__file__).resolve().parent
archive = own / "evidence" / "SCHEMES_R03_reviewed.md"
digest = sha256(archive.read_bytes()).hexdigest()
expected = "2bc5130e8a27e74cc030309d38da9afa36351358f533765cdb7a658f073c6f03"
if digest != expected:
    raise RuntimeError("Preserved R03 does not match the critic's reviewed file")
memory = own.parents[3] / "PROJECT_MEMORY.md"
marker = "2026-11-22 South Bath4 worker-9 precedent-attribution qualification"
entry = "- " + marker + ": SCHEMES R03 called the published bathroom image a Norm Residence bathroom without stating that its file name identifies Amaliegade Office. The critic's actual revised review retained this unresolved source-label mismatch. Confirmed error: overly definite project attribution; the actual project is not proved wrong. Cause: publishing-page title was treated as sufficient image-level attribution. Solution: R03a explicitly marks the exact built-project attribution unresolved and limits the reference to personally visible composition; corrected image caption and kept the exact page/file URLs. Status: wording corrected, source attribution unresolved. Preserved reviewed R03 hash verified; A/B products, extents, geometry and scores unchanged. Prevention: distinguish publishing page, image filename, photo credit and independently verified project identity.\n"
existing = memory.read_text(encoding="utf-8-sig")
if marker not in existing:
    with memory.open("a", encoding="utf-8") as stream:
        if existing and not existing.endswith("\n"):
            stream.write("\n")
        stream.write(entry)
    state = "appended"
else:
    state = "already recorded; no write"
print(json.dumps({"memory_status": state, "reviewed_R03_sha256": digest, "matches_critic_review": True}))
