# Packed tile source review — r01 baseline

**2026-11-22 · read-only QA input; candidate map acceptance HELD.** Exact image bytes were extracted from staged r01 files and checked against their packed-resource SHA-256 values. Original models and image files remain unchanged. All 20 unique bitmaps were visually inspected in five bounded contact sheets; 18 are tile-related color images and two are retained wood color/height images reached through the shared North floor shader.

The evidence is evidence/r01/source-map-review.json, evidence/r01/packed-tile-sources/ and evidence/r01/map-review/map-sources-01.jpg through map-sources-05.jpg. Contact sheets are labeled inspection previews, not newly specified material maps. Manufacturer provenance and actual product-face count are still subject to material QA.

## Actual packed image resolution

| Modeled source | Encoded image size | What the evidence supports |
| --- | --- | --- |
| Carbone Ash 101129526 | 148 x 292 px; horizontal version 292 x 148 | One visible stone-face pattern in two orientations; not two genuine faces. |
| Capri Oyster wall 101487718 | 582 x 292 px | One pale source image; additional genuine faces not supplied in these bindings. |
| Capri Oyster floor 101488070 | 292 x 292 px | One pale square source image; cannot establish product face variation. |
| Cortar Bone / Charcoal / Clay | 1701 x 1701 px each | Square color swatches; not a documented multiple-face set. |
| Cortar Grey | 1200 x 1200 px | One square color swatch. |
| Cortar Bone Ribbed | 2560 x 900 px | Directional rib image; physical relief/pitch and baked shading require source confirmation. |
| Haze Camel / Wheat | 64 x 256 px each | Two different color sources; not two faces of the same color. |
| Tones Copper / Opal / Sandstone / Sapphire | 128 x 1024 px each | One elongated bitmap per color. |
| Tones Emerald | 256 x 2048 px | One elongated green/olive bitmap. |
| Vera Forma Earth Lines / Indigo Edge | 2048 x 2048 px each | Different products/patterns, one square image each; visible relief shading is not a measured height map. |
| Retained white-oak color / joints map | 4096 x 4096 px each | Existing wood atlas/background; preserve outside accepted tile masks. |

All color images are bound as sRGB. The oak fine-grain/joints image is a Non-Color greyscale map. No dedicated additional genuine tile-face atlas or independent tile normal/height bitmap set was established by the tracked bindings. Procedural grout/bump nodes exist and must be assessed separately from the packed color files.

## Confirmed limitations and qualified observations

**Carbone detail and repetition.** Its current 148 x 292 source is mapped to a 0.601548 x 1.201496 m physical module. That is approximately 4.1 mm per source pixel. Larger render output or AI upscaling cannot establish missing physical surface detail. The two Carbone images visibly contain the same veining pattern in rotated orientation; counting them as independent product faces would be wrong. The North primary room/detail images show repeated vein landmarks and limited close-view texture detail. This is a material appearance limitation, not a corrupted model or evidence that the real product is defective.

**No proven multi-face tile set.** None of the 18 tile-related bitmap entries demonstrates a labeled or traceable multi-face set. Some are continuous color crops and some show a designed relief pattern. A bitmap's pixel dimensions, different orientation, separate JPG encoding or nominal shader layer count cannot establish a genuine additional manufacturer face. The repeat test must distinguish intentional manufactured ribs/joints from repeated photographic landmarks.

**Source aspect and physical module require reconciliation.** Tones images have a 1:8 image aspect while the saved 2 x 20-inch layout module is 1:10. Haze sources are 1:4 while the saved 5 x 1.6-inch horizontal module is 3.125:1. Earth Lines uses a square source with a saved 10 x 2-inch horizontal module. These ratios do not, by themselves, prove a wrong product: a source may be a cropped texture region. They do require a documented crop/orientation/pattern-scale explanation before claiming the image represents one true tile face at the modeled proportions. Do not silently stretch a dimensional motif into a new physical pitch.

**Relief is not certified from color.** Bone Ribbed and Vera Forma color images include strong light/dark relief cues. Their current shader graphs and material names alone do not establish actual sculpted depth, a physically correct independent normal map, or positive clearance above the grout floor. Required acceptance remains measured pattern relief, grout step and clearance, plus native grazing-light inspection. Existing primary vanity flutes are actual retained geometry; preserve their shape separately from the color map.

**Higher pixel count is not source authentication.** The Cortar/Vera Forma resolutions are larger, but the audit has not independently established original capture resolution, source photographs or manufacturer face IDs. The current file-size check must not be turned into a product-authenticity PASS.

## Nonrepetition proof for accepted candidates

1. Material QA identifies exact approved product/finish/format and obtains flat, genuine face images with source URLs, dates, native resolution and face IDs where available. Count independent faces explicitly. A product needing additional imagery stays on hold; do not fabricate missing faces or add arbitrary tint/noise to disguise a repeated sample.
2. Record accepted orientation, directional grain, atlas dimensions or per-tile sampling method, deterministic seed and face sequence. Prevent adjacent duplicates where the genuine set permits it. Apply identical transforms to color/roughness/normal/height, with correct directional-normal handling. Choose color-map switching within a controlled surface shader rather than multiplying expensive BSDF branches for every image.
3. Use the exact approved physical tile body plus joint/module and recorded room mask. Keep world datums consistent at corners, niches and thresholds. Source resolution must support the nearest approved camera; assess projected texel density and the native close view rather than accepting an arbitrary export resolution.
4. Review every map in a 3 x 3 wrap including the four-way corner. Inspect the largest intended uninterrupted room surface and more than one atlas repeat. A large atlas that only conceals periodicity inside a small swatch does not pass. Genuine tile joints and designed rib motifs are retained.
5. Reopen the saved Blender derivative independently and inspect neutral, retained-room and separate grazing-light renders, close and full-room views. Record visible repeat landmarks, alignment, gloss, seams, dimensional relief and every pending source limitation. Tile material appearance passes only after this actual-image review, independently from file/geometry integrity.

This review requests better evidence where needed. It authorizes no product substitution or shader correction. Written Gate 2, exact material QA and prime acceptance remain prerequisites to native appearance changes.
