"""Append the island-rebuild entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland islands rebuilt as DirectShape groups -- 2026-10-25

- Four islands rebuilt by `output/1527_wieland/kitchens/scripts/build_island.py` (spec `islands.json`, runner `tools/run_island.py <unit> --apply --rebuild --gola`): veneer body, 2.3 in stone counter with waterfall, fluted end block, 12 in seating overhang, Blum LEGRABOX stacks, Blanco 443306 / Talis N / dispenser / air switch counter-hosted, Miele G 5051 SCVi, Richelieu Gola L. Groups 101B 18208044, 101A 18208113, 401B 18208182, 401A 18208257. Warnings 184 after the rebuild.
- Error: `tools/run_island.py` raised `KeyError: 'end_panel'` after that key left `islands.json`, so the v3 islands had no Gola channels. Fix: the Gola step now takes the run extents from the build result (`result["run"]`) and the drawer bays from `result["layout"]`; `add_gola.py` reads `run` instead of `end_panel`. Verified on the v4 rebuild (`evidence/*ISLAND_101B_front_v4*`).
- Error (design): the last module took the run remainder, which gave a 2.45 in filler (triplex) and a 5.92 in door (duplex). Fix: a remainder under 12 in is folded into the drawer stack. Verified in the v4 layouts (26.45 in / 34.92 in stacks).
- Lesson: `--rebuild` must read the previous ids from the apply log (group + placed + gola), never from a dry-run log; the gola ids are written back into `island_<unit>_apply.txt` so the next rebuild removes them too.
- Limitations recorded, not failures: Group.AddMembers does not exist, so counter-hosted fixtures and Gola stay outside the island group; dispenser and air-switch families are the black-finish variants (schedule asks steel optic / SS); the Blanco family draws its bowl in front elevations through the doors (family symbolic lines), the 3D views show it inside the cabinet.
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
