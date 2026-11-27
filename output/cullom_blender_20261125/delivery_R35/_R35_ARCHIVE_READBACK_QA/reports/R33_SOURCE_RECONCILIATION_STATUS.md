# 2300 W Cullom — BL-R33 source recovery and execution status

**Job:** 26-030 · **Baseline:** BL-R32 · **Date:** 2026-11-27  
**Status:** Partial production; not an approved or construction release.

## Exact November 25 SketchUp source recovered

The project `4-BIM Models / 3. Sketchup` folder was found. Its top-level SketchUp source is:

- Drive title: `2300 Cullom - 11.17.26 - V2 revE.skp`
- Drive file ID: `18T1fVA_Gm8QBz-nsmTxuec_xBhip1nqm`
- Drive modified: 2026-11-25 22:42:24 UTC
- Size: 12,348,933 bytes
- SHA-256: `BD3D8F22A37B9AA77AAA75B66EEE76BE2891B7A5E6D067798DFF2CF2B77BB91D`
- Embedded SketchUp version marker: `24.0.594`

The file has been downloaded to `source/3D_Model_Candidates/2300_Cullom_V2_revE_saved_20261125.skp`. Its SHA-256 is identical to the older `2300_Cullom_V2_revE_latest_from_Drive.skp` already staged from the project root. Therefore, the Nov 25 Drive timestamp represents a save/copy of the same V2 revE binary, not a new geometry revision compared with that earlier binary.

The Nov 23 `id_source.skp` is a different 14,675,713-byte working copy, generated from `base_1122b.skp` for the interior-design sheet build. It is not a substitute for the exact Nov 25 source. Any prior window/stair comparison based on its extraction remains provisional until the Nov 25 source is opened directly.

## November 25 drawing package verified

The exact source ZIP `2300 W Cullom Phase 1 DXF (Nov 25).zip` was recovered from Drive file `1-QhBlLfkf5SaflTN9V1TSX6Xqjen-XwG`, size 445,357 bytes, SHA-256 `1C6917DB46B3176515C7739FCB63180396E29215EC6459E2E28425BCDFF6B50E`. It contains `P1_LL.dxf`, `P1_1F.dxf`, `P1_2F.dxf`, and `P1_RF.dxf`. All four extracted DXF files match the previously recovered copies byte-for-byte. The Nov 25 schematic PDF is also retained in `source/Nov25_Drawings/Phase1_Nov25.pdf`.

## SketchUp 2025 access hold

The installed SketchUp 2025 executable is version 25.0.660. Its Welcome screen reports that trials are no longer available for this version and offers `Add Classic License`; the licensing panel reports `No classic license found`. The newer SketchUp 2027 installation displays a separate free-trial start screen, but it was not substituted because the requested application is SketchUp 2025.

A user-side activation step was recorded as `ur_8ec6xkn9r7ce`. It requires opening SketchUp 2025 and activating an existing valid subscription/classic license in the app. No purchase or paid-plan change is authorized. Until activation is complete, the exact SKP cannot be opened and inspected in the requested application.

## Nov 25 drawing-to-R32 crosswalk completed

The exact A-101–A-104 DXF/PDF package was compared with the BL-R32 native Blender geometry. A detailed element crosswalk is in `reports/R33_NOV25_TO_R32_CROSSWALK.md`. The lower-level, first-floor, second-floor and roof-sheathing datum levels match the Nov 25 schedule. The three named 1F openings W104, W108 and W113 match the dimensions explicitly called out in the Nov 25 DXF; the DXF notes say the corresponding Revit openings must be resized. G01 remains an unresolved rear-passage hold, not a modeled door. The doghouse footprint remains discrepant (R32 about 15 ft 5 1/2 in x 12 ft 9 3/4 in; Nov 25 drawing 16 ft 1 1/2 in x 12 ft 4 1/4 in) and is not yet modified.

The 2F-to-roof stair was modified in BL-R33 by adding the 18th terminal riser/tread pair to both source collection instances. The rise is 7 5/8 in per the Nov 25 drawings; the 11.22 in straight terminal tread run is extrapolated from the existing flight pitch. Guard, handrail, headroom and final landing coordination remain open. This is not a fully coordinated stair.

## Original G0.4 block-survey exhibit recovered

