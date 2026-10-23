# Path audit: output/talis_n_72869801

No user, drive or OneDrive path is hard-coded. The repo root is resolved at run time:
`TALIS_REPO_ROOT` (set by `run_talis.ps1`), then a walk up from the builder's own
`__file__`; a root must contain `AGENTS.md` and `output/talis_n_72869801/source/talis_geometry.py`.
The run that produced the RFA recorded `repo_root_source: TALIS_REPO_ROOT` and
`repo_root: E:\Claude\3D-Model-Workflow\.claude\worktrees\talis-n-faucet-rfa-67398d` in `validation.json`.

Fixed machine paths (checked with `Test-Path` before anything runs; exit 2 BLOCKED if missing):
pyRevit CLI from the first of `C:\Program Files\pyRevit-Master\bin`, `%APPDATA%\pyRevit-Master\bin`,
`D:\Games\pyRevit-Master\bin` holding both `pyrevit.exe` and `cengines\CPY3123\python.exe`;
`C:\Program Files\Autodesk\Revit 2025\Revit.exe`;
`C:\ProgramData\Autodesk\RVT 2025\Family Templates\English-Imperial\Generic Model face based.rft`.

## Write call sites

| File | Line | Write | Guard |
|---|---|---|---|
| source/build_talis.py | 125 | `validation.json` | `out_path()` (raises if outside the run dir) |
| source/build_talis.py | 128 | `logs/validation-<start>.json` (per attempt) | `out_path()` |
| source/build_talis.py | 400 | `ExportImage` to `evidence/<prefix>*` | `out_path('evidence', prefix)` |
| source/build_talis.py | 532 | `SaveAs` of the RFA | `out_path(RFA_NAME)` |
| source/build_talis.py | 117 | `os.makedirs` for parents | inside `out_path()` |
| source/package_talis.py | 80, 95 | package ZIP and `package_manifest.json` | its own `out_path()` (run dir only) |
| source/compare_talis.py | 68, 97 | comparison sheets in `evidence/` | fixed join under the run dir |
| run_talis.ps1 | - | `logs/run-start.txt`, `logs/pyrevit-<stamp>.log`, `logs/validation-previous-<stamp>.json`, moves earlier RFAs to `logs/attempt-rfas/` | `$PSScriptRoot`-relative only |

Reads only: `verify_talis.py` (validation.json, run-start.txt, exports), the pushbutton
(reads the builder next to itself), `compare_talis.py` (references/talis_n_72869801/).
Revit documents: the builder creates a family document and a project document, saves only
the RFA, and closes both without saving the project. It never opens or modifies another model;
the runner logs the Revit PIDs that were already running and never touches them.
