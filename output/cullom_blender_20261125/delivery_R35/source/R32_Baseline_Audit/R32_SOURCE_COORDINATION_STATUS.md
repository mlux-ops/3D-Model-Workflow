# R32 Revit / Survey Coordination Status — 2026-11-26

## Revit extraction alternatives attempted
1. Autodesk RevitExtractor 2025 / RCE read-only derivative export: RCE launched, but produced only generic `designDescription.json` XRef metadata. No SVF geometry, element inventory, PDB or view export was generated. RCE's installed utility implementation reports PDB generation switches hard-coded false.
2. Native Revit 2025 UI open and built-in export route: Revit Home was used to select the recovered `Revit_Recovery_20261122.rvt` in the native Open dialog. The Revit process became unresponsive during the open attempt (approximately 3 GB working set); no project document or export interface became available. The application was left intact; no process termination, file modification, or save was performed.
3. Unsigned custom `CullomRevitAudit.addin`: not loaded or approved.

## Result
No usable native Revit geometry export is available. No actual element-by-element comparison or Revit-to-Blender synchronization is claimed. A functioning compatible Revit installation and a trusted native IFC/DWG export or signed/approved API route remain necessary.

## Survey
The November 19 plat is preserved in the source packet, but no verified coordinate tie between plat control and the local Blender model was established. G0.6 remains a surveyor placeholder; G0.7 approximate GIS. Do not derive or invent EPSG:3435 coordinates from the raster/PDF image alone.

## Garage / external decisions
Option A and B remain mutually exclusive and unselected. Site registration, final setbacks/open-space placement, curb cut/CDOT, structure, fire separation, overhead-door track/opener and roof drainage remain unresolved.
