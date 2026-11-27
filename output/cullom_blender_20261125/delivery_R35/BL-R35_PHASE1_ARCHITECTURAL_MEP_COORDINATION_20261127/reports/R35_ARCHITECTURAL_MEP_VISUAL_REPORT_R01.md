# BL-R35 — Phase 1 Architectural / MEP / Roof Coordination Development

**Project:** 2300 W Cullom Avenue, Chicago, IL 60618  
**SHB Studio Job:** 26-030  
**Revision:** BL-R35 (working development successor to BL-R34)  
**Issue:** 2026-11-27  
**Status:** Working design-development / not approved / not for construction

## Source basis and reconciliation

The exact November 25 Phase 1 DXF set was recovered in `delivery_R33/source/Nov25_Drawings/Phase1_DXF_Nov25_source.zip`; the associated `Phase1_Nov25.pdf`, extracted DXF text/audit, original November 17 G0.4 block-survey exhibit and companion workbook were also recovered. The CAD set expressly identifies itself as schematic and not for permit/construction. It describes the November 23 Revit post-pass export at 11:38 as the plan of record for LL/1F/2F, with the November 25 roof plan and owner decisions overlaid.

The source coordinate statement is explicit: x = north from the Cullom lot line; y = west from Oakley. Exterior dimensions are to face of sheathing/foundation and interior dimensions to face of stud unless noted. The Blender Phase1 R18 scene carries the matching coordinate-frame source annotation. R35 uses this coordinate frame for source-bounded overlay geometry; it does not establish a new survey tie or alter the underlying site registration.

## R35 implemented in the native model

1. **Doghouse target envelope overlay:** A-104 H9 and rooftop zoning note call for 16 ft 1 1/2 in x 12 ft 4 1/4 in, 199.2 SF, with floor +27 ft 3 1/4 in and roof +37 ft 3 1/4 in. The existing Blender shell is approximately 4.710 x 3.907 x 2.794 m (from the native mesh bounds). R35 adds an amber comparison envelope at the existing shell centroid solely to visualize the dimension/elevation discrepancy. It is not a replacement, approved relocation or verified SketchUp placement. The existing shell is retained.
2. **MEP chase envelopes:** R35 adds source-dimensioned plan envelopes for CH-1 16 x 8 in, DV-1 16 x 8 in and DV-2 8 x 9 in. CH-1 is identified for F-1 vent and line sets; DV-1 for gas dryer exhaust and the separate B-1 vent pair; DV-2 for the WH-1 tankless PVC pair. The boxes show a schematic vertical extent between the noted lower-level slab and parapet datum only. They are not duct/pipe shop routes, equipment, fittings, firestopping or approved terminations.
3. **Roof drainage station markers:** A-104 locates west scuppers at x=17 ft and 57 ft and east scuppers at x=24 ft and 50 ft. R35 adds small location markers at those stations against the existing parapet bounds. No scupper throat, collector box, downspout, overflow, cricket, capacity or discharge geometry has been invented.
4. **Rear stair landing discrepancy marker:** A-102 states a 3 ft landing between the powder-room north wall at x=50 ft 1 in and top riser at x=53 ft 1 in, less than the 40 in stair width note. It identifies 36 in as an alternative minimum if the applicable 14R/R311.7.6 path governs, or a powder-wall shift of at least 4 in. R35 adds a source-location marker only; no wall or stair has been moved and no code determination is claimed.
5. **Two native coordination scenes:** roof/stair/MEP context and a simplified MEP/roof drainage elevation. Both are review-only.

## Source-supported coordination status

