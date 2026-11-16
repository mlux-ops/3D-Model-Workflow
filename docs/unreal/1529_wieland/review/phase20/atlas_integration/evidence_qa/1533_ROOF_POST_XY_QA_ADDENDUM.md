# 1533–1537 N Wieland — post-XY roof material acceptance addendum

**Date:** 2026-11-15 local (2026-11-16 UTC). **Reviewer:** evidence/material QA worker 6. **Action:** independent read-only review of prime's newly captured 1533 roof image. **Decision:** **PASS — previously visible vertical roof streaking / obvious XY texture discontinuity resolved in this rendered view.** Keep current roof appearance as-is for this defect; additional material edits for the prior streaking are not justified by this evidence. **Full material and model release: CONDITIONAL / UNVERIFIED on gates below.**

## Evidence inspected

- Prime full-resolution screenshot: `../pilot_postfix/1533_roof_post_xy_atlas_pilot_realtime.0000.png`, **1920×1080 RGBA**, 3,540,780 bytes, SHA-256 `c2f4fff40d721e0946ff241830b55100fbb8ed5b45042659dd591a26ebda02e3`.
- Prime post-XY preview: `../previews/1533_roof_post_xy_atlas_pilot.jpg`, **960×540**, SHA-256 `d733461485fdaf6199dec8ec8057f8a844e5c876452a95f19e2a2be122e742fe`.
- Historical streaked comparison: `../previews/1533_roof_repaired_saved_realtime.jpg`, **960×540**, SHA-256 `374862dc5fa835933dbe7635a4ac4a4a67d2761acadedcb91e9acfc52b5929d7`.
- Prime capture receipt: `../pilot_postfix/pilot_receipt.json` describes real-time screenshot with 8 samples, 64 warm-up frames, 1920×1080 image, Nanite mode 0, append limit 10000, and restored pre-exposure 4. No live editor interrogation was performed in QA.
- Independent 1400px full-frame reduced derivative and **700×340 native-resolution source-pixel roof crop**, created from prime's PNG only, reside in this `evidence_qa` folder. No third-party atlas photographs copied or redistributed.

## Independent visual conclusion

The **new** dark umber/brown roof membrane renders as one continuous planar surface. At the full-frame view its color and rough, low-gloss character are internally consistent. The previously conspicuous repeated bright vertical columns and long streaking pattern are absent. Roof perimeter/parapet outlines are visually continuous where shown; the far brick parapet and near right-hand red-brick return do not show an apparent material seam or roofing UV discontinuity at this camera. The native-resolution roof crop shows fine, non-directional grain, without a discernible repeated bright stripe or macro tile grid. Some light gradients originate plausibly from camera/shading and do not establish incorrect UV mapping.

For a reproducible supplementary metric, `inspect_1533_post_xy.py` normalizes both images to 960×540 and measures an identical central roof ROI (`x=326..547`, `y=219..363`). It removes a 31-pixel horizontal low-pass trend from each column-mean grayscale signal. The old screenshot's **detrended column-mean CV is 0.020662**, and the post-XY screenshot's is **0.001745**, an **approximately 91.6% reduction** in that visible striping measure. Absolute mean brightness is different (**56.8 vs 74.6** 8-bit luma), so this metric is corroborative, not a controlled scientific A/B isolation of shader/lighting. The normalizing CV partially mitigates, but does not erase, changes in exposure, tone mapping, or roof tone. The imaging metric does not certify physical tile dimensions or concealed geometry. Supporting data and original hashes in `1533_roof_post_xy_image_stats.json`.

## Acceptance matrix

| Gate | Verdict | Evidence / next required proof |
| --- | --- | --- |
| Previous high-contrast repeated roof streaks | **PASS — fixed in post-XY image** | Direct full-frame comparison and source-pixel ROI; no further work for this visual defect. |
| Visible roof seam / directional repetition at submitted view | **PASS** | No visible roof membrane discontinuity at 1920×1080 native image, with flat visible dark roofing; this is a camera-specific appearance check. |
| Roof matte character | **PASS (visual)** | Moderate-dark, low-gloss surface, no obvious unwanted highlights; exact material parameters not obtained. |
| Roof physical color / assembly identity | **UNVERIFIED** | Actual roofing product/reference color and field-current 2026 roof photograph not supplied. Screenshot dark brown is appearance only, not proof that the real 1533 roof has this color or substrate. |
| Bound color/diffuse texture bitmap | **UNVERIFIED** | Require exact roof material path, material graph or material instance parameter readback, parent chain, source bitmap asset path and package existence, and verified connection to Base Color; actor snapshot only reports material path, not bound texture. A visually solid-color surface is not evidence of a bound bitmap. |
| Roof UV mapping and physically scaled texture/texel density | **UNVERIFIED** | Prime should provide roof mesh UV0 or world-aligned coordinate mapping, UV scale and units, measured roof span in cm, source bitmap tile dimensions and resulting repeat metres per tile / texel density. A flat dark surface with no discernible pattern cannot demonstrate correct roofing sheet widths. |
| Anti-repeat and relief under alternate lighting | **CONDITIONAL** | No streak at submitted angle. Require one same-camera neutral and one grazing-light image with fixed exposure, plus a wider opposite-axis or close-up view to exclude directional repetition/sparkle/bump defects. Existing refit-review frames may support but must be tied to the same post-XY saved material revision. |
| Geometry and measured roof fit | **UNVERIFIED in image** | Prior copied roof has saved target elevation Z 1364.14 cm; obtain world-space mesh/roof sample residual against measured datum (acceptance asks reliable <=30 cm patches), validate parapet/back-plane and lot-side connections and variant suppression in final live readback from prime. |
| Source photograph rights / material provenance | **UNVERIFIED** | The Zumper 1533–37 atlas source photograph has uncleared republication rights. Assert no atlas pixels imported into roof/base color/decal/plane; record provenance/license for independently created seamless bitmap(s) and any retained inherited textures. Internal screenshot review alone does not clear source material. |

## Prime handoff

**Recommended action:** retain the post-XY roof material unchanged for visual streaking. Move this discrete issue from **FAIL** to **PASS (post-XY camera view)**. Preserve the distinct **UNVERIFIED** gates on material bitmap, physical UV scale, capture/rights, alternate exposure/grazing, and mesh registration. Do not mark the entire 1533–37 façade or roofing assembly as as-built accepted solely on a clean roof screenshot. Keep 1533–37 physically one footprint (`W-GIS-058`, City `815229`, county `780226`) and retain the original photographic roofline/height evidence limitations from `EVIDENCE_MATERIAL_QA.md`.

## Tool operation note for prime's central error log

Two calls to the local image viewer for the 1920×1080 PNG returned transport `AioRpcError`, underlying cause unknown. **Resolution:** used a read-only Pillow conversion/crop within the assigned `evidence_qa` folder; visually opened the resulting reduced full-frame image and the actual native-resolution roof crop. Original PNG was also validated by Pillow at 1920×1080 RGBA and hashed; no source screenshot modified. Status: **resolved for inspection**. Prime owns shared `PROJECT_MEMORY.md` and should mirror this tool issue and workaround there.
