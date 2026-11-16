# R16 4-inch trimless aperture axis correction — prime handoff

## Native and source-grounded diagnosis

The original R04 101.6 mm-clear GLB is authored with the annular opening in its XY plane, depth extending **+Z**. The importer converted glTF's Y-up convention so the same three imported Unreal assets have their annular disks in the **XZ vertical plane**, and depth extends **UE local +Y**. R12 placed every asset with zero actor rotation. Prime read-only native evidence confirms the erroneous vertical installation: 27/27 fourth-floor R12 groups classified `RECESS_AXIS_SIDEWAYS_GLTF_IMPORT`, all 27 plaster rings project below the ceiling, and all 13 R12 original HOLD positions remain intact.

| Component | Source local geometry | Imported Unreal StaticMesh bounds (cm) | Imported local center Y (cm) |
| --- | --- | --- | ---: |
| Dark conical baffle | 30 mm positive source Z | 10.16 X × 2.945 Y × 10.16 Z | +1.5275 |
| Flush plaster transition | 105.2 mm outer, 0.65 mm thick | 10.52 X × 0.065 Y × 10.52 Z | +0.0325 |
| Warm diffuser | recess depth 31 mm | 7.70 X × 0.0 Y × 7.70 Z | +3.1000 |

**Native verified correction:** **-90°** Unreal actor `Roll` about **X**, with actor XYZ unchanged. This maps imported +Y recession to upward world +Z in Unreal's rotation convention, makes the plaster annulus horizontal, and sets the diffuser 3.0675 cm above the ring. The fourth-floor native underside is 1457.007 cm and the placed origin is 1456.207 cm. The originally vertical ring projects 6.06 cm below the underside; with the corrected rotation its lowest surface is **0.8 cm below** the underside. Source PointLights remain exactly as installed, including 3000 K, source IES, intensity and visibility.

**Pilot successfully installed and saved (November 16, 2026):** `R16_NATIVE_ROTATION_BATCH_004.json` records `APPLIED_VERIFIED_NAMED_SAVE` for `TRIMLESS_R04_SouthPenthouse_4_094` (three R12 meshes, actor paths `_348/_349/_350`), with before `[0,0,0]` and after `[0,0,-90]` degrees. World bounds prove the plaster annulus is now horizontal (10.52 × 10.52 × 0.065 cm), Z 1456.207–1456.272; warm diffuser center Z 1459.307. Receipt counts: **1 corrected, 119 original unrotated**, 240 source PointLights unchanged, 13 R12 HOLD positions unchanged, and both `TRIMLESS_R04_ADD` groups unchanged. **Only** `/Game/Wieland1529/Lighting/L_Trimless4in_R04` was named-saved. Earlier `R16_NATIVE_ROTATION_BATCH_002.json` and `_003.json` failed and were restored in memory, with **no named saves**; the +90° trial pushed the diffuser downward and is rejected.

## Exact evidence and scope

Prime's authoritative live numeric source receipts are:

- `review/phase20/prime_r07_native/R16_FOURTH_FLOOR_4IN_IMPORTED_MESH_BOUNDS_NATIVE_R01.json`
- `review/phase20/prime_r07_native/R16_FOURTH_FLOOR_4IN_IMPORTED_MESH_BOUNDS_NATIVE_R02.json`
- `review/phase20/prime_r07_native/R16_TRIMLESS_APERTURE_GROUP_COUNTS_NATIVE_R01.json`
- This folder's `R16_NATIVE_PROOF_RESULT.json` (27/27 sideways, 13 original HOLD unchanged)
- The actual original South R14 frame contacts under `review/phase20/atlas_integration/wieland_north/path_refinement_r14/`, particularly frames 3320, 3362, 3400, 3466.

Exact immutable original receipt identities yield **93 R04 original fixture groups + 27 R12 fourth-floor groups = 120 source-backed groups, 360 aperture actor meshes**. Prime's live inventory has **122 groups, 366 meshes**. The two extra `TRIMLESS_R04_ADD_001` and `TRIMLESS_R04_ADD_002` assemblies have independent addition provenance and are intentionally excluded from the source-backed rotation manifest. All **13 R12 HOLD** positions are excluded. The precise manifest is `R16_VERIFIED_ROTATION_TARGETS.json`, SHA256 `cd1eb6f70600fa2fadcc906cff239aa5debab3d1aab92fd3cb4d043d4700ee4c`; do not regenerate or modify it during an active correction.

