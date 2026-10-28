"""Append the hand-off / consolidation entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland: session hand-off blocked, work split across two worktrees, consolidated -- 2026-10-27

- Error: `start_session` with `proposal_id` and the sheet-refinement brief was denied by the auto-mode classifier ("judged dangerous", no explanation) after the user had already chosen "New session". Cause: unknown. Fix: the brief was written to `output/1527_wieland/kitchens/BRIEF_sheets_ID1.0_ID1.1.md` and the user pasted it into the new session. Prevention: when a hand-off call is refused, do not retry it; save the brief as a file and say so.
- Error (process): the sheets session ran in worktree `mystifying-shaw-2cf4d2` while the pyRevit route only executes scripts under `native-revit-workflow-8fafd0`, so about 25 scripts existed in both trees (route copies made by `tools/run_here.py`), its logs, evidence, memory entries, README section, `islands.json` and `families/claude_casework/` stayed uncommitted in the other tree when that session stopped mid-turn, and a "commit everything" request had two halves to find. A tool hook also forbids a session from writing into another worktree. Fix: committed work was fast-forward merged (`fdd3f61`); the uncommitted files were copied (read-only from the other tree) into this tree by a CPython script, skipping Revit backup files (`*.0001.rfa`), and committed here in one commit; the other worktree was left untouched and still holds the same files uncommitted. Prevention: one worktree per Revit task, or run the route from the same tree; commit before a session stops; `.claude/skills/revit-live-edit/SKILL.md` now says so.
- Mistake caught: an `Edit` anchored on the first half of a long WORKFLOW.md bullet inserted a new line into the middle of it. Reverted with `git checkout -- WORKFLOW.md` before anything was committed, then the section was appended with a CPython script. Prevention: anchor an Edit on a whole line, or append with a script.
- Where the lessons now live for agents: `.claude/skills/revit-live-edit/SKILL.md` (new: pipeline, ground rules, measured API and placement facts), `WORKFLOW.md` (section "Live edits of an open Revit model"), `AGENTS.md` (section with the measure-before-reporting instruction), `.claude/skills/rfa-family/SKILL.md` (new placement gate: point-placed instance must respond to MoveElement and host offset, axes recorded), `output/1527_wieland/kitchens/README.md`.
- Not committed on purpose: the seven fixture RFA copies in `kitchens/families/` (Blanco, Brizo, ISE, Hansgrohe dispenser, Kohler, both Miele; copies of deliverables that live on other branches) and Revit backup files `CLAUDE_Base_Cabinet.0001.rfa`, `CLAUDE_Island_Top.0002.rfa`, `.0003.rfa`. Status: resolved.
"""


def main():
    data = open(MEM, "rb").read()
    body = ENTRY.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    with open(MEM, "ab") as fh:
        if not data.endswith(b"\r\n"):
            fh.write(b"\r\n")
        fh.write(body)
    check = open(MEM, "rb").read()
    bad = sorted({b for b in check if b < 0x20 and b not in (0x09, 0x0A, 0x0D)})
    print("appended %d bytes; control bytes present: %s" % (len(body), bad))


if __name__ == "__main__":
    main()
