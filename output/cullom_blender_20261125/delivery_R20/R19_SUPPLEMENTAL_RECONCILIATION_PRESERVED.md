# BL-R19 Supplemental Source Reconciliation R02

**Project:** 2300 W Cullom Avenue, SHB Job 26-030  
**Date:** 2026-11-26  
**Status:** Source reconciliation addendum. No native Blender geometry was changed.

## Source hierarchy

1. **Nov 25 Phase 1 schematic A101-A104 and matching DXF export:** latest reviewed Phase 1 layout, schematic only, not for permit or construction.
2. **Nov 24 Phase 1 / Phase 2 plan v2:** current phase strategy and garage option basis. Phase 1 excludes the garage.
3. **Nov 22 ID Set rev C:** interior design intent; predates Phase 1 shrink and remains subject to owner approval.
4. **Revit 26-01 candidates:** Nov 13, Nov 20 and Nov 22 recovery RVTs are present in source records. The model candidate register leaves them inventory-only / authority unassigned. No candidate is promoted over Nov 25 A101-A104 without a documented source-authority decision.
5. **SketchUp rev E/E-1:** visual design reference, not dimensional authority.
6. **G0.4 Block Survey Exhibit:** GIS-derived approximate block context, not a signed survey or verified spot-grade plan.
7. **Structural summary / preliminary calculations:** peer-review input only, not sealed engineering.

## Phase 2 garage alternatives

The Nov 24 strategy identifies separate Phase 2A alternatives:

| Alternative | Strategy basis | Status |
|---|---|---|
| One-car, Oakley side | Approx. 12 ft x 20 ft, 240 SF | Not selected; siting/setbacks/curb cut require verification |
| Two-car, detached | Approx. 20 ft x 22 ft, 440 SF | Not selected; strategy identifies rear-yard open-space administrative adjustment |
| Linked garage + walkway | Separate linked variant | Not selected; walkway adjustment also identified |

The Nov 17 CS-5A / CS-5B drawings are earlier garage and roof-deck studies. They are retained as history, not controlling geometry for the Nov 24 Phase 2A dimensions.

## Structural holds

The Nov 23 structural summary is preliminary and not sealed. Garage overhead-door headroom is identified as a conflict: approximately 7 ft 1 1/2 in ceiling with only 1 1/2 in above a 7 ft door head, insufficient for track/opener. A roughly 1 ft deck raise or a 6 ft 6 in door with low-headroom track are working alternatives, not approved resolutions. Lot-line wall/fire rating, eccentric footing, geotechnical basis, rear-lot-line construction and peer review remain unresolved.

## Execution status

- R18 remains immutable.
- R19 remains the latest native Blender successor and was not modified.
- R19 archive SHA-256 remains `caf2023cb5ba87867e05a5cd13b589167abc5b00649461a1adeaa23d21844d3a`.
- R19 archive was rechecked locally: 29 ZIP entries read successfully; all 28 manifest member hashes matched.
- No Blender executable is available in the current Windows execution environment. No garage geometry was integrated, no successor blend was saved and no new Blender render was produced.
- R19 native file and archive are not published to Drive. The existing one-time human DriveFS upload handoff remains pending. No upload is claimed.

## Next native-model work

When the approved Blender runtime is available, implement both garage alternatives as separate, mutually exclusive Phase 2 collections/scenes. Keep them out of Phase 1 permit geometry and area calculations. Use schematic footprint envelopes only until exact siting, setback, rear-yard circle, driveway/crossing, signed survey and structural details are established. Preserve accepted R19 doors, W104/W108/W113 openings, roof pavers and covered-roof design-intent geometry.
