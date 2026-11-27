# R30 Revit Extraction Status — 2026-11-26

## Safety / authorization
The custom `CullomRevitAudit.addin` and its locally built DLL are unsigned. The security prompt was not approved, and the add-in was not loaded. No bypass or trust exception was applied.

## Supported read-only workflow attempted
The installed Autodesk RevitExtractor 2025 utility and its Autodesk Revit Core Engine (RCE) were used, not the unsigned custom add-in. The RCE process launched for `Revit_Recovery_20261122.rvt` and opened the Revit 2025 runtime. The extractor emitted `output/designDescription.json` with a generic XRef design object referencing the source RVT.

The available R04 extractor log ends immediately after a `DSM_DocumentResource` notification for `designDescription.json`. The output directory contains no SVF geometry, view export, element inventory, property database or model-coordinate derivatives. The extraction therefore did not yield usable architectural geometry. No element-level Revit comparison or synchronization is claimed.

An earlier R03 attempt specified an invalid `ATFRevitRCEHost.exe` path and failed. R04 corrected the RCE path to the Revit 2025 installation directory and launched RCE, but still stopped before usable geometry derivatives. The installed RevitExtractor build reports `GeneratePropertyDB` and `GenerateExtendedPropertyDB` as hard-coded false in its utility getter IL; the `pdb` index field configures storage, not the generation switch. A local reflection inspection of the installed utility confirmed this behavior.

## Source identity
- Recovered RVT: `source_recovery/Revit_Recovery_20261122.rvt`
- SHA-256: `471491D987ABDADF3D899441E6D0FEAD1FF24A0B321E09831F117FE3B433A8D9`
- Size: 168,833,024 bytes
- Saved version: Revit 2025 (from extractor log)
- Model GUID observed by RCE: `0ad5b1a6-949b-4ef7-9c51-eb85db1cd2fc` (R04 attempt; no geometry result)

## Required next step
A successful native element/geometry export is still required. Use a trusted supported Revit API/export path (for example, Autodesk's built-in IFC/DWG export from the native UI or a signed, approved Autodesk workflow). Do not load the unsigned custom audit add-in. If the available Revit installation cannot complete a supported native export, the source model must be opened/exported in a functioning compatible Revit installation by an authorized operator.
