"""Append same-task error occurrence history and documented recovery."""
from pathlib import Path
import json
own=Path(__file__).resolve().parent
memory=own.parents[3]/"PROJECT_MEMORY.md"
marker="2026-11-22 South Bath4 worker-9 R08 display-and-template recovery"
entry=(
"- "+marker+": recurrence history for the earlier worker-9 output/display-budget entries. One pre-compaction metadata batch exceeded available model context, and a later combined author-diff/house read exceeded the functions output budget. These were response-display truncations, not file corruption, read-only status or failed native operations. Solution: reread only the affected metadata and saved diff in bounded ranges; all212 diff lines and required metadata were then inspected. No successful patch, capture, download or command was replayed. Status: recovered. Prevention: keep one long document per emission and budget combined bytes/tokens, not only each read cap.\n"
"- 2026-11-22 South Bath4 worker-9 R08 identity-writer parsing error: a JavaScript template literal contained Markdown backticks and failed with SyntaxError: Unexpected string before any nested tool was dispatched. Cause: unescaped delimiter in orchestration, not Python or source-data failure. Solution: replace the oversized writer with the smaller bind_original_faces_r08.py, use chr(96) for Markdown code delimiters, then apply once and execute once. Exit0 completed session67305 verified18 originals, with17 prior hashes available and no native maps accepted. Status: resolved; original images and source files unchanged. No successful mutation was replayed.\n"
)
existing=memory.read_text(encoding="utf-8-sig")
if marker in existing:
    state="already recorded; no write"
else:
    with memory.open("a",encoding="utf-8") as f:
        if existing and not existing.endswith("\n"):
            f.write("\n")
        f.write(entry)
    state="appended"
print(json.dumps({"status":state,"file":"PROJECT_MEMORY.md"}))

