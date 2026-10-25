"""Append the 2026-10-25 kitchen-session entry to PROJECT_MEMORY.md in binary mode (file is CRLF).

Written as a script file (not a heredoc) so Windows paths keep their backslashes; rescans for control bytes.
"""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")

ENTRY = r"""
## 1527 Wieland kitchens brought up to the north triplex -- 2026-10-25

Context: live cloud model `Autodesk Docs://25-006 1527 N Wieland St/25-006 1527 N Wieland.rvt` open in the owner's Revit 2025.4, edited through a pyRevit route (`E:\pyRevit Extensions\KitchenTools.extension\startup.py`, POST /kitchen-tools/exec, scripts restricted to `output\1527_wieland\kitchens\scripts`). Nothing saved or synced by Claude; owner reviews and syncs. Record of the work: `E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0\output\1527_wieland\kitchens\README.md`.

- Not an error, orientation fact: Angle to True North is 270 deg, so true north is model -X; unit B (lower x) is the north unit. Mirror plane between units is x = -532.7004 (party wall); checked against three casework pairs on both floors.
- Error: `Room.IsPointInRoom` returned False for every element because the four KITCHEN rooms (101A/B, 401A/B) are unbounded (Area 0). Fix: coordinate envelopes per kitchen in `scripts/kitchen_lib.py` (ENVELOPES). Status: resolved.
- Error (recurrence of gotcha 5): `doc.Regenerate()` after `Transaction.Commit()` inside a TransactionGroup raised "Modification of the document is forbidden". Fix: removed; Commit regenerates. Status: resolved.
- Error: `View3D.DetailLevel = Fine` on a view created with the project's default 3D view type raised "Detail Level cannot be modified" (view template). Fix: set `ViewTemplateId = InvalidElementId` first. Status: resolved. Those section-box check views were useless anyway (camera outside the box); duplicating the designer's "Interior Room Reference" cameras and mirroring the eye/forward about the plane (`scripts/export_mirrored_camera.py`) gave usable checks.
- Error: `ReferenceIntersector(Casework, Face, view3d).FindNearest` found no face under the cooktop imports although the in-place countertop is there. Cause: unknown (first 3D view in the collector; in-place family faces). Fix: walk the casework element geometry with `Options.ComputeReferences = True`, pick the highest upward PlanarFace that projects onto the point, place with `NewFamilyInstance(face.Reference, point, refDir, symbol)`. Status: resolved; four cooktops hosted.
- Error: dry-run element ids were reused in the apply step: the mirrored SKP import ids from the rolled-back dry run (18180171 / 18181669) do not exist after the real apply (18181856 / 18183354). Fix: read ids from the apply log. Prevention: never carry ids across a rolled-back TransactionGroup.
- Error: the worktree copy of `output\miele_km3054_1\Miele_KM3054-1_Gas_Cooktop_R2025.rfa` is a Git LFS pointer (131 bytes). Fix: copied the real file (618,496 bytes, OLE header d0 cf 11 e0) from the main checkout `E:\Claude\3D-Model-Workflow\output\miele_km3054_1\` into `kitchens\families\`. Prevention: check the header before `LoadFamily`.
- Error (recurrence of the Bash backslash class): JSON posted with `curl -d` from Bash lost the doubled backslashes in a Windows path ("Invalid \escape"). Fix: `scripts\tools\run_in_revit.py` builds the JSON in CPython with forward-slash paths.
- Error: nested shared family instances (Brizo lever handles 15950743, 14402123) fail `doc.Delete` with "ElementId cannot be deleted" / "not found" because their parent faucet is deleted in the same loop. Harmless; the parent deletion removes them.
- Error: pyRevit Reload through UI Automation took ~45 s before the routes server answered; the first ping during that window returned 500. Fix: poll until HTTP 200 (`tools\reload_pyrevit.ps1`, then a 10 s poll loop). Status: resolved.
- Result: 101A rebuilt as the mirror of 101B (32 elements copied: 7 in-place casework, 2 Miele ovens, 4 plumbing, 13 Gola, 3 stools, 1 generic, KM 3054-1 SKP, 1 fridge DWG; 12 old elements deleted), 401A as the mirror of 401B (21 copied, 14 deleted). KM 3054-1 RFA loaded and placed on the countertop face in all four kitchens (ids 18186492, 18186495, 18186498, 18186501; facing verified: front faces the room), four SKP hob imports deleted. Project warnings 188 -> 186. Three undo steps in the owner's session: "Kitchen 101B -> 101A mirror (Claude 2026-10-24)", "Kitchen 401B -> 401A mirror (Claude 2026-10-24)", "KM 3054-1 cooktop swap (Claude 2026-10-25)".
- Not done, recorded as limitations: no Blanco family exists on this machine (443306 was NEEDS_USER and never packaged; Precis 21 in. never built), so the island sinks stay Roca ROMA 700 / Kohler Decree. The guide kitchen 101B carries duplicates that were deliberately not copied: a second Talis Select M54 (18072441) on top of 18058325, eight extra `22688053USA_3D.dwg` fridge instances (16506359-16506366) at the same origin as 16506358, and a second island shell (Countertop104, 18058221) overlapping Countertop7; Countertop104 was copied because the island Gola and faucet are hosted on it. 401B itself was not changed.
"""


def main():
    data = open(MEM, "rb").read()
    body = ENTRY.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    if not data.endswith(b"\r\n"):
        data += b"\r\n"
    with open(MEM, "ab") as fh:
        fh.write(body)
    check = open(MEM, "rb").read()
    bad = sorted({b for b in check if b < 0x20 and b not in (0x09, 0x0A, 0x0D)})
    print("appended %d bytes; control bytes present: %s" % (len(body), bad))


if __name__ == "__main__":
    main()
