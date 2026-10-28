"""Append the triplex island re-layout entry to PROJECT_MEMORY.md and the README (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\mystifying-shaw-2cf4d2"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
README = os.path.join(ROOT, "output", "1527_wieland", "kitchens", "README.md")

MEM_ENTRY = r"""
## 1527 Wieland triplex islands re-laid out around a sink centred on the cooktop -- 2026-10-26

- User request: "Yes, align the triplex island sinks to the cooktop centre the same way, dishwasher adjacent."
- Measured: both triplex cooktops centre at world y 189.865 (u 46.488 on the 8'-6 1/2" island). Sink base 33 in centred there leaves 13.99 in on the fluted side (too narrow for the 24 in dishwasher) and 36.46 in on the waterfall side. Layout from the fluted end: 14 in full-height pull-out (u 16..29.99), sink base (29.99..62.99), dishwasher A6 (62.99..86.99), 2-drawer stack 12.46 in (86.99..99.45). The remainder is just over the 12 in fold-in threshold, so it stays a drawer stack. `islands.json` 101B / 101A modules updated.
- Rebuilt with `tools/run_island_fam.py <unit> --relayout --apply` (the first --relayout on these units read the dishwasher and Gola ids from the DirectShape-era apply log). Measured after: cooktop, sink base and sink centre at y 189.865 in both units; dishwashers 18223938 / 18223976 in their bays; Gola drawer channel over the new stack. Warnings 184.
- Sheet ID1.0: 101B island dims regenerated (`tools/build_island_dims.py 101B`, modules 3" / 1'-0 1/2" / 2'-0" / 2'-9" / 1'-2" / 1'-4 1/2"), A6 / P4 / P5-P6 moved into their bays, drawer-front note now reads "VENEER PULL-OUT + DRAWER FRONTS", triplex legend row I2 edited (the legend view is no longer placed on ID1.0: the user re-arranged the sheet since 2026-10-25).
- Found, not changed (user's own edits since 2026-10-25): the triplex island note now reads "SS TOE KICK" while the legend note 2 still says the toe kicks are black and the families carry Laminate, Black; the island cooking-side view now draws the toe recess as a solid grey band (no filled region or override found in the view; consistent with cast shadows switched on in that view); the stone-counter note on that view was removed. Reported to the user instead of reverting or guessing.
- Nothing saved or synced by Claude.
"""

README_ENTRY = r"""
## Triplex islands: sink on the cooktop centreline (2026-10-26)

Both triplex islands now centre the sink on the cooktop (world y 189.865) with the dishwasher (A6) right beside it,
on the waterfall side (only 14" remain on the fluted side). From the fluted end: 14" full-height pull-out, 33" sink
base, 24" dishwasher, 1'-0 1/2" two-drawer stack. Rebuild with
`python -I scripts/tools/run_island_fam.py 101B --relayout --apply` (same for 101A). ID1.0 island dims and notes
updated. Open point for the user: the island note says SS toe kick, the legend and the families say black.
Checks: `evidence/relayout/` (CHECKCAM_101*_relayout, CROP_ID10_*).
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
