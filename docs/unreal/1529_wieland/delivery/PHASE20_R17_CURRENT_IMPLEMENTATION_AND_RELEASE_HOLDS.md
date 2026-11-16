# 1529 N. Wieland — Phase 20 / R17 current implementation and release gate

**2026-11-16, Chicago / Unreal Engine 5.9.**  
**Disposition: GEOMETRY CORRECTED; CONNECTED FILMS NOT ACCEPTED; r3 DELIVERY HOLD.**

## What actually changed in the Unreal scene

**R16 installed 4-inch trimless aperture axis correction — COMPLETE.**

- Confirmed the original GLB's imported recess axis was sideways. In native UE, the three-component aperture rings sat vertically, including a roughly 6.06 cm projection beneath the verified fourth-floor ceiling.
- Guarded **−90° roll about the imported local X axis** restored **120 exact original source groups** (93 original R04 + 27 verified fourth-floor R12) and **two already-installed approved R04 second-floor infill groups**. Total **122 corrected fixture groups / 366 mesh actors**, no newly proposed fixture positions. Original 240 source PointLights / IES and both 700-lumen owned midpoint SpotLights retained. All changes saved only to `/Game/Wieland1529/Lighting/L_Trimless4in_R04`; no Save All.
- **13 additional fourth-floor source positions remain untouched** because native ceiling/walk-surface support could not be proved.
- Full source-locked audit: `review/phase20/atlas_integration/wells_north/lighting_r16_ceiling_visual/R16_ALL_122_INSTALLED_APERTURES_FINAL_AUDIT.json`, status **PASS_INSTALLED_122_GROUP_APERTURE_ORIENTATION_GEOMETRY**.
- Independent native fourth-floor recheck: `R16_NATIVE_PROOF_AFTER_ROTATION_R02.json`, **27/27 upward recess, 0 errors, 13 holds**, diffuser center **+3.0675 cm above ring**, plaster-ring bottom 0.8 cm beneath ceiling.
- 181 actual native UE source-camera stills (original South R14 frames 3300–3480) and direct original-vs-corrected contact sheet `review/phase20/prime_r07_native/R16_SOUTH_4F_SOURCE_R14_VS_R16_ACTUAL_NATIVE_CONTACT.jpg` show black protruding panels replaced by small circular recessed apertures. The original R14 footage and camera path remain protected.

## Playable visual evidence and intact review masters

Open the local review player:

`delivery/PHASE20_R16_LOCAL_REVIEW_NOT_ACCEPTED.html`

It links to three preserved review-master videos (all **1920×1080, H.264, constant 23 fps**) and a new actual Unreal R16 proof clip:

| Review item | Frame count | Duration | Acceptance |
| --- | ---: | ---: | --- |
| North R14 connected Basement → 1F → 2F | 5,147 at 23 fps | 223.782609 s | HOLD — stair + bathrooms |
| South R14 connected 3F → 4F → Roof | 3,998 at 23 fps | 173.826002 s | HOLD — bathrooms + 3F lighting; predates R16 geometry |
| North R15 camera-only diagnostic | 5,147 at 23 fps | 223.782609 s | HOLD — still stair wall/soffit shots |
| South R16 4F trimless native short proof | 139 at 23 fps | 6.043478 s | ACCEPTED AS APERTURE PROOF ONLY |

Native R16 proof clip: `delivery/video_paths/South_R16_Fourth_Floor_Trimless_Actual_Native_Proof_23fps_NOT_FINAL.mp4`. FFprobe and SHA-256 receipt `delivery/SOUTH_R16_4F_ACTUAL_NATIVE_SHORT_PROOF_23FPS_RECEIPT.json`. It does **not** replace the full South film. Original roof tree `VT_T02` remains reversibly hidden as verified in native receipts; 33 other tree actors retained.

## Separate R17 blockers — source truth over visual shortcuts

