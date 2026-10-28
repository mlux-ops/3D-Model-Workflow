"""Append the editable-casework-families entry to PROJECT_MEMORY.md and the README (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\mystifying-shaw-2cf4d2"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
README = os.path.join(ROOT, "output", "1527_wieland", "kitchens", "README.md")

MEM_ENTRY = r"""
## 1527 Wieland island and tall-front DirectShapes replaced by editable Casework families -- 2026-10-25

- User report: "Why am I unable to modify your casework models?" Cause (confirmed, a design choice of mine, not a Revit fault): the islands, the duplex tall-column fronts, the fluted bands and the reveal strips were DirectShapes, which Revit cannot edit (no grips, no parameters, no Edit Family), and the island parts sat in groups. User chose option A (loadable parametric families) for the islands and the tall-column fronts.
- Built in the live session through the route (`scripts/fam_lib.py`, `make_panel_family.py`, `make_cab_families.py`), saved to `output/1527_wieland/kitchens/families/claude_casework/`: CLAUDE_Panel, CLAUDE_Base_Cabinet, CLAUDE_Island_Top, CLAUDE_Fluted_End_16x44, CLAUDE_Fluted_End_16x38.5. All Casework, instance parameters, plan sizes locked to labelled reference planes, Z extents through extrusion start/end associated to parameters; every family flexed in the family document before saving (min/max sizes, drawer/door variants, out-of-range front heights clamp without a constraint failure).
- Placed: `swap_panels.py` (18 duplex tall fronts, zero deviation), `build_island_fam.py` + `tools/run_island_fam.py <unit> [--apply]` (four islands, ungrouped, Mark "CLAUDE Island <unit> ..."), fixtures re-hosted on the new faces, the 18 island dims regenerated (`tools/build_island_dims.py` -> `sheet_annos_island_fam.json`, values identical to the old strings). Warnings 184 before and after.
- Error: `Casework.rft`'s Width / Depth / Height are built-in type parameters ("A BuiltInParameter cannot be changed from instance to type"), and once the category is Casework the names Width / Depth / Height are taken. Fix: start from `Generic Model.rft`, set the category to Casework, use instance parameters "Overall Width / Depth / Height".
- Error: `Generic Model.rft` has no family type, so `FamilyManager.Set` raised "There is no current type". Fix: `NewType("Standard")` first.
- Error: `Document.Close` raised "Close is not allowed when there is any open sub-transaction", hiding the real exception. Fix: catch, roll the family transaction back in `finally`, then close; report the traceback.
- Error: `SaveAs` failed with COleException 0x80030002: the output folder had never been made because the `mkdir` sat in a Bash command that failed on a heredoc ("unexpected EOF while looking for matching quote", recurrence). Fix: create the folder in its own command; write multi-line files with the Write tool.
- Error: `Group.GroupType.Name` raised AttributeError in IronPython. Fix: `DB.Element.Name.GetValue(...)` (known class of error).
- Error: `doc.LoadFamily` returned False with no transaction open in the project. Fix: load inside its own transaction (`fam_lib.load_family`).
- Error: a void extrusion has no geometry to read faces from (`aligned [] of 4 faces`). Fix: align its sketch profile lines to the reference planes.
- Error: the API-made sink void did not cut the slab (volume unchanged) and `SolidSolidCutUtils.AddCutBetweenSolids` refuses ordinary family documents. Fix: `doc.CombineElements(slab, void)`; verified in the project: counter volume equals slab + leg - cut-out (8.7585 ft3 duplex, 9.2032 ft3 triplex).
- Error: deleting the island group did not delete the fixtures hosted on its DirectShapes; they survived and produced six "identical instances in the same place" warnings against the re-placed ones (dry run). Fix: `run_island_fam.py` deletes the old fixture ids explicitly; warnings back to 184.
- Error: `get_BoundingBox` of a dishwasher-panel cabinet (carcass hidden by a yes/no parameter) still covered the hidden carcass in plan (1.75 ft check deviation). Fix: checks measure the visible solids (`fam_lib.solid_bbox`).
- Error: the regenerated bottom dimension strings sat on the floor hatch; the original strings had been moved down 0.27 ft by `sheet_annos_fix.json`. Fix: same move applied to the new ids, and the generator now draws them at the moved height.
- Verified: eye-level cameras from the earlier vantages (`evidence/families/CHECKCAM_*_fam*.png`) match the previous ones; sheets re-exported (`evidence/families/SHEET_ID10_fam*`, `SHEET_ID11_fam*`, crops `CROP_ID11_*`); edit test `scripts/test_edit.py` (rolled back): Overall Width, Front 1 Height, Door Pair and a tall front's height all regenerate as expected, no new warnings.
- Not done, recorded: the upper fluted bands, the 3/32 in reveal strips and the four 1 in disposal mounts (now Generic Model) stay DirectShapes; drawer boxes and hinges are not modelled in the cabinet family (hidden behind closed fronts); the fluted end's plan size is fixed per family; shape handles in the project were not checked by hand. Nothing saved or synced by Claude; the RFAs are not committed.
"""

README_ENTRY = r"""
## Islands and duplex tall fronts as editable families (2026-10-25, later session)

The DirectShape islands and the 18 duplex tall-column fronts were replaced by Casework families you can edit in the
Properties palette. Families (in `families/claude_casework/`, loaded into the model):

| Family | Used for | Edit these instance parameters |
|---|---|---|
| CLAUDE_Base_Cabinet | island modules (drawer stack, sink base, dishwasher panel) | Overall Width / Depth / Height, Front 1 Height, Front 2 Height (top front takes the rest), Front 2 / Front 3 (drawer count), Door Pair, Show Carcass, Toe Height, Toe Recess, Grip Gap, Reveal, Front / Carcass / Toe Material |
| CLAUDE_Island_Top | stone counter + waterfall leg + sink cut-out | Overall Width / Depth / Height, Thickness, Waterfall Left / Right, Sink Cutout Center (from the family's left end), Cutout Width / Depth / Front Offset, Stone Material |
| CLAUDE_Panel | tall fronts, rear panels, end panel, rear structure | Overall Width / Depth (thickness) / Height, Elevation from Level, Panel Material |
| CLAUDE_Fluted_End_16x44 / _16x38.5 | fluted end block | Overall Height, Ribs Left End / Right End, Fluted Material (plan size fixed per family) |

Overall Width grows away from the family origin (its back-left corner); move the instance or use the shape handles
when an edit should grow the other way. Nothing is grouped any more; every island part carries Mark
"CLAUDE Island <unit> <part>", every tall front "CLAUDE 401B|401A <cell>". Sink, faucet, dispenser, air switch,
disposal and filter are hosted on the new faces, so they follow the counter and the sink cabinet. Dishwasher and
Gola channels were not touched. Undo steps: "CLAUDE panels as families", "Island <unit> as families" (x4),
"Kitchen sheets ID1.0/ID1.1 annotation" (x2, the regenerated island dims and their move).
Rebuild: `python -I scripts/tools/run_island_fam.py <unit> [--apply]` (delete ids come from the last apply log).
Families: `scripts/make_cab_families.py`, `scripts/make_panel_family.py`, helpers `scripts/fam_lib.py`.
Still DirectShapes: upper fluted bands, 3/32 in reveal strips, the hidden 1 in disposal mounts.
Not modelled in the cabinet family: LEGRABOX boxes and hinges (behind closed fronts).
Checks: `evidence/families/` (eye-level cameras, both sheets, island crops); errors in `PROJECT_MEMORY.md`.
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
