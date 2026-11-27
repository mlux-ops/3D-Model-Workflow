# SHB agent workflow remediation, R01

Date: 2026-11-25
Scope: inspect and unblock use of `SHB Jobs/00-001_SHB General/SHB Agentic AI Workflow` for 2300 W Cullom work.

## Authority recovered

The controlling folder is `F:\Shared drives\SHB Jobs\00-001_SHB General\SHB Agentic AI Workflow`.

The root README and the `09 Claude Project/CLAUDE.md` and `AGENTS.md` were recovered from the connected Drive copy. The agent instruction order is: `AGENTS.md`, then `CLAUDE.md`, then the Agent Constitution, then every task relevant SOP, then the job facts, decision log and open items. The Agent Constitution takes precedence over all SOPs. The milestone checklist owner column is the source of truth for job task ownership.

The current available SOP snapshots are the November 25 Agent Constitution, November 25 Drawing Production SOP, November 25 Operations SOP revision 2, November 23 Overseas Procurement SOP, and November 23 Accounting SOP. The local `01 SOP` folder still contains November 23 snapshots. The live Claude artifact link for the Constitution returned Page not found. Live `.url` files in the local folder could not be read. Do not claim that the snapshots have been reconciled to live text.

Project specific current sources recovered: November 25 agent prompt, November 25 document index, November 25 milestone checklist, and Phase 1 / Phase 2 plan version 2. The agent prompt states that the milestone checklist owner column governs if other documents disagree. The checklist and document index must be reopened before future date or file status claims.

## Remediation completed

1. Recovered the governing documents and current project source links through Google Drive instead of relying on inaccessible local file reads.
2. Confirmed the actual mounted shared drive is F:. G: is not mounted at the expected SHB Jobs path. Existing scripts that hard code G: are not portable to this workstation.
3. Retrieved the toolkit scripts from the connected Drive copy and checked syntax without running the applications or changing project files.
4. Python toolkit files passed `py_compile`. CAD library smoke test passed: `cadlib` imported, `Det` instantiated in memory, and one line entity was created without writing a deliverable.
5. All recovered SketchUp Ruby files passed `ruby -c`.
6. Lumion PowerShell files `label_sd.ps1`, `focus.ps1`, `lum.ps1`, and `cap.ps1` passed the PowerShell AST parser.
7. Preserved all source SOPs, local toolkit files, and project models. No shared files, rules, permissions, models, sheets, bids, or project records were modified.

## Remaining blockers and exact cause

### B01, local DriveFS read failure

F: exists and the workflow directory can be enumerated, but reading or copying ordinary files from the mount returns Windows `Incorrect function`. Both `Get-Content` and .NET `FileStream` reads fail. Two `GoogleDriveFS.exe` processes are running. The expected G: path does not exist. This is a local Drive for Desktop mount/read fault, not evidence that the cloud files are missing.

Safe operating workaround: use the authenticated Google Drive connector for reading current files and use local project staging for computation. Do not terminate DriveFS while it may be syncing. A user supervised quit and relaunch of Google Drive for Desktop, after confirming sync is complete, is required to test a mount repair.

### B02, stale local SOP snapshot

`01 SOP` contains November 23 snapshots. Newer November 25 snapshots are available in the `09 Claude Project/sop` Drive copy. The local `.url` files are not readable, and the Constitution's live Claude artifact URL returned Page not found. Do not edit SOP snapshots or live rules. Kuan must restore or replace the live artifact link if live text is required. Refreshing the local SOP library is a separate explicitly requested operation and must preserve prior snapshots in `_old`.

### B03, toolkit path and scratchpad coupling

The recovered toolkit is a set of Cullom examples, not a portable runtime. `cmd.rb`, `layout_pilot.rb`, `cap.ps1`, `lum.ps1`, `label_sd.ps1`, `tk_run.py`, `tk_build.py`, and `tk_build2.py` contain hard coded G: paths, a specific user Temp scratchpad, or a specific old SketchUp window title. `tk_build.py` requires `fail_log.py` and `tk_data.py` from that scratchpad. Those dependencies were not found in the toolkit folder or Drive search. `tk_run.py` expects a `RUNFILE` global and writes a fixed `tk.log` in the old scratchpad. These scripts must not be executed unchanged.

### B04, Revit document identity safety

The helper `rp.py` falls back to `__revit__.ActiveUIDocument.Document` when no explicit `doc` is supplied. It also contains numeric element ID helpers. This is not a sufficient document identity guard for the current multi project Revit environment. The Drawing SOP requires exact document identity, one bridge user at a time, named rollback safe transactions, checkout checks, and no unsafe modal dialog closure. The unrelated Huron Revit project must remain untouched. Do not execute the helper until a wrapper requires the expected Cullom document identity and bridge session explicitly.

### B05, screen automation calibration

Lumion capture scripts use fixed screen coordinates, old display assumptions, a specific `2300 Cullom - 11.13.26...SketchUp 2024` window title, and Lumion Pro 12.3. The current task must use live window discovery and current observed coordinates. Do not use these legacy capture scripts as is.

### B06, source vintage and dependency limits

The CAD detail scripts identify November 22 Revit exports and the prior CAD detail test as their geometry basis. They are not an authoritative replacement for the current November 25 Phase 1 schematic. Rebase source inputs before using them for current permit or construction geometry. The `smep.py` script imports an external `_set generator` directory and mutates the working directory during import. End to end CAD, Revit, SketchUp, LayOut and Lumion execution was not run because source dependencies and live application state were not fully validated.

### B07, no unified test harness

The workflow directory has no identified root test runner or test suite. Static syntax checks and the in memory CAD smoke test passed, but this is not an end to end validation of the drawing pipeline.

## Operating defaults until blockers are closed

1. Use Drive connectors for authoritative document retrieval; use F: only for enumeration until a supervised DriveFS repair is verified.
2. Resolve SHB Jobs paths from the actual mounted root, never assume G:.
3. Treat toolkit scripts as examples. Copy and adapt into the specific job kit only after source, application identity, dependencies, and output paths are verified.
4. For Revit, require an explicit Cullom document identity and bridge session. Never rely on the active document fallback.
5. For SketchUp and Lumion, discover the live window and calibrate controls from current observation. Never reuse stale screen coordinates.
6. Keep model changes scripted, named, idempotent, replayable, and logged in the job folder. Preserve previous revisions.
7. Unknowns remain HOLD items. People approve, sign, submit, send, and pay.
8. Use the live milestone checklist owner column for task ownership. Do not infer owner from the general SOP when the checklist differs.

## Required human or administrator actions

1. Confirm Google Drive for Desktop has completed syncing, then quit and relaunch it. Re test read access to the README and one small text file on F:. Do not delete or reset DriveFS cache.
2. Kuan to restore the current live Constitution artifact link or provide its current canonical link. Confirm whether November 25 local SOP snapshots should be refreshed into `01 SOP`.
3. The workflow owner to recover and version `tk_data.py`, `fail_log.py`, and the Revit bridge scratchpad dependencies into an approved job kit, without copying stale user Temp paths.
4. Revit bridge operator to establish an explicit Cullom document identity and session before any Revit work. Keep the Huron document untouched.
5. Recalibrate Lumion and SketchUp capture automation on the current workstation before using it.

## Verification boundary

This report records observed directory contents, Drive retrieved document contents, script syntax checks, and a non writing CAD library smoke test. It does not certify City compliance, model correctness, drawing issue readiness, Revit execution, Lumion rendering, or any external approval.
