# 2300 W Cullom — BL-R33 Working Release

**SHB Studio Job:** 26-030  
**Status:** WORKING / NOT APPROVED / NOT FOR CONSTRUCTION  
**Baseline:** BL-R32 (preserved as an immutable native .blend in `history/`)  
**Issue:** 2026-11-27

## Contents

- `model/` — native editable BL-R33 Blender model.
- `history/` — immutable BL-R32 native Blender baseline; no prior release was overwritten.
- `renders/` — 18 registered full-resolution PNG outputs. `source_reconciliation_roof_stair_review.png` is a duplicate/alternate diagnostic of the registered `source_reconciliation_roof_and_stair_review.png`; both are retained for traceability and must not be mistaken for separate design views.
- `source/` — recovered November 25 SketchUp candidate, November 25 drawing source package, exact extracted DXFs, G0.4 block survey exhibit and companion files, and baseline source evidence.
- `reports/` — source crosswalk, source reconciliation, native QA, render register, source hashes and context visibility audit.
- `scripts/` — Blender build/validation scripts and the SketchUp 2025 native extraction script.

## Verified

- Exact November 25 SketchUp candidate recovered; SHA-256 `BD3D8F22A37B9AA77AAA75B66EEE76BE2891B7A5E6D067798DFF2CF2B77BB91D`. It is byte-identical to the previously recovered V2 revE candidate, not a new geometry revision.
- November 25 DXF ZIP recovered and verified; SHA-256 `1C6917DB46B3176515C7739FCB63180396E29215EC6459E2E28425BCDFF6B50E`; all four DXFs match the earlier recovered files byte-for-byte.
- November 25 drawing-to-R32 crosswalk is documented in `reports/R33_NOV25_TO_R32_CROSSWALK.md`.
- Original November 17 G0.4 block survey PDF and companion 11x17 PDF, workbook and method note are preserved. G0.4 is preliminary zoning-review material based on GIS/orthoimagery, not a signed survey.
- Blender 5.3.0 fresh-open QA is recorded in `reports/R33_NATIVE_QA_R01.json`. The model opens; all 17 R33 scenes have cameras; all 18 render-register files exist; no missing unpacked images, fonts or linked Blender libraries were found.
- BL-R32 native file remains preserved in `history/` and was not overwritten.

## Explicit holds / limitations

1. SketchUp 2025 native inspection is blocked by the app's licensing gate (`Trial unavailable`, `No classic license found`). The user activation request `ur_8ec6xkn9r7ce` remains open. No paid plan or purchase was authorized. SketchUp 2027 was not substituted.
2. The doghouse footprint discrepancy is unresolved. November 25 roof drawing is 16'-1 1/2" x 12'-4 1/4" (199.2 SF); existing BL-R32 shell is about 15'-5 1/2" x 12'-9 3/4". No speculative shell resize was committed.
3. The 18th stair tread/riser pair was added in the local R33 successor. Rise is 7 5/8" per the drawing; terminal 11.22" run is extrapolated from existing pitch. Landing, guard, handrail and headroom are unverified. The stair is not fully coordinated.
4. Rear passage G01 remains an owner-confirmation hold; no door was fabricated.
5. Revit-native geometry extraction was not achieved. No Revit-to-Blender element-level synchronization is claimed.
6. No verified survey tie exists between the November 19 plat and local Blender coordinates. Do not treat GIS-derived EPSG:3435 context as survey registration.
7. Render outputs are visual refinement/diagnostic material, not final accepted architectural presentation. Image-by-image review and camera/geometry refinement remain incomplete.
8. Roof drainage, overflow, crickets, portal structural support, mechanical equipment/service clearances, exhaust routing, plumbing interfaces and selected other Phase 1 coordination items remain open as described in the source crosswalk and status report.

## Release disposition

This package is a traceable working handoff, not a final approved architectural model, permit set, construction model, or completed publication. Do not promote BL-R33 as the controlling model until exact SketchUp 2025 native inspection, element-level reconciliation, source-supported geometry implementation, full visual acceptance, final native QA, and independent Library binary readback are complete.
