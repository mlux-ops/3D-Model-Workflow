# Brief: refine kitchen sheets ID1.0 / ID1.1 for vendor RFQ

Paste this into the new session (the app refused to send it automatically).

## Task

Refine the two kitchen sheets ID1.0 and ID1.1 of the 1527 N Wieland model (open in the user's Revit 2025.4, cloud model
`Autodesk Docs://25-006 1527 N Wieland St/25-006 1527 N Wieland.rvt`) to top quality, ready for a cabinet vendor to price
from (RFQ). The elevations on the duplex sheet (ID1.1) specifically need work. Finished product: accurate, clear, crisp.

Start by reading `output/1527_wieland/kitchens/README.md`, `output/1527_wieland/kitchens/KITCHEN_INVENTORY_2026-10-24.md`
and the 1527 Wieland entries at the end of `PROJECT_MEMORY.md`. Then inventory both sheets with the RevitMCP tools
(`list_views`, `get_active_view_info`, `get_active_view_elements`, `export_active_view_image`) and the pyRevit route
(`output/1527_wieland/kitchens/scripts/tools/run_in_revit.py <script> [json]`; only `.py` under `kitchens/scripts` run;
script globals `uiapp/uidoc/doc/args/log/result`; IronPython, no generators): which views sit on each sheet, their
crop/scale/detail level/view template, what the elevations show today, which dimensions, tags, keynotes, material callouts
and schedules exist. Export each sheet and each elevation as PNG into `output/1527_wieland/kitchens/evidence/` and look at
them before changing anything.

Then bring them to vendor quality, working through pyRevit scripts in the user's open session (never Sync with Central; the
user syncs after review):

- elevations of every cabinet run per unit (triplex 101B/101A on ID1.0, duplex 401B/401A on ID1.1) at a consistent scale,
  clean crops, correct detail level, the rebuilt islands visible (cooking side and stool side);
- overall and cabinet-module dimension strings, counter height, upper-cabinet heights, appliance openings dimensioned to
  the schedule (A6 Miele G 5051 SCVi, Miele KM 3054-1 hob, P4 Blanco 443306, P1 Talis N, P2 dispenser, H1 Richelieu Gola);
- material/finish callouts (Cabinet Wood Veneer tall and island, Laminate Linen Glossy base, fluted veneer band over
  Cabinet Light Wood uppers, Countertop stone, Blum LEGRABOX / CLIP top hardware);
- a cabinet legend or schedule where it helps a vendor count boxes; consistent titles and view names; no stray
  annotations; nothing clipped.

Export the finished sheets to `evidence/` and inspect them at full size before calling anything done; measure rather than
assume (the island work was rejected once for exactly that). Log every error and its solution in `PROJECT_MEMORY.md` as you
go (CRLF binary append via a small script in `kitchens/scripts/tools/`, no heredoc backslashes). Document the sheet changes
in the kitchens README. Commit locally when the user has reviewed and says so (no project `.rfa` files in commits; commits
end with `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`). Give full absolute paths in replies.

## Background

The previous session brought all four 1527 Wieland kitchens (triplex 101B/101A on level 1ST z 6.6667, duplex 401B/401A on
4TH z 38.6667; unit B north, 101A/401A are mirrors about x = -532.7004) up to the north-triplex design: mirrored fit-out,
Miele KM 3054-1 hobs, fluted veneer band over light-wood uppers, veneer tall cabinets, glossy laminate bases, 3/32 in seams,
and four rebuilt islands (DirectShape groups `CLAUDE Island <unit>`, ids in
`output/1527_wieland/kitchens/logs/island_<unit>_apply.txt`; waterfall stone counter, fluted end block, 12 in seating
overhang, Blum LEGRABOX stacks, Gola L channels, Blanco 443306 undermount, Miele dishwasher). All of it is committed locally
on branch `claude/native-revit-workflow-8fafd0` (latest `c6a0d55`), not pushed; the user has synced the model. Live edits
run through a pyRevit Routes extension (`E:\pyRevit Extensions\KitchenTools.extension`, localhost:48884) and the runner
`kitchens/scripts/tools/run_in_revit.py`; RevitMCP tools read/export. Route calls only run when Revit is idle (modal dialogs
block). The schedule of fixtures lives on drafting views ID1.0/ID1.1 (ids 17992826, 17992833); the kitchens README lists view
ids used for checks. The user is a designer who reviews screenshots critically; the last island delivery was rejected for
defects that a numeric measurement and an eye-level camera would have caught, so verify from the finished sheet image, not
from a build log.
