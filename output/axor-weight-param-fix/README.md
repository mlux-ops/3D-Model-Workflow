> SUPERSEDED 2026-11-23: these Number copies were the wrong direction. The conflict was in the 140 W Huron model, which was fixed back to Text (see PROJECT_MEMORY.md). Do not load the files in `fixed/` into Huron or Belmont; use the manufacturer originals.

# AXOR Universal Rectangular RFAs: Weight Net (Kg) shared parameter fix

Date: 2026-11-22. Branch: claude/rfa-error-fixes-28b707.

Load error: shared parameter "2ec69171-2ed7-43a5-bee7-c504ed385854" "Weight Net (Kg)" is Text in the family
but Number in the project.

Fixed copies (originals in `C:\Users\cowey\Downloads` are untouched):

- `E:\Claude\3D-Model-Workflow\.claude\worktrees\rfa-error-fixes-28b707\output\axor-weight-param-fix\fixed\16__Sanitary_Accessories_AXOR_42605XXX-AXOR-Universal-Rectangular-Soap_rfa.rfa`
- `E:\Claude\3D-Model-Workflow\.claude\worktrees\rfa-error-fixes-28b707\output\axor-weight-param-fix\fixed\16__Sanitary_Accessories_AXOR_42626XXX-AXOR-Universal-Rectangular-Towe_rfa.rfa`

Change: the Text shared parameter was replaced by the same GUID and name as a Number shared parameter, same group,
value kept (soap dish 400, towel rail 1.2). The other shared parameters and all geometry are unchanged.
The soap dish weight of 400 is the manufacturer's value and is implausible as kilograms; it was preserved, not corrected.

Evidence: `validation.json` (technical_pass true). In a disposable project that owns the GUID as Number, both originals
failed to load with the exact error text (control) and both fixed copies loaded. Not tested against the Belmont project;
no visual review (parameter-only change). Builder: `source/fix_axor_weight_param.py`, run with `pyrevit run` in a new
Revit process. `logs/` holds earlier attempts (see PROJECT_MEMORY.md for the errors).