**1. North stair physical path.** The existing R14/R15 source XYZ has no certified continuously safe human-envelope swept route. The R16 full capsule screen reported **227/489** first-stair and **121/531** second-stair consecutive-frame contacts, predominantly at **13–33 cm above local tread foot** on named riser actors. Five first-stair partition contacts persist at frames **1075–1079**. R17 read-only native high-bottom attribution probed five narrow windows with the same 19cm radius at foot+13, foot+35 and foot+50 cm; all hits disappeared at higher bottoms, **which identifies lower-leg contacts rather than proving safe walking**. When risers were excluded just from the trace, the five partition hits remained. No proposed ±20/35cm lateral shift passed all critical station floor/body checks. The actual wall-facing R15 camera also worsened several R14 near-opaque results. **Do not change route XYZ from this data.** Receipts under `review/phase20/atlas_integration/wieland_north/stair_geometry_r17/`.

**2. Bathrooms.** Original source-station views still frame walls/windows and narrow basin corners rather than a composed vanity + mirror/sconce + shower progression. Actual UE screenshots:
`review/phase20/prime_r07_native/R16_SOUTH_BATH_STATION20_SOURCE_SINK_AIM_FOV84.png`,
`R16_NORTH_BATH_R14_POINT169_SOURCE_VANITY_AIM_FOV84.png`,
`R16_NORTH_BATH_POINT169_REAIM_DOWN26_FOV84.png`.
A read-only source-station room/capsule/LOS receipt exists in `review/phase20/atlas_integration/bath_camera_geometry_r16/`; no safe improved connected station yet approved. Imported doors can be temporarily hidden for visualization with audited restoration, **not** truthfully animated as hinged openings. Original bath and path JSONs remain unmodified.

**3. South third-floor recessed lighting.** An authentic project-address-matched electrical permit drawing `E_1529 N.WIELAND ST_ISSUED FOR PERMIT_06.22.2026.pdf`, E1.1 page 4, clearly shows many D1/D2 symbols in the left **third-floor plan**; **South unit A2:32 is the right-hand unit within that plan, North B2:32 the left-hand unit**. The Phase3/8 source export contains only **four original South 3F recessed can source fixtures, all at the front**. E3.1 designates D1 a recessed LED downlight, 120V, 0–10V, 72VA but manufacturer/catalog/finish/aperture `PROVIDED BY ARCHITECTURE/CLIENT`, not a project-approved 4-inch selection. Independent R03 issued-plan registration **FAILED_TO_REGISTER_HOLD** (0/3 independently matched sheet→Revit XY controls; no native Revit Grid records in exported inventory). Source PDF tokens D1=61/D2=8 on 3F are *not* physical fixture counts. Native Revit 3F RCP objects might be hidden/not exported or absent; not determined. **No additional third-floor fixtures may be installed without native Revit/RCP source authority and exact XY/Z.** Evidence `review/phase20/atlas_integration/source_rcp_r16/registration_r03/REGISTRATION_GATE_R03.json`.

**4. Missing model presentation assets.** North recreation room cabinet counterpart and a separate actual dryer are not source-verified. Do not imply complete owner-requested close-up coverage.

## Release requirements still open

Before calling either film final: (1) a native-verified continuous stair camera path or a source-authored valid route with zero unresolved solid collision; (2) actual room-scale bathroom composition that covers the requested finishes with camera body/floor support and non-clipping door transitions; (3) authoritative 1529 third-floor Revit RCP/fixture coordination and approved lighting coverage; (4) complete native post-correction films including roof skyline at **1920×1080 H.264 constant 23 fps**, visual QA at all stairs/baths/rec/laundry; (5) independent FFprobe/source SHA/package validation and restored temporary doors; (6) r3 package creation and **verified** Google Drive `3D Model Workflow / 3D Models` upload.

**No new final accepted r3 package or verified cloud upload exists for the R16/R17 post-correction changes.** Do not supersede r2 or label the local review master a final release.

## Next read-only source actions

- Read true 1529 native Revit 3F reflected ceiling plan and fixture category, including hidden/worksets/phase/options, plus grids and levels. Register ≥3 independent sheet/model control points and one held-out check, with residuals; only then derive any South rear bathroom D1 location.
- For stairs, distinguish lower-leg riser and partition contact from continuous torso/headroom on actual stair geometry, measure support through start/end transitions, and render a short source-grounded proof of any later R18 route. The original R17 low-bottom experiment does not authorize movement.
- For bathrooms, select a source fixture-grounded camera eye that can frame vanity/sconce/mirror/shower at room scale, and perform connected native capsule/door/LOS checks before copying to a versioned route.

This document records **verified implementation**, not an unsupported completion claim.

## R17P2 / R18 continuation — native bathroom mesh and photo proof

