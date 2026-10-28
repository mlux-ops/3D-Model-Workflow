"""Append the duplex island re-layout entry to PROJECT_MEMORY.md and the README (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\mystifying-shaw-2cf4d2"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
README = os.path.join(ROOT, "output", "1527_wieland", "kitchens", "README.md")

MEM_ENTRY = r"""
## 1527 Wieland duplex islands re-laid out around a sink centred on the cooktop -- 2026-10-26

- User report: "the duplex islands are messed up, the sink needs to stay unchanged, aligned with the center of the cooktop, dishwasher needs to be adjacent to sink, and everything else designed around that."
- Measured before changing anything (`scripts/probe_named.py`, `probe_box.py`): both duplex cooktops (Miele KM 3054-1) centre at world y 186.432. In 401B the user had moved the sink base (18217908) so the Blanco sink sat on that line (y 185.182-187.682), and the dishwasher-panel cabinet (18217906) to the waterfall end, where it ran 0.135 ft past the cabinet run into the end panel and left a 1.8 in gap; the 401B dishwasher appliance (18208717) stood in the aisle in front of the oven column (x -550.58..-548.62, outside the island). 401A still had the old layout, sink centre y 188.257 (1.8 ft off the cooktop line).
- Confirmed design error (mine): the earlier island spec (drawers / dishwasher / sink from the fluted end) never tied the sink to the cooktop; the designer's own elevation linework (module lines at y 183.06 / 185.06 / 187.81, sink door-pair swing apex at 186.43, cooktop centreline 17513957 at 186.432) already showed the sink centred on the cooktop.
- Constraint found: with the sink centred (u 53.02..86.02 of the 9'-3" island) only 21.9 in remain on the waterfall side, too narrow for the 24 in Miele G 5051 SCVi; the dishwasher therefore sits on the fluted-end side. New duplex layout from the fluted end: 13 in full-height pull-out (u 16..29.02), dishwasher 24 in (29.02..53.02), sink base 33 in (53.02..86.02), 3-drawer stack 21.9 in (86.02..107.92). `islands.json` modules for 401B / 401A updated.
- Rebuild: `tools/run_island_fam.py <unit> --relayout --apply` (new flag: deletes everything the last family build placed plus the dishwasher and the Gola channels, places a new dishwasher through `build_island_fam.py` "place_dishwasher", then `add_gola.py` for the new drawer gaps). Measured after: cooktop, sink base and sink all centre at y 186.432 in both units; sink bbox identical to the user's (185.182..187.682); dishwashers 18223709 / 18223749 inside their bays (y 183.155..184.959), front 3.8 in behind the island front; Gola drawer channels over the new stack (y 187.811..189.628). Warnings 184.
- Sheet ID1.1: the nine 401B island dims went with their hosts and were regenerated (`tools/build_island_dims.py 401B`, modules string 1'-4 1/2" / 1'-1" / 2'-0" / 2'-9" / 1'-9 7/8" / 3"); notes moved to the new bays (U-shape drawer, pull-out trash, P5/P6 and P4 into the sink base, A7 onto the dishwasher, drawer-stack labels into the stack, a new "13 IN FULL-HEIGHT PULL-OUT" note), the designer's leftover swing diagonal over the new drawer stack (17993048) deleted, legend row I2 rewritten. First attempt at the drawer-front note crossed the sink and landed on the drawer-stack label; moved inside the top drawer without a leader.
- Not changed: triplex islands (101B sink centre y 190.903, cooktop y 189.865: also 1.04 ft off the cooktop line; not part of the request). Nothing saved or synced by Claude.
"""

README_ENTRY = r"""
## Duplex islands: sink on the cooktop centreline (2026-10-26)

Both duplex islands now centre the sink on the cooktop (world y 186.432), with the dishwasher right next to it.
From the fluted end: 13" full-height pull-out, 24" dishwasher (A7), 33" sink base, 1'-9 7/8" three-drawer stack.
The dishwasher could not go on the waterfall side: only 21.9" remain there. Rebuild with
`python -I scripts/tools/run_island_fam.py 401B --relayout --apply` (same for 401A). Sheet ID1.1: island dims,
notes and legend row I2 updated. Checks: `evidence/relayout/` (eye-level cameras incl. one on the cooktop axis,
the island elevation, the sheet and plan / legend crops). The triplex islands are not on the cooktop line either
(sink 1.04 ft off) and were left as they are.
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
    append(README, README_ENTRY)
