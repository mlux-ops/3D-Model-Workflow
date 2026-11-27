# 2300 W Cullom - BL-R19 Architectural Coordination Release

**Status:** working architectural coordination model; not a permit set and not for construction.

## Baseline and scope

R19 is a new native Blender successor built from the published BL-R18 adjacent-context scene. R18 remains preserved and unchanged. R19 retains the Phase 1 building registration, context buildings, street/sidewalk/curb/parkway/driveway/alley/terrain and vegetation context, address-specific façade studies, existing cameras, original scene collections, material library and packed source images.

R19 adds the plan-derived door assembly visualization, the three owner-directed first-floor window width revisions, a roof-paver pattern, the main roof cover design-intent envelope and explicit coordination holds. It does not claim to complete structural, code, MEP, product or installation design.

## R19 changes

### Doors

- 27 tagged plan locations are represented in the door manifest: B01-B11, 102, 103, 106 and 201-213.
- G01 is represented as a hold because the current plan shows an open rear passage; owner confirmation is required before adding a door.
- B06 remains a tagged geometry hold because the available plan does not resolve a reliable leaf/swing.
- B01/B02 are shown as current-plan closet bypass doors. The older ID set's French-door proposal is not treated as controlling.
- B07 is diagrammed as a louvered mechanical-room door; B09 is diagrammed as a glass sauna door; B10/B11 and 103/202/208 are pocket-door visualizations.
- Door heights, thicknesses, tracks, hardware, clearances, fire ratings and installation details not dimensioned by the current DXFs remain placeholders or holds. No door leaf is approved for procurement or construction.
- Roof H3 bifold and H9 mechanical louvered doors remain explicit coordination holds rather than fabricated assemblies.

### Owner-directed window widths

The R19 mesh inspection records the resulting component dimensions:

| Mark | Rough opening target | Frame/glazing width target | R19 measured opening | R19 measured frame |
|---|---:|---:|---:|---:|
| W104 | 64 3/8 in | 61.175 in | 64.375 in | 61.175 in |
| W108 | 103 1/2 in | 100.3 in | 103.500 in | 100.300 in |
| W113 | 49 1/2 in | 46.3 in | 49.500 in | 46.300 in |

The widths were adjusted symmetrically about the existing centerlines. These are model dimensions only; confirm the final window schedule, structural header/jamb requirements, flashing, product system, rough-opening tolerances and field conditions before issue.

### Roof

- The roof-paver overlay uses the existing A104 paver-zone basis and extends a diagrammatic module over the roof deck, consistent with the November 22 owner direction to extend pavers to the open roof. Product, module selection, thickness, pedestal layout, drainage and waterproofing are not approved.
- The main roof cover is a design-intent envelope extending from the doghouse, with two open sides, one full-height solid screen wall and three post-location markers, reflecting the owner direction in the November 25 schematic/ID notes.
- The cover's footprint is interpreted from the roof plan rather than dimensioned by a final structural layout. Roof slope, membrane, overhangs, member sizes, connections, lateral resistance, drainage and penetrations remain subject to S-103 and Illinois SE coordination. Post markers are not engineered posts.
- H3 threshold datum mismatch: +27 ft 3 1/4 in doghouse floor versus +27 ft 6 5/16 in outside paver datum (3 1/16 in difference). Door receptor, threshold, waterproofing and floor/step resolution remain held.
- Roof E scupper/gutter/downspout/splash-pad interface remains held.

## Source hierarchy and evidence classification

1. November 25 Phase 1 schematic plans and their DXF exports are the controlling plan geometry for this coordination pass. They are explicitly schematic, not for permit or construction.
2. November 24 Phase 1/Phase 2 strategy and November 22 ID Set rev C are context and design-intent references. The ID set predates the Phase 1 shrink and its older geometry is not used to override the current plan.
3. R18 source authority, model register, source inventory, R18 coverage audit, and address-matched context records are retained with the release packet.
4. Address-matched listing photographs are used as evidence for the specific neighboring façade/rear-yard interpretations where recorded. Aerial imagery supports roof, canopy, yard and public-realm placement. The facade-study images are design references, not proof of existing conditions. Unverified materials, dimensions, rear elevations and species remain interpreted context.
5. The source structural memo is explicitly preliminary and prepared for SE peer review by an AI assistant, not by a licensed engineer. Its listed member sizes and calculations are not a sealed design or construction authorization.

## Preserved R18 context

R18's adjacent-property and public-realm work is carried forward intact, including address-specific façade studies at 2304/2306 W Cullom and the R17/R18 frontage refinements at 2301-2303 and 2312-2318 W Cullom, rear-yard interpretation where address-matched evidence exists, Cook County 2025 orthophoto context, interpreted tree canopy, streets, curbs, sidewalks, parkways, driveway crossings, alley and terrain transitions. Exact survey control, unobserved rear elevations, hidden assemblies, species identification and dimensions without direct evidence remain interpretation rather than verified existing conditions.

## Validation

`R19_VALIDATION.json` is produced by reopening the saved R19 file in Blender 5.3.0. The validation records 5,426 objects, 49 cameras, 317 materials, 29 packed images, zero unpacked images, zero external linked libraries and zero unlinked objects. It records 28 door marks (27 plan tags plus G01 hold), all three corrected window dimensions and 329 roof-paver faces.

Five review renders are provided in `inspection/`. They are model QA views, not photographic render approvals. The roof-cover view shows the solid screen-wall massing and open roof context; confirm visual proportions with the architect before design issue.

## Remaining coordination / approval holds

- Phase 1 geometry must be reconciled with the latest Revit and surveyor's signed plat/spot grades before any permit use. The source inventory treats Revit/SketchUp candidates as unverified; R19 is not a Revit synchronization.
- Structural peer review and final S-103 design are required for roof cover, roof trusses, doghouse, opening headers/jambs, guards and all affected load paths. The structural summary flags unresolved utilization/soil/garage issues and is not sealed.
- Confirm owner decision on G01 rear passage, B06 geometry and roof H3/H9 door assemblies.
- Confirm door schedule heights, widths, swings, pocket directions, hardware, fire-rating and door-frame details.
- Confirm window manufacturer/system, glass safety/thermal performance, header/jambs, attachment, sill flashing and field dimensions.
- Resolve roof cover dimensions, structure, 100 psf deck loading basis, slope, membrane, scuppers/overflow, gutter/downspout, equipment clearances and H3 threshold/waterproofing.
- Verify all adjacent-property survey ties and site/grade transitions. Photo-based context remains interpretive where no survey or measured source exists.

**Release label:** BL-R19 - architectural coordination / source-bound visualization only.
