"""Append the ID1.0 / ID1.1 sheet-refinement entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\mystifying-shaw-2cf4d2"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland kitchen sheets ID1.0 / ID1.1 refined for the cabinet vendor RFQ -- 2026-10-25

Context: live cloud model in the owner's Revit 2025.4, edited through the KitchenTools pyRevit route. Scripts live in `output/1527_wieland/kitchens/scripts/` (sheet_*.py, probe_*.py, export_views.py) with CPython spec builders in `scripts/tools/`. Nothing saved or synced by Claude. Record of the work: `output/1527_wieland/kitchens/README.md` (section "Sheets ID1.0 / ID1.1 refined for the vendor RFQ").

- Error: the route's allowed script root is the `native-revit-workflow-8fafd0` worktree, not this one. Fix: `scripts/tools/run_here.py` copies the script (plus `kitchen_lib.py` / `sheet_lib.py`) into that folder before posting; `run_spec.py` builds the JSON args from a spec file. Status: resolved.
- Error: `run_in_revit.py` prints the reply truncated at 60,000 characters, so `json.loads` on the printed text failed ("Invalid control character"). Fix: read the full reply from `logs/exec_log.jsonl` (last line). Status: resolved.
- Error (previous session's leftovers): 28 orphaned `ElevationMarker`s (ids 18186674-18208303) sat in both kitchen plans as circles reading "-"; their check elevations had been deleted but the markers remained. Fix: `sheet_fix_views.py` deletes markers above id 18186000 whose views are all gone or named CLAUDE_CHECK*. Prevention: delete the marker, not just the view, when removing a temporary elevation.
- Error (previous session, geometry): the duplex "sink-wall upper" fluted bands 18186749 / 18186751 were built on the niche back face (y 194.98) behind the cabinet front face (y 193.94) and were invisible from the room; only the cooktop-side check cameras had been looked at. Fix: deleted both. Prevention: check a new element from the side it is meant to be seen from.
- Error: `FilteredElementCollector` iteration raised "The iterator cannot proceed due to changes made to the Element table" when deleting markers inside the loop. Fix: `list(collector.ToElements())` first. Status: resolved (recurrence of a known class).
- Error: dimensions referencing faces from `GetInstanceGeometry()` of in-place families with a non-identity instance transform (party-wall bench Countertop121, shelves Generic Models 76) were created with the right values but positioned at family-internal coordinates (origin y 162.7, outside the crop) and invisible. Countertop46/92 worked only because their transform is identity. Fix: `sheet_lib.find_face_ref` reads `GetSymbolGeometry()` faces and applies `GeometryInstance.Transform` to origin and normal for the match; Revit resolves symbol references on the instance. Status: resolved.
- Error: `DB.Reference(level)` segments drew in the N elevations but not in the duplex E and S elevations (the level datum extent does not reach those views). Fix: `floor_top_ref` references the floor's top face via `HostObjectUtils.GetTopFaces`. Status: resolved.
- Error: callout text widths were under-estimated (0.085 ft/char model at 1:24 for 1/16 in Arial; the real value is about 0.10), so first-pass texts collided with each other, with keynote hexagons and with dimension text; counter dims placed below the floor showed objects from the floor below; the toe-kick note crossed the module dim string. Found by exporting each view at 2400 px and looking, not by the build log. Fix: three annotation passes (`build_annos.py` deletes the previous pass's ids, listed in PREVIOUS), counter dims moved above the counter, island crops raised to the slab, toe-kick notes moved beside the fluted end. Status: resolved and verified from `evidence/final/`.
- Error: after `Viewport.SetBoxCenter` the view titles kept their old `LabelOffset`, so titles landed on neighbouring views or below the sheet edge. Fix: `sheet_layout.py` `normalize_labels` sets every label to box.min + (0.02, -0.065). Status: resolved.
- Error: the first cabinet legend at 1/16 in text was 0.87 x 0.73 ft on the sheet and did not fit. Fix: 3/64 in Arial (3816115), 0.3 ft line pitch, 17 ft table width -> 0.73 x 0.51 ft. Status: resolved.
- Error: the duplex legend note said uppers are 2'-5 1/4" above the counter (triplex value); the duplex backsplash is 2'-6". Fix: `edit_text.py` in place and the builder corrected. Status: resolved.
- Tooling: two Bash heredocs failed with "unexpected EOF while looking for matching quote" for no visible reason; `Pillow` is absent under `python -I`. Fix: scripts and patches go through the Write tool and run as files; image crops through PowerShell System.Drawing. Prevention: no heredocs for Python files in this repo.
- Design decisions recorded (not errors): the empty duplex W elevation (window wall) and the triplex W elevation were deleted (their 4-way marker index would otherwise print "-"); the island end block and the N/S elevations carry everything they showed. The party-wall built-in (bench + shelves) is kept as the duplex S elevation, dimensioned, and flagged "confirm scope". The modelled wet-bar sink is still a Kohler Undertone while the note says P7 Precis 21 in (model, not sheet, scope). Warnings not re-counted.
- Result: both sheets re-laid out in reading order (plan, wall elevations, island cooking / seating / end, 3D, schedule, cabinet legend + notes), every elevation at 1/2" = 1'-0" and Fine detail with far clips at the wall, new island end elevations (18209618 / 18209656), 25 face-referenced dimension strings, 41 leader callouts, keynote hexagons P1/P2/P4 added and A6/A7 moved onto the dishwasher panels, two cabinet legends (views 18210426 / 18210570). Checks: `evidence/final/SHEET_ID10_final*.png`, `SHEET_ID11_final*.png` and one PNG per placed view.
"""


def main():
    data = open(MEM, "rb").read()
    body = ENTRY.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    with open(MEM, "ab") as fh:
        if not data.endswith(b"\r\n") and not data.endswith(b"\n"):
            fh.write(b"\r\n")
        fh.write(body)
    check = open(MEM, "rb").read()
    bad = sorted({b for b in check if b < 0x20 and b not in (0x09, 0x0A, 0x0D)})
    print("appended %d bytes; control bytes present: %s" % (len(body), bad))


if __name__ == "__main__":
    main()