- **Levels:** LL slab -5 ft 2 in; 1F +5 ft 4 in; 2F +15 ft 10 in; underside roof truss +24 ft 11 1/4 in; roof sheathing +26 ft 4 in at eaves / +26 ft 7 3/16 in ridge; walking surface +27 ft 3 1/4 in eaves / +27 ft 6 7/16 in ridge; parapet top +31 ft 4 in; doghouse floor +27 ft 3 1/4 in and roof +37 ft 3 1/4 in.
- **Stair:** A-104 H5 specifies 18 risers at 7 5/8 in and 17 treads at approximately 15.9 degrees with walkline tread about 9 3/8 in. R33 already added the terminal 18th tread/riser, retaining the existing source-based stair. Landing, guard, handrail, connections, nosing, support and headroom remain unresolved pending A6/S-101 and exact SketchUp review.
- **Windows:** R33/R34 geometry carries owner-directed width metadata for W104 64 3/8 in, W113 49 1/2 in and W108 103 1/2 in, and guard/WOCD/tempered glazing holds for full-height W203/W207 and tilt-only W206. The Nov 25 DXF still says 1F Revit opening sizes are pending SketchUp confirmation and calls for resizing. R35 does not alter openings until native SketchUp inspection is possible.
- **MEP:** WH-1 is moved to the roof doghouse mechanical room; no lower-level water heater. B-1 combi boiler is wall-hung on the laundry north wall. Dryer and boiler vents are separate; CH-1 carries F-1 vent and line sets. Manufacturer clearances, condensate, routes, offsets, roof caps and terminations remain SMEP/manufacturer holds.
- **Roof:** A-104 calls for two scuppers per side, collector boxes and 4 in downspouts; H1 overflow provision is not shown; H2 crickets are unresolved; H3 threshold is a potential step; H5 stair rise count must remain 18R if raised doghouse floor is used; H9 doghouse footprint target and H11 +11 1/4 in level raise remain source directions; H12 LL option 3 chases/terminations require SMEP coordination.
- **Fire / envelope:** W2 west lot-line wall is 1-hour with Type X exterior sheathing and openings <=25% per A-102 source note; W106 requires limiter and no sash past lot-line face. Actual rating assembly, penetrations, opening protection and firestop details require approved schedules/details and code review.
- **Lower level:** A-101 describes LL Option 3, side-by-side W/D on south wall, counter/sink on west wall, B-1 north wall, mechanical in old WC, Bath 3/sauna/gym arrangement and chase pockets. LL operable awning windows at approximately +5 ft 10 in above LL floor are not emergency escape openings per source note; Bedrooms 4/5 egress deficiency is an accepted permit review item, not a resolved compliance condition.
- **Phase 1 massing:** Nov 25 schematic describes 25 ft 7 in x 46 ft 4 in body plus 3 ft bay, no garage, approx. 2,475 SF above grade against 2,481 SF max / FAR 0.90. The project source says refine with Steve and Melissa and is not for permit.

## Site and neighborhood context

The inherited R18/R32/R33 site model includes Cook County 2022 parcel/building-footprint and LiDAR-derived context, 2025 Cook County ortho interpretation, municipal 2011 sidewalk and curb source geometry, and approximate neighboring building roof/facade interpretations. G0.4 is a preliminary zoning-review GIS exhibit, not a signed survey. Its block study covers 24 lots; typical interior subject-face parcels are 25 x 123 ft 11 in, median house depth 79 ft 3 in and median rear yard 34 ft 1 in. The subject lot is 32 x 86 ft and has no alley access. 4310 N Oakley is a 32 x 38 ft reversed-corner lot. These values are approximate GIS-derived dimensions, not field-verified site controls.

R35 does not claim to resolve the Oakley curb cut, reversed-corner setback, alley access, accessory building placement, rear-yard 15 ft circle, CDOT permit or zoning entitlement. Existing neighboring geometry is retained rather than overwritten with unverified facade guesses. Additional property-specific refinement and vegetation occlusion correction remain production work.

## Visual review of inherited R33 imagery

The 18 inherited PNGs were compared as full-frame review contact sheets. The interior views are mostly schematic white/neutral material studies rather than owner-ready photorealistic presentations. The Cullom and Oakley exterior views show simple facade materialization and need further detailing. The alley relationship and rooftop terrace views have substantial foreground tree-canopy occlusion. The two source-reconciliation roof/stair views are duplicates with slightly different filenames. The powder and primary-bath views are tightly cropped; the lower-level spa image is primarily a vanity crop. The 18R stair diagnostic isolates the stair but does not demonstrate a resolved landing/guard/headroom. No inherited image is upgraded to owner-approved status by R35.

## SketchUp dependency

Exact Nov 25 SketchUp 2025 inspection remains blocked by the expired trial/no classic license. Human activation request `ur_8ec6xkn9r7ce` remains pending. No alternate application was used to claim the required inspection. No element-by-element SketchUp comparison has been completed.

## R35 unresolved register

| ID | Item | Current disposition | Dependency |
|---|---|---|---|
| R35-01 | Doghouse target dimensions/elevation | Comparison envelope added; shell not changed | SketchUp 2025 inspection + architect approval |
| R35-02 | 18R stair | Existing R33 terminal tread/riser retained | A6/S-101 landing, guard, handrail, headroom and connection details; SketchUp comparison |
| R35-03 | Rear stair landing | 36in vs 40in note marked; no geometry change | Owner/architect applicable-code path and revised plan |
| R35-04 | CH-1/DV-1/DV-2 | CAD plan-size envelopes added | SMEP routes, firestop, clearances, termination and equipment coordination |
| R35-05 | Roof scuppers | Four source station markers added | Plumbing sizing, overflow, collector/downspout, crickets and discharge |
| R35-06 | W104/W113/W108 and W203/W206/W207 | Existing source-tagged opening geometry retained | SketchUp native check, manufacturer operation, guard/WOCD/glazing details |
| R35-07 | Oakley access / curb cut | Existing GIS/aerial context only | Signed survey, CDOT and zoning confirmation |
| R35-08 | Neighborhood / trees | Existing context retained | More property-specific facade evidence and tree canopy review |
| R35-09 | Visual acceptance | 18 inherited views reviewed; several framing/material/occlusion deficiencies remain | Revised scene-specific render pass and owner review |
| R35-10 | Publication | Local package only | Drive upload and independent binary readback |

