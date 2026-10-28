---
name: revit-live-edit
description: Use when asked to edit, build into, measure, annotate or export views of a cloud Revit model that is OPEN in the owner's Revit (pyRevit Routes, KitchenTools extension, RevitMCP) - kitchen fit-outs, islands, sheets and elevations, Casework families placed in the project, DirectShapes, view exports, 1527 N Wieland. Not for building a standalone RFA kit (use rfa-family).
---

# Live edits of an open Revit model (1527 N Wieland kitchens)

Everything here was learned 2026-10-24 to 2026-10-26 on the 1527 N Wieland cloud model while
rebuilding four kitchens and refining sheets ID1.0 / ID1.1. Full history with dates, ids and
causes: the 1527 Wieland entries at the end of `PROJECT_MEMORY.md` and
`output/1527_wieland/kitchens/README.md`. `AGENTS.md` and `WORKFLOW.md` win where they differ.

## Ground rules

- **Never Sync with Central, never save.** The owner reviews in their session and syncs. Say so
  in every report.
- **Measure, then build, then measure again.** The island delivery was rejected once because the
  build log said ok while the sink hung through the doors. Before any report, run a numeric
  probe of every placed element in the object's own frame (`scripts/probe_island_fit.py`,
  `probe_box_hits.py`, `probe_named.py`) and export a camera from where the user will stand.
  An anomaly in a check image is a defect until a measurement proves otherwise.
- **Check an element from the side it is meant to be seen from** (a fluted band built on the
  niche back face was invisible from the room).
- **Sweep the volume you rebuilt for leftovers** with a `BoundingBoxIntersectsFilter` (old sinks,
  seam strips, markers); deleting a group does not delete hosted fixtures.
- **Dry run first**: every apply script takes `dry_run` (default true), runs in a transaction
  that is rolled back, and reports warnings. Re-run with `dry_run false` only after reading the
  dry-run result.
- **Read `Transaction.Commit()`'s status**, never print "committed" from the transaction name; an
  unanswered warning dialog rolls back or blocks Revit. Delete warnings in an
  `IFailuresPreprocessor`.
- **Log every error** in `PROJECT_MEMORY.md` the same task (binary CRLF append through a small
  `scripts/tools/append_memory<N>.py`; see `append_memory7.py`). No Python heredocs on this
  machine: two failed with "unexpected EOF" and one mangled backslashes. Write files with the
  Write tool and run them as files; build JSON args in CPython, never by shell escaping.

## Pipeline

1. `E:\pyRevit Extensions\KitchenTools.extension\startup.py` exposes `GET /kitchen-tools/ping`
   and `POST /kitchen-tools/exec` on localhost:48884. Only `.py` files under
   `...\native-revit-workflow-8fafd0\output\1527_wieland\kitchens\scripts` run. From any other
   worktree use `scripts/tools/run_here.py <script> [json]` (copies the script and
   `kitchen_lib.py`, `sheet_lib.py`, `fam_lib.py` into that folder, then posts). Those copies
   appear as untracked files in the native worktree and duplicate the tracked scripts; two
   sessions editing the two trees diverge, so prefer one worktree per Revit task.
   **Island builders**: the live one is `build_island_fam.py` via `tools/run_island_fam.py <unit>
   [--relayout] [--apply]` (editable Casework families). `build_island.py` / `tools/run_island.py`
   (DirectShapes) are history only; never run `run_island.py --rebuild` on the current model.
2. Script globals: `uiapp uidoc doc args log result`. IronPython 2.7: no generators in exec'd
   scripts, no f-strings, `execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))`.
3. `tools/run_in_revit.py` prints at most 60,000 characters; read the full reply from the last
   line of `logs/exec_log.jsonl`. A refused connection writes nothing there, so
   `tools/last_reply.py` shows the previous call; read the runner's stdout.
4. Route calls run only when Revit is idle. A modal dialog or a busy owner blocks them for
   minutes (16-23 min seen). Tell the user promptly instead of polling; `ROUTE_UNREACHABLE`
   with no `Revit` process means Revit is closed.
5. RevitMCP tools (`list_views`, `export_active_view_image`, `get_element_properties`, ...) are
   for reading and exports; edits go through the route.
