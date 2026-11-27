# 2300 W Cullom — BL-R33 Working Release

**SHB Studio Job:** 26-030  
**Status:** WORKING / NOT APPROVED / NOT FOR CONSTRUCTION  
**Baseline:** BL-R32 (preserved as immutable native .blend in history/)  
**Issue:** 2026-11-27

## Contents
- model/: editable native BL-R33 Blender model.
- history/: immutable BL-R32 native Blender baseline.
- renders/: 18 registered full-resolution PNGs. The two roof/stair review images are separate files but duplicate/alternate diagnostic views, not separate design views.
- source/: recovered Nov 25 SketchUp candidate, Nov 25 DXF/PDF package, exact DXFs, original G0.4 block survey exhibit and companion data/method files, baseline evidence.
- reports/: crosswalk, source reconciliation, native QA, render register, source hashes and context visibility audit.
- scripts/: Blender build/validation scripts and SketchUp 2025 extraction script.

## Verified
- Exact Nov 25 SketchUp candidate SHA-256: BD3D8F22A37B9AA77AAA75B66EEE76BE2891B7A5E6D067798DFF2CF2B77BB91D. It is byte-identical to the earlier V2 revE candidate, not a new geometry revision.
- Nov 25 DXF ZIP SHA-256: 1C6917DB46B3176515C7739FCB63180396E29215EC6459E2E28425BCDFF6B50E; all four DXFs match previous recovered copies.
- Nov 25 drawing-to-R32 crosswalk is included.
- Original Nov 17 G0.4 block survey exhibit and companion 11x17 PDF, workbook and method note are retained. G0.4 is preliminary zoning-review GIS/orthoimage work, not a signed survey.
- Blender 5.3.0 fresh-open QA is included. All 17 R33 scenes have cameras; all 18 registered render files exist; no missing unpacked images, fonts or linked Blender libraries were found.
- BL-R32 native file is preserved and unchanged.

## Holds
1. SketchUp 2025 native inspection is blocked by the licensing gate (Trial unavailable; No classic license found). User activation request ur_8ec6xkn9r7ce remains open. No purchase or paid-plan change was authorized; SketchUp 2027 was not substituted.
2. Doghouse discrepancy unresolved: Nov 25 roof drawing 16 ft 1 1/2 in x 12 ft 4 1/4 in (199.2 SF); R32 shell about 15 ft 5 1/2 in x 12 ft 9 3/4 in. No speculative resize committed.
3. 18th stair tread/riser pair added to R33. Rise is 7 5/8 in per drawing; terminal 11.22 in run is extrapolated from existing pitch. Landing, guard, handrail and headroom unverified. Not fully coordinated.
4. Rear passage G01 remains an owner-confirmation hold; no door fabricated.
5. Revit-native geometry extraction not achieved. No Revit-to-Blender element-level synchronization is claimed.
6. No verified survey tie between Nov 19 plat and local Blender coordinates. GIS-derived EPSG:3435 context is not survey registration.
7. Render outputs are refinement/diagnostic material, not accepted final architectural presentation. Image-by-image review and camera refinement remain incomplete.
8. Roof drainage, overflow, crickets, portal support, mechanical equipment/service clearances, exhaust routing, plumbing interfaces and other Phase 1 coordination items remain open.

## Release disposition
Traceable working handoff only; not an approved architectural model, permit set, construction model, or completed publication. Do not promote BL-R33 as controlling until exact SketchUp 2025 inspection, element-level reconciliation, source-supported implementation, visual acceptance, final QA and independent Library binary readback are complete.
