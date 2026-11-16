# UE 5.9 — 4-inch trimless recessed can lighting R04

## R04.2 native retry (after saved batch 001)

Native batch 001 applied **6** original source fixtures, **18** new aperture meshes and **2** guarded spots successfully. The original batch receipt `trimless_4in_apply_batch_001.json` and original six actors are retained. Batch 002 initially failed before mutation because UE's `HitResult` raises a generic Python exception for missing properties. **R04.2** uses only the prime-verified `HitResult.to_tuple()` fields (`initial_overlap=1, location=4, impact_point=5, normal=6, impact_normal=7, actor=9`) and never probes unavailable named properties. No source fixtures or receipts are deleted.

The revised native preflight classifies `Ceilings_*` separately from `Floors_*`. A floor can be used only as a **verified underside**: same actor-level/unit, saved emitter-to-hit offset within 35 cm, downward-facing normal, matching overhead top face measured by reverse trace with actual thickness 1–60 cm, and unobstructed space directly below the flush aperture. The underside elevation is taken from `HitResult.impact_point`; no actor-origin assumption. Floor top surfaces, exposed roof deck, non-horizontal faces, clipping, missing normals or unproven thickness receive explicit named HOLD reasons. Batch receipts include `script_revision`, per-target classifications and `ceiling_contact_counts`.

The six already-applied fixtures are recognized by **all three** generated aperture actor labels plus the hidden source component, then skipped *before* another trace. The same console command below resumes 20-fixture batches without duplicating them.

**Files ready for prime, offline only.** Owner requires ceiling-aligned, room-specific 4-inch trimless lighting across two mirrored triplexes (Basement, 1, 2) and two mirrored penthouses (3, 4, covered roof).

| Artifact | Use |
| --- | --- |
| `trimless_4in_layout_R04.json` | 139 exact XYZ source-can locations with owner actor paths and paired existing photometry; 12 unit/floor groups; 2 room-specific proposed additions; ceiling/room confidence flags |
| `Trimless_4in_101p6mm_Aperture_R04.glb` | Original authored geometry: **101.6 mm clear circular aperture**, 105.2 mm outer flush plaster transition, black 30 mm baffle, warm recessed diffuser; no textures/photos |
| `apply_trimless_4in_R04_unreal.py` | Native UE 5.9 editor script: source fixture retrofits and guarded new infills, copies imported meshes, all original emitter actors retained |
| `build_trimless_layout_R04.py`, `analyze_spacing_R04.py` | Reproducible offline preparation from existing saved snapshot and Phase11 floor maps |

## Execute after native render is idle

Open the working map `/Game/Wieland1529/L_Site_M4`. Run **one batch per native tool invocation**, repeating until the console reports `source_retrofit_pending_after_batch: 0`. A batch modifies at most **20** existing recessed fixture assemblies. This bounds each native edit/save transaction, and repeated calls are idempotent.

```python
exec(compile(open(r'E:/Claude/3D-Model-Workflow/.claude/worktrees/1529-wieland-scene-plan-e84a03/docs/unreal/1529_wieland/review/phase20/atlas_integration/wells_north/lighting_r04/apply_trimless_4in_R04_unreal.py',encoding='utf-8').read(),'apply_trimless_4in_R04_unreal.py','exec'))
```

Each invocation records `trimless_4in_apply_batch_NNN.json` and refreshes `trimless_4in_apply_result_R04.json`. It saves **only named levels** that batch changes, including its new `/Game/Wieland1529/Lighting/L_Trimless4in_R04`. The script does not call Save All or mutate source Datasmith mesh assets, materials or source Revit light emitters.

The GLB importer may produce **one combined mesh with 3 proper materials**, **two grouped meshes**, or **three separate meshes**. The script accepts the applicable group count and calibrates actual imported bounds to the 105.2 mm overall lip. It rejects ungrounded material/import outcomes before replacing original visibility.

## Layout evidence and safety

- Saved snapshot contains **141 can-fixture StaticMeshActors and 282 associated PointLight actors** (423 total actors whose labels contain `Recessed_Can_Light`). Of the 141 mesh fixtures, **139** could be associated offline with exactly two existing matching emitter actors and are explicitly scheduled. **Two unpaired fixtures are HOLD** and remain unchanged.
- Current source XY is used verbatim; the correct aperture Z comes from an upward live collision trace to the actual same-unit `Ceilings_*` underside. The 139 scheduled fixtures are **not pre-certified at the actual ceiling face**. The script first runs a read-only native geometric contact preflight; unsupported or ambiguous contacts are held and their original can mesh stays visible. Any accepted replacement aperture is set **0.8 cm below the measured ceiling underside**, within a 3 cm plane tolerance. Existing emitter Z and output remain unchanged.
- Existing fixtures are visually retrofitted by **spawning copied aperture geometry first** in the new lighting sublevel and **only then** hiding the original fixture's mesh component. Original mesh assets, light components, associated pointlights and actor transforms remain intact. Failed spawns attempt to restore source visibility; incomplete prior tags are treated as HOLD.
- Phase11 floor plans were segmented by actual walls and eye-height obstacles (10 cm measured grid), with south-half positions mirrored about X=-754 cm for map comparison **only**. The original source light positions are retained independently per unit. Nominal center spacing target 4–6 ft (121.92–182.88 cm); fixed cabinetry/walls/soffits and the room polygons govern actual placement.
- Only **two** new floor-2 midpoint candidates pass the offline conservative same-room/same-ceiling and clear 70cm setback screen: N triplex `(-1159.995,-571.481,814.354)` and S triplex `(-348.624,-571.481,814.354)` cm. They split an original 274 cm can interval into ~137 cm intervals. At runtime additions require native ceiling-face collision and no existing light actor within 95 cm/90 cm (plan/elevation). Only those added fixtures receive their own **700-lumen, 3000K, 70° full-beam** downward SpotLight; no extra source is created for the existing 139 fixtures.
- **Three SouthPenthouse roof fixtures** lack a sufficiently grounded roof ceiling actor from saved records and remain HOLD. No new lights on exposed roof terraces. Exact room naming, soffit transitions and other long spacing gaps with no independently checked ceiling footprint remain HOLD rather than filled with uniform whole-floor grids.

**No Unreal calls were made by this worker.** Native collision contact, GLB importer readback, level saves and source-hidden-actor state are verified only when prime actually runs the script; offline preparation alone does not constitute installation.

## Offline error note for prime's central project-memory entry

- 2026-11-15: Windows' default CP1252 read of the UTF-8 saved snapshot failed with `UnicodeDecodeError`; resolved by explicitly specifying UTF-8 in the read-only inspection helper.
- 2026-11-15: Initial matching helper indexing in a temporary grid locator had a NumPy indexing exception, corrected in owned script; unrelated to this lighting deliverable.
- 2026-11-15: One intermediate patch to the apply script failed to match its exact contextual lines; no partial change was applied, then the correctly contextualized patch succeeded.
- All native UE import/runtime outcomes remain **pending**, not validated. Prime owns the shared `PROJECT_MEMORY.md` and should log any actual native runtime error there.
