"""Record the repeated display-limit failure and verified non-mutating recovery."""
from pathlib import Path
import json

own = Path(__file__).resolve().parent
memory = own.parents[3] / "PROJECT_MEMORY.md"
marker = "2026-11-22 South Bath4 worker-9 two-image display-budget recurrence"
entry = (
    "- " + marker + ": a parallel view of the two successfully retrieved official Cuit Bone PNGs returned 'Output exceeded the available model context and was truncated.' Cause: combined image output exceeded available context; the download and CRC verification had already succeeded. Solution: inspect each saved image individually; all four selected PNGs were then displayed and personally reviewed without repeating retrieval or any successful mutation. Status: resolved display visibility. Prevention: one substantial image per emitted result, bounded text alongside images, and reconcile completed file operations before retrying. This repeats the existing output-budget category rather than identifying a failed manufacturer download.\n"
)
existing = memory.read_text(encoding="utf-8-sig")
if marker in existing:
    print(json.dumps({"status": "already recorded; no write"}))
else:
    with memory.open("a", encoding="utf-8") as stream:
        if existing and not existing.endswith("\n"):
            stream.write("\n")
        stream.write(entry)
    print(json.dumps({"status": "appended", "file": "PROJECT_MEMORY.md"}))