## Completed source-backed batch — latest prime native evidence

Prime subsequently applied and **named-saved all 120/120 source-backed fixture groups**, comprising **93 R04 original source fixtures + 27 R12 fourth-floor fixtures = 360 static meshes**. `R16_NATIVE_ROTATION_BATCH_016.json` reports `CORRECTED_NEGATIVE_90_ROLL: 120`, `UNROTATED_SOURCE: 0`, zero PointLight edits, no R12-HOLD edits and zero edits to the two additional R04 midpoint groups. `R16_NATIVE_PROOF_AFTER_ROTATION_R02.json` in this folder confirms **27/27 upward fourth-floor recess axes**, **zero geometric errors**, and **13 R12 HOLD source fixtures** preserved. Both post-correction fixed-viewport images for source `SouthPenthouse_4_100` were inspected: the original vertical dark blade is gone and the corrected opening appears circular and recessed. Prime additionally rendered **181/181** native source comparison frames; `review/phase20/prime_r07_native/R16_SOUTH_4F_SOURCE_R14_VS_R16_ACTUAL_NATIVE_CONTACT.jpg` contains actual R14-versus-R16 still comparisons with conspicuous dark protrusions replaced by small flush inset disks. These verify the directional geometry fix at both close and tour viewpoints. A complete room-by-room photometric/ceiling-opening verification remains a distinct acceptance decision.

## Archival pilot-only paired 093/094 comparison (superseded)

The one-assembly pilot initially corrected `TRIMLESS_R04_SouthPenthouse_4_094` while the neighboring source-authored `TRIMLESS_R04_SouthPenthouse_4_093` remained vertical. Their centers are **162.56 cm (5 ft 4 in)** apart on the same Y coordinate, in the same native Phase11 room component **2**, on the identical measured roof underside Z **1457.007 cm**. The paired station plan captured that historical contrast before batch promotion. **It cannot now be used as an unchanged-vs-corrected control because the final batch also rotated 093 to −90°.** `R16_PAIRED_SOURCE_STATIONS_FIXED_EXPOSURE.json` and the associated native preflight are archival and fail closed if the old mixed-rotation state is absent. The actual R14-versus-R16 source 100 screenshots and 181 native frames have superseded that planned comparison.

| Actual native view | Camera XYZ, cm | Look-at XYZ, cm | Expected state |
| --- | --- | --- | --- |
| 093 — original reference | `(-488.884, -1987.056, 1422.007)` | `(-523.884, -1987.056, 1456.107)` | Roll 0°; vertically imported aperture |
| 094 — saved corrected pilot | `(-326.324, -1987.056, 1422.007)` | `(-361.324, -1987.056, 1456.107)` | Roll −90°; horizontal flush annulus |

Both cameras aim **pitch +44.254°, yaw 180°, roll 0°** in Unreal coordinates and share a relative offset of +35 cm in X and −35 cm in Z from the source center. Capture actual native 1920×1080 stills at **45° FOV**, **manual EV100 10.0** (automatic eye adaptation off), exposure compensation **0 EV** and fixed white balance **5600 K**. Keep time of day, tone mapping, grading and all rendering settings identical. If both views are too dark, repeat **both** at EV100 9.0; never use different exposures for the pair. Save exact source-identity stills as `R16_093_ORIGINAL_VERTICAL_NATIVE_EV10.png` and `R16_094_CORRECTED_HORIZONTAL_NATIVE_EV10.png` in this R16 folder.

Before captures, prime may run the **read-only** native actor-state and line-of-sight preflight against the already open working map `/Game/Wieland1529/L_Site_M4`:

```python
R16_PAIR_PROOF = r'E:/Claude/3D-Model-Workflow/.claude/worktrees/1529-wieland-scene-plan-e84a03/docs/unreal/1529_wieland/review/phase20/atlas_integration/wells_north/lighting_r16_ceiling_visual/R16_PRIME_NATIVE_PAIRED_STATION_PREFLIGHT.py'
exec(compile(open(R16_PAIR_PROOF, encoding='utf-8').read(), R16_PAIR_PROOF, 'exec'))
```

