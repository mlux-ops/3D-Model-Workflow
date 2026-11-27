# BL-R32 — Integrated Interior / Exterior Presentation Successor

**Project:** SHB Studio Job 26-030 — 2300 W Cullom Avenue, Chicago, IL 60618  
**Revision:** BL-R32  
**Baseline:** BL-R31, preserving BL-R30 and BL-R26  
**Status:** Native design-review model and presentation release; not for permit or construction.

## Native file
`Cullom_Phase1_R32_Interior_Exterior_Presentation.blend`

## Integrated content
R32 retains the entire BL-R30 model, all original R26/R30 scenes, all 11 R31 room-camera scenes, and two exterior presentation scenes with the interpreted tree canopy and distant GIS massing excluded only in those dedicated view layers. The source vegetation and context geometry remain intact in the master model and other scenes.

### Interior perspectives — 11 views
- Kitchen
- Living and gallery
- Dining
- Powder room
- Primary bedroom
- Primary bathroom
- Bath 2
- Lower-level spa vanity
- Bedrooms 1, 2 and 3

These are rendered from the existing BL-R30 dedicated interior cameras and the corresponding CAD-derived floor collections. No new hidden walls, fit, rough-ins or installation details were invented. They are useful design-coordination perspectives but remain limited by the existing schematic geometry, incomplete ceiling/door/trim detail, and proxy/visual-intent components.

### Exterior perspectives — 2 views
- Cullom street clear
- Oakley frontage clear

These use the established R28 cameras. R32 corrected the prior visibility-layer issue by reopening the scene and applying the exclusions after layer trees were materialized. The result removes the interpreted vegetation canopy and distant GIS massing from these two review scenes without deleting source geometry. Adjacent buildings remain in view; the site context is simplified compared with the master scene.

### Existing R26 site alternatives
Both garage alternatives remain preserved as mutually exclusive, unselected alternatives. Existing R26 site aerials and plans remain included. Garage A: 12 x 20 ft / 240 SF. Garage B: 20 x 22 ft / 440 SF.

## Source and Revit status
R32 contains the recovered Nov25 Phase 1 PDF, four DXFs, Nov19 plat and Nov22 Revit candidate from R30. The Nov25 PDF/DXFs remain latest reviewed Phase 1 layout. The supported Autodesk RCE attempt and subsequent native Revit UI open attempt did not yield a usable geometry export. Revit 2025 became unresponsive while opening the recovery candidate; no native export was completed. The unsigned custom add-in was not loaded. No Revit synchronization is claimed.

## Survey / site holds
The Nov19 plat remains unregistered to the local EPSG:3435 model coordinates. G0.6 is a surveyor placeholder and G0.7 approximate GIS. Exact parcel registration, setbacks, 15 ft circle / 225 SF open-space location, curb cut/CDOT, engineering and owner option selection remain pending.

## Preserved history
`history/BL-R26_Release_Immutable.zip` preserves the complete R26 release; R26 preserves R22 and R21. The R30 package and all prior release manifests/records are retained in the R32 release ZIP.

## Outstanding
- Successful trusted read-only Revit element/geometry export and comparison.
- Signed survey control and georeferencing.
- Final garage siting, setbacks/open-space, curb cut/CDOT and engineering decisions.
- Further room detail and more developed interior presentation where source authority permits.
- Final owner decision between Option A and B.
- Human-only browser upload handoff `ur_d0w2dzoo1o9p` remains pending and untouched. R32 binary files remain local-only until separate authorized publication.

No owner, zoning, CDOT, structural, permit or construction approval is implied.

## Presentation navigation
R32_IMAGE_GALLERY.html is a local HTML gallery of all 17 original PNGs. R32_VIEW_PROVENANCE.csv maps each image to its exact native Blender scene, camera/source collection and qualification. R32_GALLERY_MANIFEST.json records byte counts and SHA-256 hashes for the images.
