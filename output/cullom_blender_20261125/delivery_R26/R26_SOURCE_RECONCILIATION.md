# BL-R26 Source Reconciliation

## Source evidence
The November 25 Phase 1 PDF and its four DXFs are recovered in `source_recovery/`. The four DXFs are the actual level-specific CAD sources: P1_LL, P1_1F, P1_2F and P1_RF. The existing building geometry lineage is recorded in the R18 architecture coverage audit: wall assemblies derive from DXF CUT hatch contours; window gaps derive from CAD cut intervals; vertical sizes derive from the A101-A103 annotations/schedules. The model retains original CAD evidence collections. The R26 work does not invent a newer building design where no superseding source exists.

The November 24 strategy v2 controls the two Phase 2 garage dimensions and phase logic. The two garage alternatives are separate and unselected. R26 preserves the R22 garage plan correction and adds site review scenes; it does not claim survey placement.

## Revision authority
The November 25 schematic is the latest reviewed Phase 1 architectural layout. The November 22 Revit recovery model is present but has not been natively extracted or authority-assigned. The unsigned add-in prompt remains untouched; no permission to load it was given. The installed RevitExtractor/RCE was previously attempted but stalled before usable geometry derivatives. Therefore, no Revit geometry comparison or synchronization is claimed.

SketchUp rev E/E-1 remains visual-only. G0.4 is approximate GIS context. G0.6 is explicitly a surveyor placeholder. The separate November 19 plat PDF is recovered, but not georeferenced into the Blender local EPSG:3435 model.

## R26 changes
R26 is built from R23 and includes the R22/R21 historical lineage. It adds four focused site review scenes, each showing exactly one garage option. The scenes link the building and selected site layers: LiDAR terrain/aerial underlay, street/alley surfaces, sidewalk/curb/parkway geometry, GIS parcel witnesses, aerial-supported walks/aprons and road-marking traces. Neighbor massing and tree canopy are omitted from these focused views, not deleted from the master model. Existing full context and vegetation collections remain.

## Geometry status
Garage slab geometry was independently checked in the saved native model: Option A slab 12 x 20 ft; Option B slab 20 x 22 ft. Local X is lot width and local Y is lot depth in the R20 site convention; the garage option dimensions align to the documented strategy. The R22 axis correction changes the inherited R20 transposed garage axes. The site coordinate origin and exact parcel orientation remain approximate pending signed survey registration.

The existing building model includes CAD-derived walls/openings by floor, slabs/finishes, stairs, roof enclosure and R19 door/roof corrections. R26 does not assert that the full building has been synchronized to Revit; that source is not extracted. The existing GIS/LiDAR context, address-specific facade interpretations and vegetation are retained as documented context layers.

## Outstanding holds
Signed survey/georeferencing; final zoning/setbacks/open space; CDOT curb cut; garage engineering and overhead-door coordination; owner garage selection; Revit native extraction/authority and element-level comparison; full final owner-presentation street/rear elevation views.
