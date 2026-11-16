# 1448 N Wieland — three-arch review candidate

**Result: REVIEW-ONLY GLB + native JSON completed.** The original NDF_785705 source files were preserved untouched. The candidate copies the actual archived mesh, drops only the exact street-facing face group, and supplies three 32-segment genuine semicircular recessed glazing openings with pale-stone arch rings, a lower garage plane, separate entry opening, and preserved upper rectangular openings.

## Files

- `NDF_785705_ThreeArch_REVIEW.glb` — native-importable geometry in **metres**, local to the original actor pivot (not a final approved Unreal asset).
- `NDF_785705_ThreeArch_REVIEW.json` — complete 6-slot native mesh data in **centimetres**, with original pivot and all inferred arch parameters.
- `build_1448_three_arch_candidate.py` — reproducible implementation from original archived NDF_785705.json, with original geometry identity checks.
- `NDF_785705_ThreeArch_QC.json` — geometry/GLB mesh readback, original non-front triangle equality, source hashes and remaining topology limitations.
- `verify_1448_groups.py`, `group_face_ranges_1448.json` — archived original rebuilt byte-for-byte and face group [27,641) independently established.

## Exact original reference and import instruction

Original UE asset: `/Game/Wieland1529/Surroundings/NearbyDetail/Facades/NDF_785705.NDF_785705`; original actor `/Game/Wieland1529/Surroundings/L_Nearby_Detail.L_Nearby_Detail:PersistentLevel.StaticMeshActor_1364`. Reuse its same exact placement/transform **once**; GLB coordinates are local metres, whereas native JSON vertices are local centimetres with source pivot `[11731.81,3151.84,-41.2]` cm. Do not add that pivot as another world offset after preserving the original actor placement.

Material slots: **0 red brick; 1 roof; 2 metal garage; 3 glass; 4 bronze frame; 5 pale-stone trim.** GLB has six occupied material groups and color-factor placeholders; final seamlessly mapped diffuse-bound appearances require prime's standard materials. No source photos were used as textures.

The original has 3,987 triangles; candidate native JSON has **4,947**. **3,373 non-front source triangles remain coordinate/material/UV identical**. Measured roof top remains **local Z=1550.05 cm**, and surveyed shell footprint is preserved. GLB readback contains **4,946** non-degenerate triangles: one preexisting ultra-thin original triangle collapses under glTF float32 precision and was omitted only from GLB; full native JSON retains it. No duplicate arch polygons in 2D source patch. Distinct component material submeshes are **not entirely watertight**; the model is a review-only facade visualization, not a manufacturing solid.

## Observed versus inferred

**Observed in the source photo:** exactly three lower semicircular residential windows with pale stone surrounds, recessed right-hand entry, garage below, pale masonry bands, guard and upper rectangular windows.

**Explicit 3D review assumptions:** arch clear width **110 cm**, radius **55 cm**, center offsets **130 / 290 / 450 cm** from the measured 602.92-cm-wide street patch's left boundary, arch sill local Z **480.515 cm**, spring local Z **620 cm**, trim ring **12 cm**, recessed glass **18 cm**, and garage/entry openings aligned to existing floor datums. Their real-world dimensions, grade/stair and 2026 condition remain unverified. Garage and entry are indicative mass/openings; precise staircase/guard assembly is held until dimensional confirmation.

Existing original architecture remains the authoritative accepted baseline until prime inspects this copy visually and chooses to activate it in Unreal. This worker made no live Unreal calls, and all new/modified artifacts reside exclusively in the assigned `wieland_south` folder.