6. Exports: `export_mirrored_camera.py` (mirror an existing camera), `export_island_cam.py`
   (camera in an island's u/v/z frame), `export_views.py` (views and sheets to PNG). Always
   duplicate a working perspective view and replace its orientation: a fresh
   `View3D.CreatePerspective` exports a thumbnail. The camera up vector is
   `right.Cross(fwd)` with `right = fwd.Cross(Z)`. Keep eye points inside the room (the cooking
   aisle is about 4 ft wide).
7. Handing work to another Claude session: the app's classifier may refuse the `start_session`
   brief call. Write the brief to a file in the kitchens folder (see
   `output/1527_wieland/kitchens/BRIEF_sheets_ID1.0_ID1.1.md`) and tell the user to paste it.

## Geometry and API facts (measured, not assumed)

- **Local frame**: u along the run, v into the object from its front, z above the level;
  `W(u,v,z) = XYZ(ox + VS*v/12, oy + u/12, oz + z/12)` with `VS = -1` for the mirrored unit.
  Mirror plane x = -532.7004; levels 1ST z 6.6667, 4TH z 38.6667; kitchen rooms are unbounded,
  so use the `ENVELOPES` boxes in `kitchen_lib.py`.
- **DirectShape** material comes only from painting each face (`doc.Paint`); `SolidOptions`
  materials are ignored; a fresh DirectShape needs `doc.Regenerate()` before its geometry is
  read; the user cannot edit DirectShapes (no grips, no parameters). Prefer Casework families
  when the user will edit (`scripts/fam_lib.py`, `make_cab_families.py`, `build_island_fam.py`,
  families in `output/1527_wieland/kitchens/families/claude_casework/`).
- **In-place families** cannot be opened with `EditFamily`; paint with `face.Reference.ElementId`
  on instance geometry; seams are `Line` geometry (`IncludeNonVisibleObjects`);
  `InstanceVoidCutUtils` is rejected by Revit for some cuts, fall back to thin DirectShape strips.
- **Overlay panels hide whatever is cut into the face behind them**; model seams in the panels.
- **Point-placed families**: some families (ISE 80019 disposal, Kohler K-77685-NA) are locked to
  world z 0 and ignore `MoveElement` and host-offset parameters; host them on a DirectShape or
  Casework face. Level-based instances cannot rotate about horizontal axes. Curve-based
  families (Gola) ignore curve Z: set the lift through `INSTANCE_FREE_HOST_OFFSET_PARAM`.
  Face-hosted copies stay on the source face under `MirrorElements`; copy by translation.
- **Family axes differ per family**: measure them. Blanco 443306 length is family X; Talis N
  spout is family -Y; Hansgrohe dispenser spout is family +X; the Gola L line must run -u on a
  +1 island so the profile sits behind the front plane.
- `CopyElements` returns copies in a different order than the source list: match by nearest
  translated bbox, not by zip. Bounding boxes include hidden carcasses; measure visible solids.
- Iterating a `FilteredElementCollector` while deleting raises "iterator cannot proceed":
  `list(collector.ToElements())` first. Do not read an element after deleting it.
  `FamilyManager.Set` needs `NewType("Standard")` first. `Document.Close` hides the real
  exception when a sub-transaction is open: roll back in `finally` first. `doc.LoadFamily` needs
  its own transaction. A void does not cut an extrusion made by API: `doc.CombineElements`.
- Sheets: dimension references from `GetInstanceGeometry()` of an in-place family with a
  non-identity transform are mispositioned; read `GetSymbolGeometry()` and apply the instance
  transform (`sheet_lib.find_face_ref`). `DB.Reference(level)` dims do not draw in every
  elevation; reference the floor's top face. After `Viewport.SetBoxCenter` reset every title's
  `LabelOffset`. Text width at 1:24 for 1/16 in Arial is about 0.10 ft per character, not 0.085.
  Delete the `ElevationMarker`, not just the view, when removing a temporary elevation.

## Done means

Numeric probe matches intent, eye-level and detail exports inspected at full size, leftovers
swept, warnings count compared with the earlier count, errors logged, README section written,
commit made locally only when the user says so. Project `.rfa` copies of other branches'
deliverables stay out of commits; Claude-authored families under
`kitchens/families/claude_casework/` follow the `CLAUDE_Gap_Void_*` precedent.
