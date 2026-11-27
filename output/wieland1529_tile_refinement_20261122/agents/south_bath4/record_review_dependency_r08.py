"""Record the observed reviewer startup block without retrying or closing gates."""
from pathlib import Path
from datetime import datetime, timezone
import json
own=Path(__file__).resolve().parent
memory=own.parents[3]/"PROJECT_MEMORY.md"
marker="2026-11-22 South Bath4 worker-9 independent-readback startup dependency"
record={
"recorded_utc":datetime.now(timezone.utc).isoformat(),
"first_observed_clock_utc":"2026-11-22 23:55:20 UTC",
"last_verified_stage":"R03c/R08 document and source integrity passed; session90781",
"prime_state":"detached; 8 queued messages at observed status",
"critic_state":"worker-12 failed before task start; requested gpt-6-pro/pro unavailable or not confirmed in ChatGPT picker; status says it will not report",
"existing_critic":"worker-10 finished, not reusable; actual register still 18 REVISE/0 PASS",
"qa_last_modified_utc":"2026-11-22T23:02:27.938Z",
"critic_register_last_modified_utc":"2026-11-22T23:32:04.443Z",
"next_action":"Prime reconnects/assigns an available independent reviewer and current-scope QA; return finite correction list on actual R08 files",
"status":"unresolved review dependency; no repeated failed startup, no native/schedule operation, no finish or final approval"
}
(own/"evidence/review_dependency_r08.json").write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")
entry="- "+marker+": first observed23:55UTC in the live family status. Replacement final critic worker-12 failed before starting because requested gpt-6-pro/pro was unavailable or could not be confirmed in the current picker; status explicitly says it will not report. Prime was detached with8queued messages. Cause is the reported model/configuration availability, not read-only access or a failed native operation. Last verified stage is R03c/R08 document/source validation (session90781); current QA and critic files remain earlier reviews. Next step: prime reconnects/assigns an available independent reviewer and current-scope QA, then returns finite corrections. Worker-9 sent the exact files and operational failure to prime; no failed startup retried and no final gate self-approved. Status: UNRESOLVED REVIEW DEPENDENCY. Evidence: agents/south_bath4/evidence/review_dependency_r08.json.\n"
existing=memory.read_text(encoding="utf-8-sig")
if marker in existing:
    state="already recorded; no memory write"
else:
    with memory.open("a",encoding="utf-8") as f:
        if existing and not existing.endswith("\n"):
            f.write("\n")
        f.write(entry)
    state="appended"
print(json.dumps({"memory":state,"dependency":"unresolved","file":"evidence/review_dependency_r08.json"}))

