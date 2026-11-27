# BL-R20 Source Reconciliation — Phase 2 Garage Integration

## Owner scope clarification

On 2026-11-26 the owner clarified that the main building and garage are being permitted separately: Phase 1 includes only the main building; Phase 2 adds the garage; the Blender model is representative of the final property and will include the garage. R20 implements this by preserving the Phase 1 scene and adding two separate mutually exclusive Phase 2 garage option scenes.

## Controlling sources

| Source | Status | R20 use |
|---|---|---|
| Nov 25 A101–A104 / matching DXF | Latest reviewed Phase 1 schematic | Preserved Phase 1 geometry; no contradictory geometry found in this pass |
| Nov 24 Phase 1/Phase 2 plan v2 | Current phase strategy | Garage dimensions and phase separation |
| Nov 22 ID Set rev C | Subordinate design intent | Interior design reference only |
| Revit 26-01 Nov 13/20 and Nov 22 recovery | Authority unassigned | Existing archived review geometry is not promoted over Nov 25 schematic |
| SketchUp rev E/E-1 | Visual reference | No dimensional authority |
| G0.4 block survey | GIS-derived approximate | Site/context only, not legal survey |
| Nov 23 structural summary | Preliminary peer-review input | Records headroom, wall, footing and fire separation holds only |

## Garage alternatives

Option A: one-car, 12 × 20 ft, 240 SF, Oakley-side strategy location. Option B: detached two-car, 20 × 22 ft, 440 SF. The strategy identifies Option B as requiring an administrative adjustment for the 15 ft rear-yard open-space circle. Neither option is selected. The linked garage plus walkway is a distinct earlier adjustment case and is not merged into either option.

R20 models both dimensions as separate collections/scenes. Approximate local placement is inferred from R19 model extents and GIS/context, not signed survey. Access aprons are conceptual only. No curb cut, setbacks, fire separation, footing or structural design is asserted.

## Preserved R19 geometry

R20 is built from the R19 native file and retains its Phase 1 geometry, 27 door tags plus holds, W104 64 3/8 in opening / 61.175 in frame, W108 103 1/2 in opening / 100.3 in frame, W113 49 1/2 in opening / 46.3 in frame, 329-face roof paver pattern, covered-roof design-intent envelope, cameras, context, materials and packed images.

## Verification

See `R20_VALIDATION.json`, `R20_RENDER_RECEIPT.json` and `R20_GARAGE_OPTIONS_RECEIPT.json`. Native Blender 5.3.0 reopen succeeded. No construction, permit, engineering or owner selection approval is implied.
