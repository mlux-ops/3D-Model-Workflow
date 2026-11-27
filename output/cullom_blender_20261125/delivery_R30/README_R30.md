# BL-R30 — Integrated Architectural and Site Presentation Model

**Project:** SHB Studio Job 26-030 — 2300 W Cullom Avenue, Chicago, IL 60618  
**Revision:** BL-R30  
**Baseline:** BL-R26 (including BL-R22 / BL-R21 historical lineage)  
**Status:** Coordinated design-review model; not for permit or construction.

## Native file
`Cullom_Phase1_R30_Integrated_Architectural_Site_Model.blend`

## What is included
R30 is a single native Blender file integrating the entire BL-R26 model and its site/garage option scenes, four R28 exterior presentation scenes and four R29 floor-specific cutaway review scenes. Existing historical scenes and accepted R26 site-review images remain preserved.

### Existing BL-R26 scenes
- Phase 1 main building (lower level, first floor, second floor, roof, vertical circulation, openings, doors, finishes and interiors)
- Phase 2 Option A and Option B final-property alternatives, separately selectable
- Two Phase 2 open-space test diagrams
- Four R22 garage coordination/elevation diagnostics
- Four R26 coordinated site aerial/plan scenes

### R28 exterior presentation scenes
- Cullom street facade
- Oakley frontage
- Rear alley relationship
- Rooftop terrace relationship

These use established project cameras and lighting, with vegetation canopy and distant GIS massing omitted only in their dedicated review view layers. The full neighborhood context and vegetation remain in the master model. The views are still context-coordination views, not signed elevations or survey-controlled renderings.

### R29 floor-specific cutaway diagnostic scenes
- Lower level
- First floor
- Second floor
- Roof

These scenes isolate the relevant floor collection for diagnostic review. They do **not** constitute accurate interior room perspectives or a substitute for plan-section coordination. The attempted top-down R27 plans and custom orthographic elevations were visually deficient and are not promoted into R30.

## Source authority
1. November 25, 2026 Phase 1 schematic PDF and four matching DXFs: latest reviewed Phase 1 layout. Schematic only, not permit/construction issue.
2. November 24, 2026 Phase 1 / Phase 2 strategy v2: phase scope, garage options, rear-yard/open-space strategy.
3. November 22, 2026 Revit recovery candidate: recovered source, not element-extracted or authority-assigned.
4. November 19 plat PDF: recovered and inspected but not georeferenced into the Blender local coordinate system.
5. G0.4 GIS block survey and G0.7 GIS exhibit: approximate / field verify. G0.6 is a surveyor placeholder.
6. SketchUp rev E/E-1 and earlier design references: visual design references, not dimensional authority.

## Revit extraction status
A supported Autodesk RevitExtractor / Revit Core Engine read-only attempt was made. RCE launched and emitted a generic `designDescription.json` identifying the RVT as an XRef source. It did not produce a usable element inventory, property database, SVF geometry, or model-view export. No actual Revit geometry was compared or synchronized. The unsigned custom Revit add-in was not loaded or approved. See `R30_REVIT_EXTRACTION_STATUS.md`.

## Survey / garage status
Option A remains 12 x 20 ft (240 SF). Option B remains 20 x 22 ft (440 SF). Both are unselected and schematic. The local X/Y axes are corrected in the R22 lineage, but exact parcel registration, setbacks, 15 ft circle / 225 SF open-space placement, Oakley curb cut/CDOT and engineering remain held pending signed survey and external decisions.

## Preserved sources and history
`source_recovery/` retains the Nov25 PDF, four DXFs, Nov19 plat PDF and Nov22 Revit recovery candidate. `history/BL-R26_Release_Immutable.zip` preserves the complete prior R26 release; that release itself preserves BL-R22 and BL-R21 history.

## Known presentation limitation
The R28 Cullom, Oakley and rear views are actual native-model views, but canopy occlusion remains in some angles and the Oakley elevation has a foreground trunk. R29 cutaways are diagnostic shells, not interior room perspectives. The model's interior room content remains available in the existing floor collections but requires section-box/visibility work and improved camera setup before owner-ready interior views.

## Outstanding professional holds
- Native Revit element-level extraction and geometry synchronization.
- Signed survey and precise EPSG:3435 registration.
- Final garage siting, setbacks and open-space geometry.
- Oakley curb cut/CDOT approval and driveway alignment.
- Garage structural, fire separation, overhead door track/opener and roof drainage.
- Owner selection of Option A or B.
- Improved unobstructed exterior elevations and actual interior perspectives.
- Accessible remote publication of the native `.blend` and release archive through the previously designated human-only upload handoff.

No owner, zoning, CDOT, structural, permit or construction approval is implied.
