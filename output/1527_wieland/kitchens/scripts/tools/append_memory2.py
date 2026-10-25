"""Append the fluted-band entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland upper cabinets: north-triplex two-material layout applied to the duplexes -- 2026-10-25

- Finding: the north triplex (101B) upper cabinets are one in-place solid in `Cabinet Wood Veneer` (id 17584005) whose top band carries 1/2 in grooves (fluting); the lift-up doors below read as the light finish and the party-wall uppers are `Cabinet Light Wood` (15834246, white 249/249/249). The duplex (401B) uppers were a single flat `Cabinet Light Wood` face 10 ft x 3.63 ft (Countertop92) with no band. Material shading colours: Veneer 175/130/94, Light Wood 249/249/249, Laminate Linen Glossy 249/239/230.
- Error: `Room.IsPointInRoom` and in-place face splitting were not options (unbounded rooms; `Document.EditFamily` rejects in-place families), so the band was built as new geometry: `scripts/fluted_band.py` extrudes a comb profile (1/2 in plate, 1/2 in ribs at 1 in pitch) into a DirectShape (Casework) on the face of each upper run. Four bands: 18186748 (401B cooktop wall), 18186749 (401B sink-wall upper), 18186750 (401A cooktop wall), 18186751 (401A sink-wall upper); band = top 2.15 ft of the 3.63 ft upper (same 59 percent split as 101B).
- Error: `SolidOptions(InvalidElementId, materialId)` did not give the DirectShape faces a material (ray probe read `null`, rendered category grey). Fix: `scripts/paint_directshapes.py` painted every face with Cabinet Wood Veneer (482 + 110 + 482 + 110 faces); ray probe then read the veneer. Status: resolved.
- Error: `Document.Paint` on in-place family faces failed with "The element's face cannot be painted" for both instance-geometry and symbol-geometry references (Countertop95 / Countertop20 small upper boxes with no material). Cause: unknown; in-place faces appear unpaintable through the API in 2025. Status: not resolved; those two 2.2 ft boxes keep the category material (reads as the same light grey in shaded views). Workaround if needed: edit the in-place family by hand and assign Cabinet Light Wood.
- Error: the apply call sat for about 6 minutes with no reply while Revit was responsive and no dialog was open; the active view had changed to a new "3D View 186", so the owner was working in the model and pyRevit's route could not get an idle slot. It completed on its own. Prevention: run long route calls in the background and tell the user, as done here.
- Not done: non-kitchen uppers (Triplex Mudroom `Cabinet Light Wood 2`, Primary Vanity `Ash`, Duplex foyer `Douglas Fir`) were listed by `scripts/inventory_uppers.py` but left unchanged; the user chose kitchens only. 101A already carries 101B's integral fluting through the earlier mirror.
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
