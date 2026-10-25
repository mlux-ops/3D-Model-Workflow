"""Append the cabinet-scheme entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland duplex kitchens: full cabinet material scheme -- 2026-10-25

- Finding that unblocked in-place painting: `Document.Paint` works on in-place family faces when the element id passed is the one in the face's Reference (`face.Reference.ElementId`, the in-place family's own element), with faces taken from `GeometryInstance.GetInstanceGeometry()` on an `Options(ComputeReferences=True)` read. Passing the FamilyInstance id, or symbol-geometry faces, raises "The element's face cannot be painted". `scripts/test_paint.py` is the experiment; `scripts/apply_scheme.py` applies it. Corrects the earlier "unpaintable" note.
- Scheme (from 101B): tall cabinets Cabinet Wood Veneer 17584005, base cabinets Laminate, Linen, Glossy 205407, uppers Cabinet Light Wood 15834246 with the fluted veneer band, island body veneer (101B's island Countertop7 is veneer), island top stays Countertop.
- Error: in 401B / 401A the cooktop-wall run (Countertop92 / Countertop12) is one solid whose front faces are L-shaped and span both the tall columns and the base cabinets, so a face paint cannot separate tall from base. Fix: painted those faces laminate (base) and added flat 1/2 in veneer door panels as Casework DirectShapes over the two tall fronts per unit (18186801, 18186802 in 401B; 18186803, 18186804 in 401A). The run's end faces (y-normal) painted veneer. The quartzite backsplash solid was protected with a `solid_vol_min` filter after a dry run showed it would be painted.
- Error: a fresh DirectShape returned `None` from `get_Geometry` until `doc.Regenerate()` inside the transaction ("iteration over non-sequence of type NoneType"). Fix: regenerate before reading it back. Status: resolved.
- Error: the first dry run's "restore upper box to Light Wood" step matched 0 faces in 401B because the face plane x = -552.01 sat 1 in outside the range [-553.6, -552.1]. Fix: range widened; dry run re-checked before apply (1 face). Prevention: derive ranges from the face probe, not by eye.
- Result: 401B and 401A now read tall veneer / base laminate / light uppers with fluted band / veneer island; checks `evidence/CHECKCAM_ELEV_401B_N_scheme*`, `CHECKCAM_ELEV_401B_E_scheme*`, `CHECKCAM_401B_scheme*`, `CHECKCAM_401A_scheme*`. Warnings 186. One undo step "Cabinet material scheme (Claude 2026-10-25)". Not saved or synced by Claude.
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
