# Native coordination notes — South Bath 2 / 3

22 November 2026 · read-only evidence addendum to SCHEMES.md r03 · **NO FINISHED-FACE SURVEY OR IMPLEMENTATION AUTHORIZATION**

## Evidence newly available

The integrator's [NATIVE_SURFACE_LAYERS.md](../visualization/NATIVE_SURFACE_LAYERS.md) was read after the r02 scheme submission. It provides fresh source shader conditions, saved coordinate modules and layer precedence. These improve the handoff below but do not establish wall-face edges, construction dimensions, available tile build-up, net area or actual tile work size. All coordinates are **absolute model metres**, not heights above a finished floor.

## Existing wet-wall mask orientation

These are provisional correlations between the preserved zone definitions and existing masks, to be checked against actual faces by the integrator. A named material can have several object users or mask coverage different from the exposed wall. r03 changes S2-B from Soreno to Jasper and S3-B's V from Sand to Jasper; it changes no geometry or zone extent. Refer to SCHEMES.md r03 for current materials and orientations.

| Room / zone | Existing material suffix | Source mask bounds, rounded for readable orientation only |
| --- | --- | --- |
| Bath 2 W-L, candidate long wall | Tones Sapphire tub surround .002 / .003 / .004 | Normal Y > 0.91; Y 12.297–12.303; X -7.445 to -5.929; Z 9.03–11.39. |
| Bath 2 first end | Tones Sapphire tub surround, base | Normal X > 0.91; X -7.445 to -7.439; Y 12.296–13.120; Z 9.03–11.39. |
| Bath 2 opposite end | Tones Sapphire tub surround .001 | Normal X < -0.91; X -5.937 to -5.931; Y 12.296–13.120; Z 9.03–11.39. |
| Bath 3 W-L, candidate long wall | Tones Opal tub surround, base | Normal X > 0.91; X -3.337 to -3.331; Y 16.198–17.726; Z 9.03–11.39. |
| Bath 3 first end | Tones Opal tub surround .001 | Normal Y > 0.91; Y 16.199–16.205; X -3.339 to -2.518; Z 9.03–11.39. |
| Bath 3 opposite end | Tones Opal tub surround .002 | Normal Y < -0.91; Y 17.720–17.726; X -3.339 to -2.518; Z 9.03–11.39. |

The source wet views were rechecked in light of this orientation. Bath 2's rainhead/controls/tub spout are on an end wall, while its white handshower and horizontal support assembly are visible against the adjacent long wall. Bath 3's chrome head, controls and handshower are visible on its end wall. The integrator must confirm those host correlations from native geometry rather than using the photograph alone.

**Specific A-option review question:** Bath 2 A places Dust Blue on the long wall and Sand on both ends. This means the white rainhead/controls need to remain legible against Sand at the unchanged baseline light, while the handshower assembly is backed by Dust Blue. It is not correct to claim every white fitting has a blue background. If the end-wall fittings lose definition, return that finding to the author/critic before changing the product, extent or fixtures.

## Existing level-floor mask discrimination

Both room layers belong to the shared floor material named `Interior finish study | South primary bath, shower floor and WC | Capri Oyster 24 x 24` on `Floors_Floor_Generic_-_1_-2_`. The material title does not identify the active room finish.

| Room | Active source branch | Positive mask | Precedence to preserve |
| --- | --- | --- | --- |
| Bath 2 | Principled BSDF.003; Cortar_Grey_BaseColor.jpg; Mix Shader.002 | Normal Z > 0.92; Z 8.5223999–8.5464001; X -7.4425001 to -5.9340000; Y 12.2995996–14.4621000 | Exclude higher Mix Shader.004 and Mix Shader.003 regions. |
| Bath 3 | Principled BSDF.004; Cortar_Bone_BaseColor.jpg; Mix Shader.003 | Normal Z > 0.92; Z 8.5223999–8.5464001; X -3.3340001 to -1.2254000; Y 16.2015991–17.7229004 | Exclude higher Mix Shader.004 regions. |

The source modules in both rows are X 0.6096 m / Y 0.3048 m, corresponding to saved nominal 24 × 12-in mapping. They are source shader values, not verified current product body dimensions. Proposed Sand 24 × 24-in mapping cannot be achieved by replacing the image alone; the correct isolated branch, physical module, joint and genuine face must change together in an authorized derivative.

Do not calculate procurement area by multiplying mask extents. Faces may be absent, occluded, trimmed by room geometry or excluded by higher layers. The Bath 3 floor rectangle must not be interpreted as authority for a pan.

## Required read-only measurement return

A narrow geometry export from the designated integrator should return the following, before any candidate authoring:

1. Actual exposed polygon limits for W-L, both end walls, V and F, with local axes, face normal and object/material users. Identify apertures and existing niches; return none only when verified absent.
2. Existing tub-rim contact datum and ceiling/end boundaries, and hardware center/footprint positions on each relevant wall. Keep corrected mounting and all fixture matrices fixed.
3. Vanity-wall intersections at counter, basin, mirror, towel bar, door casing and window trim. Report available finish build-up/clearance from model geometry where measurable. Where construction information is not modeled, mark it unknown.
4. The floor's exposed room boundary and doorway/threshold geometry, separate from shader-mask rectangles. Keep Bath 3's configuration conflict outside the proposed floor study.
5. Current product body width/height, joint width, edge and tile/adhesive build-up from verified technical evidence or explicitly unknown. Do not replace missing work size with nominal 609.6/1219.2 mm and call it measured.

## Setting-out method for measured inputs

This is arithmetic guidance, not a measured elevation. For a verified wall width `W`, actual tile body width `b`, joint `g`, and `n` full tiles between two equal cut ends, each end cut is:

`c = [W - n*b - (n+1)*g] / 2`

Check candidate values of `n` and choose a physically valid arrangement with deliberate balanced ends, no avoidable sliver and no awkward joint through a fixed fitting. A center joint with two cut tiles corresponds to `n = 0`; a single full-width cut on a short wall is another legitimate arrangement. Do not force a full tile into the center if it creates weak narrow ends.

For height, test the verified tub-rim datum against full bottom courses and a balanced top cut. Any relationship to the vanity, mirror or window must follow the actual measured elevations. r03 requests horizontal wall modules for S2-A/S2-B/S3-A and vertical modules for S3-B, all straight stack with conditional 1/8-in design joints. Actual product/lot minima govern.

**Dry-wall build-up is unresolved.** A color-only material swap does not prove that an 8-mm or thicker tile plus adhesive fits around a retained flush mirror, stone counter and fittings. Do not depict paper-thin cladding as a construction solution. If the existing geometry cannot support V's proposed complete tiled plane, obtain a real detail or return a composition revision; do not move retained fixtures or silently omit the vanity wall.

## Review status

The critic's subsequent GATE2_SOUTH_SECONDARY_R01.md reviewed the actual r02 files and returned **REVISE on all four**. CRITIC_RESPONSE_R03.md addresses all 16 numbered corrections, with measurement/native proof still open. External Deep Research remains **STARTED / PENDING REPORT** per the critic's record of prime's latest instruction; no research conclusions have been received here.

This addendum closes no gate and performs no native operation. r03 re-review, technical dispositions, face measurements, native proof, external-report disposition and prime final authorization remain pending.