This preflight pins the successful pilot and original source schedule SHA256, reads exactly the six identified aperture meshes, their original paired PointLights and native ceiling locations, verifies opposing rotation states, checks both camera rays for blocking geometry, then writes `R16_NATIVE_PAIRED_SOURCE_STATION_PREFLIGHT.json`. It changes **no Unreal scene objects, cameras, materials, source photometry, exposure state, or levels**; it does not take screenshots or call Save. The exact two source-station camera instructions are also in `R16_PAIRED_SOURCE_STATIONS_FIXED_EXPOSURE.json` for prime's existing native capture workflow.

Accept the corrected pilot visually only when the **actual 094 screenshot** shows a circular, level plaster transition with no pendant-like stem or protrusion, the black baffle properly recessed, and a visible warm diffuser or defensible material/ceiling opening proof. The 093 shot should show the original wrongly vertical geometry for reference. If the roof deck masks the baffle/diffuser or the corrected aperture is not identifiable, **HOLD** for targeted roof cutout/material investigation. Native geometry readback by itself does not prove an unobstructed optical opening through the existing roof deck.

The primary 120 source-backed groups are now corrected; do not repeat those operations. If prime directs rollback for a particular fixture, the original source-locked reversible script remains available. This archival paired preflight is not an action required before the already completed source batch.

## Separate R04 additions — only remaining known vertical aperture groups

The two remaining original R04 `ADD_001`/`ADD_002` groups are **legitimate approved midpoint infill additions**, not ordinary Revit source fixtures. Original `lighting_r04/trimless_4in_layout_R04.json` authored them in Phase11 room component **5**, level **2**, with 700 lm, 3000 K, 70° full-beam owned new spotlights. The authoritative native `trimless_4in_apply_batch_001.json` created their **six separate StaticMeshActor_18..23** and **two SpotLight_0/1** under the existing lighting sublevel. Positions: NorthTriplex `(-1159.995,-571.481)` cm and SouthTriplex `(-348.624,-571.481)` cm. Both were designed to split approximately 274 cm original can intervals into approximately 137 cm half-intervals. Their exact room/spotlight provenance is independently documented.

`R16_PRIME_R04_ADD_ONLY_ROTATION.py` is an **isolated, fail-closed candidate**, separate from the 120-source correction. By default `R16_ADD_MODE='PREVIEW'`, which only checks exact original layout/receipt SHA, six actor paths and mesh labels/tags, actual imported local Y axis and bounds, two approved XY positions, ceiling elevation inferred from actual owned spotlight position, and original 700 lm/3000 K/cone photometry. To correct just one documented infill after prime read-only preflight, the script accepts `R16_ADD_MODE='APPLY_ONE'` and `R16_ADD_TARGET='TRIMLESS_R04_ADD_001'` (or `_002`), rotates **only that one three-mesh group −90° Roll(X)**, validates horizontal ring and upward recess, and saves only `/Game/Wieland1529/Lighting/L_Trimless4in_R04`. `R16_ADD_MODE='ROLLBACK_ONE'` restores 0° and saves the same sublevel. It never repositions the owned 700 lm SpotLights or touches the 120 original source groups. **This add-only script is prepared and offline compiled; it has not been executed in Unreal, and its application remains HOLD pending prime's separate native actor/ceiling proof and single-infill close-up.**

All live edits are rejected if original file hashes, scene, actor paths, mesh identities, labels/tags, transforms, scales, ceiling heights or measured imported local Y centers differ. The R16 backup captures all 360 original actor states, 240 source light snapshots, 13 R12 HOLD identities and six excluded ADD mesh identities. The main source PointLights are not shifted downward or otherwise relit as part of this geometry correction.

**Current status:** All **120 original source-backed groups are corrected and saved**, with 27/27 fourth-floor upward-recess native checks passing and actual R14-vs-R16 images reviewed. The **two separately documented 700 lm R04 spacing additions remain unrotated/pending separate guarded native proof**. South R14 film release remains under prime control.
