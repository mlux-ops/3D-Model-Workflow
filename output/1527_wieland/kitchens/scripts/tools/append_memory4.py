"""Append the seam-reveal / fridge entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland duplex kitchens: tall sides, fridge panel cut-outs, 3/32 in seam reveals -- 2026-10-25

- Tall-cabinet sides: `scripts/apply_scheme.py` with `scheme_sides.json` painted every side face of the cooktop-wall run veneer first (17 faces per unit), then the front plane laminate (3) and the recessed upper box Light Wood (1). The in-place paint path (face reference's element id) from the earlier entry held.
- Seam layout source: the in-place cabinet families carry their door/drawer division lines as model lines inside the family; `Element.get_Geometry` with `IncludeNonVisibleObjects` returns them as `Line` objects (`scripts/probe_lines_edges.py`). The fridge bay's panel outline (two doors, two drawer rows at z 40.636 / 41.519, top 45.655) is among them. Detail lines in the elevation views are only door swings and shelf dashes.
- Error: IronPython exec of a script with a generator (`yield`) raised "Unable to cast FieldExpression to BlockExpression". Fix: return a list instead. Status: resolved; rule for all kitchen scripts.
- Error: `BuiltInParameter.FAMILY_ALLOW_CUT_IN_INSTANCE` is not exposed on this engine. Fix: `OwnerFamily.LookupParameter("Cut with Voids When Loaded")`. `FamilyManager.Set` in a new family document needs `NewType` first ("There is no current type"). A family document left open by a failed run shows as "Family1" and must be closed in a later run; `Close` is refused while its transaction is open, so roll back first.
- Error: `ElementTransformUtils.RotateElement` about a horizontal axis on level-based Generic Model instances raised the modal "Can't rotate element into this position" (46 errors) and blocked Revit until the owner pressed Cancel. Fix: two void families (`CLAUDE_Gap_Void_V_R2025` extruded along Z, `_H` along X, 3/32 in wide, 3/4 in deep, 1/4 in proud) so placement only rotates about Z. Status: resolved.
- Error: `InstanceVoidCutUtils.AddInstanceVoidCut` accepted every void but Revit rejected 20 of 51 per unit at commit with "Can't cut instance(s) of 3-32 in reveal out of its host" (modal dialog). Flipping the normal rescued the 5 seams in the recessed fridge bay of 401B; the rest (island front, upper-box door divisions, the base/tall boundary lines on the cooktop wall) refuse with either normal; cause unknown (suspected: voids straddling an internal face/edge of the in-place solid). Fix: an `IFailuresPreprocessor` records the failing ids, deletes those voids and lets the transaction commit; a third pass models the refused seams as Casework DirectShape strips 3/32 in wide, 1/16 in proud, painted `Laminate, Black` (17585478). `scripts/cut_gaps.py`. Prevention: any void-cut job on in-place families needs the preprocessor or Revit stops on a dialog.
- Result (undo steps "Cabinet seam reveals 3/32 in (Claude 2026-10-25)" x2): 401B 33 void cuts (5 flipped) + 18 strips, fridge 15414257 deleted; 401A 29 void cuts + 22 strips, fridge 18183130 deleted. Fridge bays now read as flush panelled doors/drawers in the veneer run (`evidence/CHECKCAM_ELEV_401B_E_seams*`, `..._N_seams*`, `CHECKCAM_401B_seams*`, `CHECKCAM_401A_seams*`). Warnings 186. Not saved or synced by Claude. Void families saved under `output/1527_wieland/kitchens/families/`.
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