## Release disposition

BL-R35 is a substantive native coordination successor to BL-R34, not a permit or construction model. BL-R32, BL-R33 and BL-R34 remain preserved. Master Library and workshared-directory binary publication remain unverified; local save and local package hashes are not publication. Human SketchUp activation remains the only explicitly human-gated application inspection, but does not block other independently supported production.

## Phase 2 garage structural / fire coordination (separate from Phase 1)

The November 24 Phase 1/Phase 2 strategy v2 controls the split: Phase 1 is the house only; no garage in that permit. Phase 2A alternatives remain unselected: Option A one-car 12 ft x 20 ft = 240 SF on the Oakley side; Option B detached two-car 20 ft x 22 ft = 440 SF. The strategy states Option B does not maintain the 15 ft rear-yard circle and identifies an administrative adjustment. Option C linked/attached garage plus walkway is a separate variant and is not conflated with A/B.

R35 adds a dedicated Phase 2 structural/fire coordination board scene. It records the preliminary Nov 23 S0.1 / S5.0-S5.2 basis only: 8 in CMU concept, f\'m 2,000 psi, Type S mortar, 2,000 psi grout and 9 ga joint reinforcement at 16 in O.C.; 3,000 psf assumed bearing requiring geotechnical report; 42 in frost depth; rear lot-line/eccentric footing/strap assumptions unresolved; 100 psf occupied roof-deck load assumption held; lintel, wall coping, roof framing and external stair anchorage by SE. These are not construction assemblies or engineered member schedules.

Fire coordination: the available preliminary set does not establish a tested/listed 1-hour CMU wall assembly or penetration schedule. Confirm lot-line separation, rated wall continuity, opening protection, roof edge/coping, penetrations, door rating and footing projection with the architect, code reviewer and structural engineer. Do not infer that 8 in CMU alone establishes a rated assembly.

Overhead door conflict: the earlier preliminary summary states an approximately +7 ft 1 1/2 in ceiling and 7 ft door head leave only 1 1/2 in above the door, insufficient for a conventional track/opener. Raising the deck approximately 1 ft or using a 6 ft 6 in door with low-headroom track are studies only, not approved resolutions; applicability to the selected Phase 2A option remains to be verified with a supplier cut sheet.

No exact garage siting, structural wall/footing/lintel, fire-rated assembly, door track, roof deck, access apron or curb cut was modeled. The garage coordination board is a source-based issue map, not engineering approval. No garage is included in Phase 1 area/FAR or Phase 1 permit scene.

## Updated R35 visual register

The R35 package now contains 22 full-resolution PNGs: 18 inherited R33 views preserved unchanged, one inherited R34 garage/open-space comparison, and three R35 diagnostic views (roof/stair/MEP, MEP elevation, and Phase 2 garage structural/fire coordination). The contact sheet is a review aid only; owner presentation acceptance remains open.

## Stair / landing / guard / headroom coordination (Nov 27)

R35 adds a separate stair coordination board scene, without changing the preserved stair mesh or openings. The board distinguishes two source conditions:

- **Upper helical stair, 2F to roof:** A-104 H5 specifies 18 risers at 7 5/8 in and 17 treads; approximately 15.9-degree plan rotation and walkline tread approximately 9 3/8 in. The Nov 23 trade notes state 36 in clear width, handrail 34-38 in at outer side, 36 in minimum guard at landings/well, openings less than 4-3/8 in, and identify A6.1 plans, A6.2 sections, A6.3 details and A6.4 framing as stair-agent content. General stair note states 80 in minimum headroom. Stair design/shop drawings by specialty stair agent.
- **Rear stair / powder landing:** The Nov 23 trade-set S-101 coordination note describes 9 risers at 7 1/8 in, 8 treads at 11 in, 7 ft 4 in run, 40 in width; top landing 3 ft from powder north wall to top riser at x=53 ft 1 in. The Nov 25 A-102 DXF repeats the 3 ft landing geometry. The trade note flags 3 ft less than the stated 40 in stair width; it records owner studies to shift stair approximately 6 in north or narrow to 36 in. Neither is treated as selected. General notes state 36 in minimum guard at the 1F well, handrail 34-38 in and 80 in minimum headroom.

The 36 in alternative is recorded as a source-stated option, not independently established as a compliant resolution. A6.1-A6.4 stair-agent sheets are identified in the trade set index but were not included in the accessible review copy; exact Nov 25 SketchUp 2025 inspection remains blocked by human activation request ur_8ec6xkn9r7ce. Do not move the powder wall, stair, drum, opening, landing or guard from these notes alone. Verify rise/run, clear width/walkline, headroom, guard/handrail returns and loads, structural opening/trimmers, landing geometry and fireblocking with the stair agent, architect and structural engineer.

R35 adds the diagnostic image `R35_Stair_Landing_Guard_Headroom_Coordination.png`; it is a source-coordination board, not an approved stair detail or code certification. The R33 terminal 18th tread/riser remains preserved.
