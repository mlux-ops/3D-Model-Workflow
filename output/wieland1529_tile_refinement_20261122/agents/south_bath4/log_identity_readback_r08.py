"""Record the corrected draft candidate identifier and its source-based check."""
from pathlib import Path
import json
own=Path(__file__).resolve().parent
memory=own.parents[3]/"PROJECT_MEMORY.md"
marker="2026-11-22 South Bath4 worker-9 R08 canonical candidate-ID correction"
entry="- "+marker+": initial R08 draft abbreviated lower-powder IDs to N-LP-A/B. The frozen actual critic register uses N-LPW-A/B. Cause: shorthand carried from working notes into a proposed canonical crosswalk. Solution: read the original register, correct both current identity/research tables to N-LPW-A/B and state the producer-heading correspondence. The final document validator parsed the actual frozen critic table rather than using copied expected scores; exit0 session90781 confirms18 unique exact IDs and all18 exact scores,11 documents/205 local links with0missing,3 correct11-room tables,46 snapshot hashes,2 native receipt hashes and18 original-image hashes. Status: corrected before review handoff; no source, native, schedule or product change. Prevention: bind canonical candidate IDs and scores directly to frozen reviewer rows; label any aliases explicitly.\n"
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

