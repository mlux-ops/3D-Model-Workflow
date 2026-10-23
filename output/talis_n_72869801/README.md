# hansgrohe Talis N bar faucet, U-style, 1.5 GPM - 72869801 Steel Optic (Revit 2025)

RFA: `output/talis_n_72869801/Hansgrohe_Talis_N_Bar_Faucet_72869801_Steel_Optic_R2025.rfa`
(491,520 bytes, rev 2, 2026-10-23). Branch `claude/talis-n-faucet-rfa-67398d`.

Status: **technical pass** (verifier exit 0), **visual verdict ACCEPTED** for rev 3 (REVIEW.md).
**Delivered** 2026-10-23: `Hansgrohe_Talis_N_Bar_Faucet_72869801_Steel_Optic_R2025_Package.zip`
(11,165,334 bytes, SHA-256 cf4c67d4...3f32) in Google Drive 3D Model Workflow / 3D Models,
file id 1YZ-b-i3nMvBDDlJ0EBHn3U8msiSXTmtN (`drive_delivery.json`).

Rev 3 differs from the drawing where the reviewer asked: top run 22 deg (drawing 14.6), flat
4.2 x 9 mm lever flush with the hub end, vertical body rear at 23.5 mm (INFERENCES.md).

## Family

- Category Plumbing Fixtures, face based (Generic Model face based.rft), not always vertical.
  Place on a countertop or any horizontal top face; the origin is the mounting-hole centre.
- Type `72869801 - Steel Optic`. Spout points toward -Y (the user), lever on the user's right.
- Material parameters (type): `Faucet Finish` (Steel Optic), `Aerator Finish`,
  `Mounting Hardware Finish`. Subcategories: Faucet Body, Aerator, Mounting Hardware.
- Instance Yes/No `Show Mounting Shank` (default Yes) hides the 34 mm x 78 mm below-deck shank.
- Fixed dimension parameters (record the geometry; the family does not flex): Overall Height
  305 mm, Spout Reach 152, Spout Outlet Height 213, Spout Projection 165, Base Length 54,
  Base Width 45, Mounting Hole Diameter 38, Max Deck Thickness 60.
- Identity: Manufacturer hansgrohe, Model 72869801, Finish "Steel Optic (801)", URL of the
  product page, Model Accuracy Notes.
- Not modelled: supply hoses, mounting set, MEP connectors, brushed grain, printed logo.

## Sources and dimensions

Dimensions come from the hansgrohe assembly instructions hruh1222, page 5 (72869XX1 drawing),
in millimetres; the inch callouts are rounded conversions and lose where they disagree
(INFERENCES.md lists each conflict). The pro product page blocks scripted downloads; it was read
in a browser and the drawing PDF and render were downloaded from assets.hansgrohe.com.
Copies: `references/talis_n_72869801/`.

Measured in the reopened RFA (Solid.IntersectWithCurve rays and native face bounds, tolerance
0.025 in = 0.635 mm): overall height 305.000, outlet height 213.000, outlet front 164.42 (165),
riser and leg 25.000, flange 54.000 x 45.000, hub rear 36.000, handle side 63.000, lever top
185.000, shank 34.000 x 78.000, and 11 more. Hosted on a floor top face at 36 in: normal dot 1,
7 rays re-measured, all three material parameters reach faces, zero warnings. Details in
`validation.json`; the verifier re-derives every value from the raw segments.

## Rebuild

Route A (pyRevit CLI starts its own Revit; never touches an open session):

    powershell -ExecutionPolicy Bypass -File "E:\Claude\3D-Model-Workflow\.claude\worktrees\talis-n-faucet-rfa-67398d\output\talis_n_72869801\run_talis.ps1"

Exit code is the verifier's: 0 pass, 1 fail, 2 blocked. Route B, inside an open Revit:
`pyrevit extensions paths add "<checkout>\output\talis_n_72869801\pyrevit"`, Reload, then
TalisN tab > Build Talis N; afterwards run `source\verify_talis.py`.
Comparison sheets: `python source\compare_talis.py` (needs pillow).

## Delivery

After REVIEW.md records `Visual verdict: ACCEPTED`: `source\package_talis.py` builds
`Hansgrohe_Talis_N_Bar_Faucet_72869801_Steel_Optic_R2025_Package.zip` (RFA, docs, evidence,
source, references) and its manifest; the ZIP then goes to Google Drive
3D Model Workflow / 3D Models and is verified by file id.
