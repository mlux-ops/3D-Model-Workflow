"""Append the split-panel entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland duplex tall cabinets: seams hidden behind the veneer door panels -- 2026-10-25

- User report: the 3/32 in seams on the duplex stove-wall tall cabinets were not visible. Cause: the tall fronts carry the 1/2 in veneer DirectShape door panels added for the material scheme, and the seam voids / strips had been cut into the in-place face behind those panels. Confirmed error, not a Revit fault.
- Fix: `scripts/tools/split_panels.py` splits each tall-panel rectangle at the family's own seam lines (a line splits a cell when it spans it) and shrinks the cells by half the 3/32 in gap on internal edges; `apply_scheme.py` (new `delete` op) replaced the four single panels with 7 + 4 door pieces per unit: 401B 18190261-18190271, 401A 18190303-18190313; old panels 18186801-18186804 deleted. The seams are now real gaps between separate door panels, the same way the north triplex models them. Checks `evidence/CHECKCAM_ELEV_401B_N_panels*`, `CHECKCAM_401B_panels*`, `CHECKCAM_401A_panels*`. Warnings 186.
- Prevention: when a face gets an overlay panel, model the seams in the panel, not in the face behind it.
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
