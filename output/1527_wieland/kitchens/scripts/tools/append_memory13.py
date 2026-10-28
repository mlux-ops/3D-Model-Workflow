"""Append the triplex toe-kick blocker entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\mystifying-shaw-2cf4d2"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")

MEM_ENTRY = r"""
## 1527 Wieland triplex island toe kicks to stainless: route unreachable -- 2026-10-26 (UNRESOLVED)

- User request: make the triplex island toe kicks stainless steel to match their "SS TOE KICK" note, and update legend note 2.
- Error: `tools/run_here.py probe_toe.py` printed `ROUTE_UNREACHABLE: <urlopen error [WinError 10061] ... actively refused it>`. `Get-Process Revit` returned nothing and no process listened on 48884: Revit had been closed since the triplex re-layout. Cause: Revit not running (closed by the user or exited; unknown which). `tools/last_reply.py` first showed the previous reply (the 101A camera export), because a refused call writes nothing to `exec_log.jsonl`; read run_here's stdout, not last_reply, after a route call.
- Prepared, not run: `scripts/probe_toe.py` (read-only), `scripts/set_toe.py` (dry run by default) for the eight triplex island CLAUDE_Base_Cabinet instances 18223935 / 37 / 39 / 40 (101B) and 18223974 / 75 / 77 / 78 (101A), and the legend note 2 edit in drafting view 18210426 through `edit_text.py` (startswith "2. ALL REVEALS").
- Next step: once Revit is open on the model with the KitchenTools route up, run probe_toe, then set_toe dry run, then apply, then the legend edit, then re-export the triplex cameras. Status: pending, nothing changed in the model.
"""




def append(path, text):
    data = open(path, "rb").read()
    nl = b"\r\n" if data.count(b"\r\n") > data.count(b"\n") // 2 else b"\n"
    body = text.replace("\r\n", "\n").encode("utf-8").replace(b"\n", nl)
    with open(path, "ab") as fh:
        if not data.endswith(nl):
            fh.write(nl)
        fh.write(body)
    check = open(path, "rb").read()
    bad = sorted({b for b in check if b < 0x20 and b not in (0x09, 0x0A, 0x0D)})
    print("appended %d bytes to %s; control bytes: %s" % (len(body), os.path.basename(path), bad))



if __name__ == "__main__":
    append(MEM, MEM_ENTRY)