The original November 17, 2026 G0.4 Block Survey Exhibit.pdf was recovered from the SHB shared Drive folder Zoning + Permitting / Block Survey and saved under source/Block_Survey/. The original PDF is 10,910,017 bytes, SHA-256 C4B8204079B20AEA014F7350DC8AAE4A4B219CD0213157745132AAE99CD03EEC. The matching 11x17 PDF is 10,908,859 bytes, SHA-256 961B2557B17D92D4191F8C1ED9C168E5603D522DB8F833C56133DDB0FFD41BA9. The companion Block Survey Data.xlsx (11,826 bytes; SHA-256 B7ED459B71D9E3DE0FBE6F466B04E5FD7107E6957B6A3CE07575E29CC9AD2EAC) and method/findings Markdown (12,223 bytes; SHA-256 4AA8D68BCA7519EFBD87B1626638820D12AF43A023B6EF3D286293BB4CEC0500) are retained.

The G0.4 sheet is explicitly preliminary for zoning review. It uses Cook County 2025 orthoimagery, current parcel GIS and Cook County 2022 building footprints in EPSG:3435. Its neighboring parcel and building dimensions are GIS-derived and approximate (the companion method document states roughly +/- 1-3 ft) and require field verification. This source is useful for site-context checks and address-specific parcel relationships, but it is not a signed survey or a source for survey-grade registration. The Nov 19 plat remains the subject-lot survey source, and no survey control tie to the local Blender coordinate system has been established.

Key site-context source distinctions: the G0.4 sheet identifies the subject as a 32 ft x 86 ft corner lot with no alley access; 4310 N Oakley is a separate 32 ft x 38 ft parcel that fronts Oakley and lies between the subject and alley; the neighboring 124 ft lots on the subject block face are the comparison group. Do not combine the split lot and subject parcel into one parcel. The survey document also expressly excludes three facing-block parcels from its statistics because the GIS footprints merge house and garage.
## BL-R33 work already produced locally

- New native Blender file: `Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend`
- BL-R32 native source was preserved unchanged.
- 17 registered rendered views exist. An additional PNG source_reconciliation_roof_stair_review.png is present but unregistered; the registered review view is source_reconciliation_roof_and_stair_review.png. The duplicate must be resolved before packaging.
- Rendering settings use Eevee ray tracing, fast GI, 96 samples and AgX high-contrast view transform.
- The roof enclosure outline and 18th-riser target marker are review-only diagnostics. The two 18th tread/riser mesh pairs were added to the native stair collections as a partial source-directed correction; their 7 5/8 in rise is drawing-supported, but the extrapolated 11.22 in run and terminal location are not independently dimensioned. No doghouse shell or broader architectural geometry was changed because the exact SketchUp geometry has not yet been inspected and registered.
- Fresh-open Blender 5.3.0 validation is recorded in reports/R33_NATIVE_QA_R01.json: 41 scenes, 17 R33 scenes, 6,355 objects, 4,052 mesh objects, 3,744 mesh datablocks, 382 materials, 37 images, 271 collections, 94 cameras, 1 built-in font, and no linked Blender libraries. All R33 scenes have cameras; zero missing unpacked images, fonts or linked libraries were reported. All 17 registered render files exist. BL-R32 file hash was recorded for baseline comparison.

The render set is a visual refinement of BL-R32, not a geometry-coordinated final render release. A contact-sheet review identified the upper stair as clipped, some interior camera crops as tight, and context views as insufficiently composed for final presentation. Context inspection confirms that street and Oakley views deliberately exclude the 2025 aerial canopy-interpretation and distant GIS-massing collections; rear-alley and rooftop views include these interpreted context objects and require a separate visibility/camera review. The tree geometry is explicitly an aerial-canopy interpretation, not verified species or surveyed tree geometry.

## Required next execution after activation

1. Open the exact recovered SKP in SketchUp 2025 and record its native model information and file hash.
2. Extract all level datums, wall and floor plate boundaries, openings, window/door frames, roof and enclosure geometry, all stair flights/landings, and interior partitions/assemblies using SketchUp API geometry and transformed instance bounds.
3. Compare the extracted SketchUp elements directly with BL-R32 native geometry and the four exact Nov 25 DXFs/PDF. Treat Nov 25 drawings as later documented changes only where the drawings actually show them; record unresolved conflicts rather than inventing placements.
4. Implement only source-supported changes in a successor Blender file; retain Phase 2 garage options separately and unselected.
5. Re-render and independently inspect full-resolution interior/exterior images from the accepted successor geometry.
6. Review and reconcile the duplicate roof/stair diagnostic PNG; correct camera and visual deficiencies only after source-safe geometry is established.
7. Fresh-open validate, package and publish the native model, source register, visual report and checksums into the existing Master Library, then read back the uploaded files.

## Release disposition

BL-R33 is a local working successor and diagnostic visual package only. Do not call the assignment complete, promote it to the controlling model, or claim publication until SketchUp 2025 inspection, element-level reconciliation, geometry implementation, final render review and Library upload/readback are complete.

