# 1533–1537 N Wieland — final post-XY roof QA handoff

**Status: VISUAL ROOF MATERIAL PASS; FULL PILOT / RELEASE CONDITIONAL.** 2026-11-15 local. Independent worker 6 evidence QA, using only prime-exported images/receipts. This closes the previously observed vertical roof streak artifact at the submitted camera and scale. No additional material change is warranted for that specific defect.

## Verified evidence

- Prime's fresh `../pilot_postfix/1533_roof_post_xy_atlas_pilot_realtime.0000.png` is 1920 × 1080, 3,540,780 bytes; SHA-256 `c2f4fff40d721e0946ff241830b55100fbb8ed5b45042659dd591a26ebda02e3`. Capture receipt is `../pilot_postfix/pilot_receipt.json`, with no active rendering and reported restoration of Nanite mode 0, append 10000, pre-exposure 4.
- Independently inspected the post-XY 960 × 540 preview, a downsampled full frame, and the native-size center-roof pixel crop of the original PNG. Compared against pre-XY `../previews/1533_roof_repaired_saved_realtime.jpg` showing repeated bright longitudinal roof streaks.
- Post-XY roof surface has continuous matte/dark-brown appearance, no visible directional streak grid or roof membrane UV discontinuity, and visually continuous parapet edges at this camera. Supporting normalized central ROI striping statistic falls from `0.020662` pre-XY to `0.001745` post-XY (about **91.6% reduction**). Lighting/exposure and absolute luminance differ, so the numerical comparison is corroborative only, not controlled material calibration.
- Supporting details: `1533_ROOF_POST_XY_QA_ADDENDUM.md`, `1533_roof_post_xy_image_stats.json`, `inspect_1533_post_xy.py`. No source photograph has been copied into this QA output.

## Remaining gates (cannot be released from a screenshot)

| Gate | Status | Needed from prime |
| --- | --- | --- |
| Roof streaking at submitted camera | **PASS** | No action for this specific defect. |
| Color/diffuse bitmap and parameter binding | **UNVERIFIED** | Exact material instance/parent, Base Color bitmap connection and native texture path readback; bitmap file existence. |
| Material provenance and reproduction rights | **HOLD** | Asset/license provenance for all inherited/new bitmap sources and explicit confirmation no uncleared atlas/Zumper photo pixels were embedded as texture, photo plane, projection or decal. |
| Physical roofing color, construction, scale and UV | **UNVERIFIED** | Dated roof product/site reference; roof dimensions, UV0 or world-coordinate mapping, material tiling period, and texel density in physical units. |
| Alternate views and lighting | **CONDITIONAL** | Same saved roof material under fixed-exposure neutral and grazing light and second viewing axis, at meaningful roof close-up scale. |
| Geometric/actor acceptance | **HOLD** | Measured roof surface residual and parapet/lot tie, correct 1533–1537 one-footprint identity, actor/component visibility and option readback, no coincident shell or overlap. |
| Editor/level dirty state | **PENDING PRIME CLEANUP** | See next paragraph. |

**Transient camera/dirty map:** Prime reports the editor's current map became dirty when a temporary screenshot camera was spawned and destroyed, with **no scene asset edit**. This is an *operator-reported editor state*, not a verified saved geometry/material change and not proof that the map is clean. Prime should inspect dirty packages and actor inventory, confirm temporary camera actors are gone and original camera/visibility/settings are restored, and clear the transient map dirtiness through its authorized narrow editor workflow. Read back `dirty_maps`, `dirty_content` and target actor/mesh/material identities before closing the gate. Avoid `Save All`, destructive level reset, or saving unrelated dirty work. **Until prime's clean readback, mark editor-state gate PENDING.**

**Disposition:** No-op acceptance for visual roof streak fix; preserve roof asset. Do not call the entire 1533–1537 physical building or roof material source-certified. Inherited photographic rights and 2026 capture-date limitations remain as recorded in `EVIDENCE_MATERIAL_QA.md`. All future editor operations, final capture and delivery are prime-owned.

**Scope validation:** The QA used existing private screenshots, renderer receipt, and image analysis from this owned folder. No Unreal invocation, source atlas edits, shared scripts, or repo/project package edits. The original full-size `view_image` transport failed; a Pillow-created private downsample and native pixel crop were inspected successfully and documented in the preceding addendum. Prime owns the shared PROJECT_MEMORY log.
