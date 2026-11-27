# BL-R33 — November 25 DXF/PDF to BL-R32 geometry crosswalk

**Project:** 2300 W Cullom · **Job:** 26-030 · **Baseline file:** `delivery_R32/Cullom_Phase1_R32_Interior_Exterior_Presentation.blend`  
**Drawing authority:** exact November 25 A-101–A-104 schematic PDF and four DXFs. These are schematic design documents, not permit/construction drawings.

## Verified matches

| Element | Nov 25 drawing basis | BL-R32 native evidence | Disposition |
|---|---|---|---|
| Lower-level slab datum | -5'-2" | LL slab min Z = -1.5748 m = -5'-2" | Match; retain |
| First-floor datum | +5'-4" | 1F walls start Z = 1.6256 m = +5'-4" | Match; retain |
| Second-floor datum | +15'-10" | 2F walls start Z = 4.8260 m = +15'-10" | Match; retain |
| Roof sheathing eave datum | +26'-4" | RF walls start Z = 8.0264 m = +26'-4" | Match; retain |
| W104 kitchen window opening | 64 3/8" SU opening; DXF explicitly says Revit 60" opening must resize | R32 opening 1.6351 m = 64.375"; IGU 1.5538 m = 61.175" | Match to later drawing/SU basis; retain |
| W108 multi-slide opening | 103 1/2" SU opening; DXF says Revit 8'-1" must resize | R32 opening 2.6289 m = 103.5"; IGU 2.5476 m = 100.3" | Match to later drawing/SU basis; retain |
| W113 fixed window opening | 49 1/2" SU opening; DXF says Revit 39" must resize | R32 opening 1.2573 m = 49.5"; IGU 1.1760 m = 46.3" | Match to later drawing/SU basis; retain |
| Rear passage G01 | 1F DXF: rear passage open in Revit; no G01 door, owner confirmation hold | R32 contains `R19 | 1F G01 | HOLD` coordination marker, not a modeled door leaf | Match to unresolved hold; retain marker, no door fabricated |
| Roof enclosure top datum | +37'-3 1/4" | RF geometry maximum Z = 11.36015 m = +37'-3 1/4" | Datum match; retain pending assembly check |

## Verified change implemented in BL-R33

| Element | Nov 25 direction | BL-R32 condition | BL-R33 action |
|---|---|---|---|
| 2F-to-roof helical stair | 18 risers @ 7 5/8" (A-103/A-104) | 17 modeled risers and 17 treads | Added 18th riser/tread pair in both source collection instances. Rise = 7.625". Straight terminal run pitch is extrapolated from the existing last tread (11.22"); final landing/guard geometry remains a coordination hold. New top tread reaches +27'-3 1/4" walking-surface datum. |

The original R32 stair geometry is preserved; BL-R33 adds the 18th terminal step as a new versioned object. The run location is an inference from the existing straight terminal tread pitch, not a separately dimensioned run in the Nov 25 note.

## Verified discrepancy retained as a hold

| Element | Nov 25 direction | BL-R32 condition | Disposition |
|---|---|---|---|
| Roof doghouse footprint | 16'-1 1/2" x 12'-4 1/4" = 199.2 SF to exterior faces | Existing `A104 | doghouse walls` bounds = 4.7102 x 3.9074 m = approximately 15'-5 1/2" x 12'-9 3/4"; existing area tag 198.107 SF | Not silently resized or relocated. A separate review target is retained. Exact SKP registration, door/roof/slab relationships and source model inspection must be completed before modifying the shell. |

The footprint mismatch is about 8 1/8" in the long dimension and 5 1/2" in the short dimension, with a modest net area change. The R32 roof datum envelope reaches the drawing's +37'-3 1/4" maximum; the footprint remains discrepant.

## Remaining drawing-specific coordination

- 1F sunken foyer: +4'-9 1/8" top with one 6 7/8" riser to 1F; verify the current R32 threshold/entry slab and stair geometry against the exact SketchUp model.
- 1F powder room location and pocket door: drawing note identifies the revised x/y room extents and door position; verify all partitions and plumbing fixture locations in SketchUp before committing.
- 1F porch stair: 8R @ 7 1/2", landing 1'-3" above 1F; verify run, width and head/guard conditions.
- LL: side-by-side washer/dryer and sink; WH-1 relocated to roof doghouse mechanical room; separate boiler/vent/chase notes. Reconcile actual interior/MEP elements rather than relying on note-only assumptions.
- 2F: 72x42 curbless primary shower, glass/opening/drain/valve layout, W207 multi-slide and W203 tilt-only/guard notes; verify room walls, openings and fixture clearances.
- Roof: ridge/eave slopes, membrane/paver build-up, scuppers/collectors/downspouts, overflow provisions, crickets, AC screen/service clearance, doghouse mechanical exhaust and guard height. Several items are explicitly marked HOLD in A-104.
- Phase 2 garage alternatives remain excluded from Phase 1 and unselected.

## Source/inspection limitation

The exact Nov 25 saved SKP has been recovered and hash-verified, but SketchUp 2025 has not opened it because the installed app reports trial unavailable and no classic license found. The recovered Nov 25 SKP is byte-identical to the older V2 revE binary; the Nov 23 ID-set working copy is a different file and is not treated as a substitute. Native SketchUp extraction is prepared and waiting on the user-side license activation handoff.

This crosswalk is therefore an element-level comparison of the verified Nov 25 DXF/PDF against the existing BL-R32 Blender geometry, not a claim that the exact SKP has been opened. The exact-SKP comparison remains pending.