Prime executed the source-hash-gated R17P2_PRIME_NATIVE_BATH_SINK_TRIANGLE_AND_TWO_STILLS.py in the idle UE5.9 production world. After correcting a UE5.9 FOV API incompatibility by retaining the verified native 84-degree active viewport, the probe completed: **1920×1080 actual Unreal screenshots for North original R14 point168 and South point18, exact source LOD0 mesh-triangle first intersections, and verified editor viewport restored=true.** No actor, owner route, protected material, lighting or production map was edited or saved.

Evidence folder: review/phase20/atlas_integration/bath_camera_geometry_r17/

- R17P2_NATIVE_TWO_STILLS_SINK_TRIANGLES_RECEIPT.json
- R17P2_NORTH_R14_POINT168_FOV84_1920x1080.png
- R17P2_SOUTH_R14_POINT18_FOV84_1920x1080.png

**North:** At source eye [-1271,-2438,688]cm, the exact modeled Kohler Kathryn lavatory (NorthTriplex StaticMeshActor_110) is the first world hit at 130.140cm and first LOD0 source-mesh triangle at 130.1402cm. The basin is real and visible, but the actual image is narrowly framed with toilet and window; mirror/shower progression and the door-obstructed original room approach remain **HOLD**.

**South:** At source eye [-263,-2335,1013]cm, the first world hit is the real vanity countertop (SouthPenthouse StaticMeshActor_1769) at 144.877cm. The separate sink mesh (StaticMeshActor_1758) intersects at 197.8444cm, **occluded by the countertop** along the tested aim. Native image shows countertop/toilet/window, not the requested complete bathroom composition. Connected room containment and mirror/sconce/shower targets remain **HOLD**.

Unmodified editor exposure is not independently certified equal to the R14 film manual EV100. An additional 1920×1080 South offscreen Lit capture was severely overexposed and is separately recorded as diagnostic only in review/phase20/prime_r07_native/R18_BATH_NATIVE_OFFSCREEN_PROBE/R18_BATH_STATIC_NATIVE_VISUAL_RECEIPT.json. No new camera route is approved on these findings.

R04 project source discovery also found **no authenticated exact 1529 native RVT/third-floor architectural RCP or three sheet-to-Revit controls**. A historically referenced 1527-named cloud model cannot be silently assumed to be 1529. See review/phase20/atlas_integration/source_rcp_r16/registration_r03/R04_NATIVE_SOURCE_AVAILABILITY_HOLD.md. Additional South 3F fixtures remain on HOLD.

### R18 Wall114 single-Z native proof — EXECUTED / REJECTED

The executed R17 24-point XY screen showed why moving around the first-stair partition is not supported: X offsets of -10 to -20cm clear the body but land on a real lower horizontal tread at world Z=-103.69cm instead of the supported upper tread Z=-81.88cm. Conversely, original X with Y shifts finds the upper tread but still intersects Wall114. These surfaces carry misleading actor names containing Riser but were actually hit with upward normals.

To avoid speculative stair routing, R18 tested **only** an in-memory, source-XY-preserving upper-tread eye-height adjustment of at most +5.13cm, smoothly bounded within source frames 1067–1083. The prime executed R18_PRIME_NATIVE_WALL114_SINGLE_Z_READ_ONLY.py against the real idle UE5.9 world. Native receipt: review/phase20/atlas_integration/wieland_north/stair_geometry_r18/R18_WALL114_SINGLE_Z_NATIVE_RESULT.json, SHA256 BDEECA2DE8CEFB08D6B823AF941D9011C2B066D6D93A0FF6E8254FA0548184A3.

**Exact result:** HOLD_LOCAL_GEOMETRY_FAILED; 16 consecutive full 19cm-radius body sweeps; **2 original-riser body collisions**, **9 bad native start/mid/end foot-support samples**, 0 other non-riser collisions, 0 overhead ray failures, 0 speed failures. Collision begins at frame1067 and 1068 with modeled tread actor Riser_17; unsupported feet occur in frames1070–1073. Because even the one source-grounded trial fails, **no new source route or final stair section is authorized**. No Unreal actor/save/route changes were made. The full connected path still requires a valid architectural tread-supported body route and visual stair composition, rather than raised capsules, one eye-line trace, or artificial camera teleportation.

