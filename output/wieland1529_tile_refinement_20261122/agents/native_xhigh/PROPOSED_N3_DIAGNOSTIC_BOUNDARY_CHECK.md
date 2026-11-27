# 1529 N Wieland — independent North Bath 3 R04 diagnostic boundary check

**Date:** 2026-11-22 (Chicago) | **Worker:** native_xhigh / existing independent monitor | **Operation:** read-only review of retained receipts and still images; no Blender execution or native file edits.

**Disposition: PROPOSED BOUNDED COLOR TEST ONLY — NOT YET AUTHORIZED FOR NATIVE MUTATION; NO CANDIDATE/CRITIC/TECHNICAL/OWNER PASS.** Worker-18's six-triangle source-face routing is independently corroborated by the original North r01 surface supplement. The exact stage is a proposed **North Bath 3 R04 wet-liner-only, zero-thickness, flat-source-color, NONRELEASE** diagnostic. Gate 3/source approval and prime's written scope remain prerequisites to any implementation.

## Frozen sources independently cross-checked

| Retained artifact | SHA-256 | Relevance |
| --- | --- | --- |
| North corrected r01 `Wieland-North-Bathrooms-r01.blend` | `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d` | **Immutable** North baseline, 497,566,595 bytes, 5,059 scene objects, 46 fixture assemblies, 210 referenced fixture objects |
| South corrected r01 `Wieland-South-Bathrooms-r01.blend` | `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864` | Entirely **out of N3 diagnostic scope**, unchanged |
| `agents/xhigh_visualization/CAN_IMPLEMENT_MATRIX.md` | `28e080f4ec2a3792a8aa756d2f4e0522a70abe2012683ab13124cb7db7d734ab` | Worker-18 broader readiness inventory; its N3 R03A wording is superseded by *wet-only R04* |
| `agents/xhigh_visualization/DERIVATIVE_DIAGNOSTIC_SCOPE.md` | `9207df4c04c485b01b291363cf70fe0c547b16bb823bdfbe8e9c4b51da329f8e` | Current, tighter worker-18 six-face/slot and transparent three-color diagnostic recipe |
| `agents/visualization/evidence/r01/North-surface-supplement.json` | `31361773fdab50fdac8a3217da986b211c9e10a86b6f946b2197cefd3bcd34c4` | Independently inspected original polygon indices, world normals/vertices, material slot and single eligible shower object |
| `agents/visualization/evidence/r01/camera-parity-manifest.json` | `fd1eff5d40dd17a291d9f5bdcd7156fd8e64393c1802b1988d404ceaa7ba4ca6` | All 28 selected view settings and six r02 framing overrides |
| `agents/visualization/evidence/r01/fixture-locks.json` | `16d63cce18e50dc07bfba158326add098f24d8a8d06659f6d81c7e1bab5836ff` | Bath 3 fixture identities and room/door/vanity/shower static bounds |
| `agents/xhigh_north_secondary/WALL_BY_WALL_RHYTHM_R04.md` | `154ab86190ab0becefaeb0b3bfba015413ca6118c6e67ed583b821fa05c1c97b` | Current six-face R04 design and retained dry floor, fixture and pan |

Hash comparison is against these **read-only receipts and selected documents**. No fresh source scene was opened, saved or rendered by this reviewer, and no derivative exists to compare.

## Source mesh and exactly six eligible original wet polygons

**Important object-type correction:** These six wet polygons belong to a **single existing parametric shower Generic_Models mesh**, **not an IFC wall object**. The dry vanity backing is a separate IFC wall, expressly excluded below. Source Blender object:

`Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3`

Mesh datablock: `SM_W1529_R_Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Pa.002`.

Original object translation **(-13.004889488, 22.974103928, 5.283199787) m**, no rotation/scale from the object-local source transform in worker-18's retained receipt. It has six zero-based material slots; **0/1/2 are protected** (metal, retained fitting finish, clear shower glass). Source `North-surface-supplement.json` independently records three eligible visible Emerald surfaces, each with **two triangles**, **one active shower-mesh user** and **hideRender=false**.

| Source wet plane | Original world plane / inward normal | Triangle polygon IDs | Original slot / contributing material | Existing exposed extent |
| --- | --- | --- | --- | --- |
| **West fittings wall** | X = **-13.754189491 m**; **+X** / (1,0,0) | **404, 405** | **slot 4**, `Interior finish study \| Tones Emerald on visible shower liner.001` | Y **22.555004120–23.405904770**; Z **5.335999966–8.100599289** |
| **Back wall** | Y = **22.555004120 m**; **+Y** / (0,1,0) | **406, 407** | **slot 3**, `Interior finish study \| Tones Emerald on visible shower liner` | X **-13.754189491–-12.255589485**; same Z |
| **East return wall** | X = **-12.255589485 m**; **-X** / (-1,0,0) | **708, 709** | **slot 5**, `Interior finish study \| Tones Emerald on visible shower liner.002` | Y **22.555004120–23.405904770**; same Z |

Existing clear modeled wet-liner height **2,764.599323 mm**, west and east side widths **850.900650 mm**, back width **1,498.600006 mm**. Those are source polygon dimensions, not waterproofed finished sizes. Their bottom Z is **27.400017 mm above** a nearby sampled pan level; the original shower pan/drain is not part of the eligible surface set. **No source polygons 0–403, 408–707 or 710 onward may change material binding.**

**Exact diagnostic edit-set requirement:** `P = {404,405,406,407,708,709}`; `Pwest={404,405}`, `Pback={406,407}`, `Peast={708,709}`; assert **three pairwise intersections are empty**, union cardinality **6**, source material slot membership **4/3/5** respectively, exact vertex coordinates/normals and original r01 scene object name/datablock identity unchanged. **Minor worker-18 wording correction:** `Pwest ∩ Pback ∩ Peast = ∅` is insufficient by itself to prove *pairwise* disjointness; the independent receipt shows they are disjoint, but future validation must test each of the three pairs explicitly.

Only **new, isolated neutral-color material datablocks** assigned to precisely these triangles are conceivable in a future authorized diagnostic. The original Emerald materials, original glass slot 2, hardware slots 0/1, UVs, geometry, hidden source users and all other shader branches/other rooms must remain identical. Verify **effective polygon material use and evaluated display**, not just matching material labels. Neither a whole-mesh substitution nor any global IFC/shared material replacement is permitted.

## Hard exclusions: Grey shared floor, dry White Dove, glazing, wood and fixed fixtures

**North Bath 3 Grey room floor:** `Interior finish study | North primary bath and WC | Carbone Ash 24 x 48` is a **shared material datablock**, despite its primary-room name. The Bath 3 Grey selection is `Mix Shader.002` / `Principled BSDF.003`, packed albedo `Cortar_Grey_BaseColor.jpg`, with:

```text
Normal.Z > 0.9200000
-13.7671003 < Position.X < -12.2426996
 22.5548000 < Position.Y < 24.7714005
  5.2712002 < Position.Z < 5.2951999
Exclude higher-priority active branch: Mix Shader.003
World module X = 0.6096000 m at origin -13.5193996 m
World module Y = 0.3048000 m at origin 22.4453011 m
```

The older `Mix Shader.001` Bath 2 Clay floor and `Mix Shader.003` primary Carbone remain in this same host graph, with the recorded higher-priority exclusions; all must retain **identical effective outputs**. No grey floor proxy, recalibrated body/joint mapping, shared floor node clone/rewrite, floor/pan substitution or shader graph simplification belongs to a wet-liner color diagnostic.

**Retained dry wall:** `IFC | IfcWallStandardCase | 16437951`, room-facing **X -13.766904831 m, +X**, original **slot 0 polygons 0/1** = **White Dove paint**. The R04 scheme explicitly **withdraws** the earlier R03A dry-wall tile extension. Keep the entire actual visible dry backing White Dove, existing faucet/mirror/cabinet contact and rail/twin mounts fixed. Earlier source comparison puts the vanity faucet bounding back **13.506889 mm** ahead of the dry face and wet liner offset **12.715341 mm**; the hypothetical **0.791548 mm** remainder before adhesive does not establish positive build-up capacity. Never cover mirror/wood, shift cabinet, tile the WC wall, or invent a matching tiled dry zone.

**West shower fittings (same protected wet mesh):** original Brizo Roccesco Black Onyx `T755110-BNXLHP + HL75110-BNX` valve/plate, Levoir `88798-BNX` slide bar/handshower/hose, `RP71648BNX` arm and `81392-BNX-2.5` raincan must preserve original object matrices, parents, material, finish, mounting properties and visibility. Separate dry-zone Hansgrohe AddStoris `41767340` (with scheduled correction `41787340`), `41787340`, `41756340` references remain **Brushed Black Chrome**, distinctly different from Brizo **Black Onyx**. Existing towel bar remains on its r01 corrected solid-wall position. Preserve all **30 historical r01 correction transforms** as well as the **five South powder mini-towel-bar metadata corrections**. Do not repeat historical 57 moves.

**Retained basin/vanity/mirror:** wood-fronted `Casework_Countertop167_Countertop_2` original bounded region X **[-13.7669,-13.3097]**, Y **[24.2187,24.7965]**, Z **[5.2324,6.1474]**; separate `KOHLER Kathryn K-2330` basin X **[-13.7337,-13.3365]**, Y **[24.2561,24.7597]**, Z **[5.9501,6.1221]**. Preserve cabinet, timber material/UV, pale basin, mirror, retained vanity faucet `650110LF-BNX` and original wall/light/casing objects. No invented timber extension or material warm-up to help Sage/Capri read.

**Wet floor, base and point drain:** preserve existing `MI_W1529_R_Porcelain__Ivory` shower pan, curb/glazing/doorway and original square **BNX 4-in BT062415-BNX point drain** near **(-13.0050, 22.9868, 5.3086) m**, plus all drain/basin objects and finish assignments. The native-shower/point-drain arrangement conflicts with one tub-surround schedule label; a diagnostic must not make up a pan tile, new niche, drain/fall layout, sloping substrate, waterproofing detail, or inferred new 24×24 floor. Independent audit of the broader full scene must retain **5,059 North/4,158 South** named objects and all **85** assemblies, unchanged lights/cameras/world, 38 tracked tile materials/61 origins outside precisely authorized future proxy additions.

## Six r02 framing parity rules — preserved for the pilot

The **six original framing-r02 overrides remain mandatory locks**; the proposed *additional context camera* below is **not a seventh replacement**. Reference: `agents/native_xhigh/INTEGRITY_AND_CAMERA_GATE.md`, `agents/visualization/CAMERA_PARITY.md`, exact JSON manifest hash above.

| Existing locked r02 view | Camera XYZ (m) | Target XYZ (m) | Lens |
| --- | --- | --- | ---: |
| North Primary-shower | (-12.11, 12.50, 6.62) | (-12.11, 13.60, 6.60) | **12 mm** |
| North Bath-2-vanity | (-12.90, 21.10, 6.74) | (-12.44, 20.53, 6.18) | **26 mm** |
| North Bath-3-vanity | (-12.70, 24.15, 6.78) | (-13.55, 24.508, 6.15) | **28 mm** |
| North Correction-north-0-1 | (-12.60, 13.35, 6.42) | (-11.40, 13.35, 6.42) | **27 mm** |
| South Bath-2-vanity | (-6.45, 13.88, 9.82) | (-7.25, 14.192, 9.18) | **26 mm** |
| South Bath-3-vanity | (-2.24, 16.85, 9.83) | (-1.38, 16.43, 9.18) | **28 mm** |

**Required parity checks** (apply to all six and unchanged state of the remaining 22 selected view identities):

1. **Full matrix/orientation:** Compare exact `camera.matrixWorld` and look-at result, not rounded camera XYZ/target alone.
2. **Optics:** Preserve projection, lens, sensor size/fit, shift, clip planes, depth of field, frame and aspect. The rounded values in this table identify views; the manifest's full floating-point fields control.
3. **Lighting and world:** Preserve **141 North/98 South** source light object identities/positions, world/collections/visibility and per-view fill hash. Temporary `Continuation review camera` views use the established **10 W / 0.36 m DISK** fill, `visibleGlossy=false`; existing saved interior-still camera views use **fill OFF**.
4. **Color pipeline:** Freeze **AgX / Medium High Contrast**, exposure about **-0.34** (full saved float from JSON), gamma 1, white balance settings, seed and denoiser. No variant-specific exposure, gloss, shadow or new source lights.
5. **Fresh matched comparison:** Historical r01 **800×600, 32 samples, 12-second-limited** photos are context only. Any future color proxy must have a **fresh flat CURRENT** and exact-condition **flat Capri** comparison (optional separately approved flat Sage); same camera, light, resolution, seed and fixed-sample settings. A tiny nonrelease pilot may use the integrator's bounded **800×600 / 32 fixed samples / no time cap** policy rather than force the full **1600×1200 / 128** quality stage, as long as **every compared state uses the identical policy and no photoreal PASS is claimed**.
6. **Saved/reopened state and records:** No permanent new camera in source or derivative, and all original **28 camera identities** remain. A temporary supplemental context camera, if separately authorized, must be render-only, restored before saving and described by a new locked matrix/lens/fill manifest applied identically to all compared states. Independently re-open any future derivative, verify geometry/object/camera/light/material allow-list, image labels, SHA and preserved r01 sources. The inherited South `72>64` Cycles-closure warning is outside this North-only pilot; leave South unchanged.

The two original Bath 3 selected views expose the current visual gap: **wet shower** camera (-12.52,23.27,6.61) -> (-13.60,22.96,6.71), **16.2 mm** lens, shows tiled shower and a sliver of White Dove but little wood; **r02 vanity** above shows wood/white sink and a sliver of glazing but no meaningful wet color. Therefore two independent crops cannot by themselves establish whole-room wet-to-wood coherence.

## Supplemental single-frame wet/wood context — feasibility screen, not render proof

**Finding: GEOMETRICALLY PLAUSIBLE, NOT VERIFIED. No current receipt proves it impossible or that it succeeds.**

- Original Bath 3 plan box: X **[-13.767,-12.243]**, Y **[22.555,24.771]**. Shower wet aperture extends toward Y **23.405905**; retained wood vanity is farther north at Y **24.2187–24.7965** on west side. The original east-edge door bounds from r01 fixture locks are X **[-12.2683,-12.0968]**, Y **[23.8695,24.8093]**, Z **[5.2832,7.8105]**. Thus a **door-side diagonal sightline** from the east/north side can in principle aim between the wet portal and west-side vanity without modifying objects.
- Worker-18's **unverified search seed** is a transient camera approximately **(-12.45,24.65,6.68) m**, aiming **(-13.25,23.88,6.45) m**, **14–16 mm** lens. Using source portal/vanity horizontal centers, the approximate horizontal bearing separation at this camera is **about 59°**. On a 36-mm sensor, a 14–16-mm lens supplies roughly **104°–97° horizontal FOV**, enough *in angular terms* for both regions. This is only **2D framing arithmetic**: it is not a visibility-ray proof, and the close room width/door/glass/toilet/partition can partially block one region.
- The **2,764.6-mm wet liner height** and vanity cabinet extending down to Z **5.2324** are unlikely to permit **complete full-height shower and full vanity** in an attractive same optical frame at that short distance without an extreme wide-angle perspective. The request is to show recognizable **portal and wood vanity together**, not certify every fixture/return in one image. Avoid cropped camera positions inside walls/door leaf, near-plane clipping, fictitious transparent partitions, hidden toilet/glass or distorted 8–10-mm fisheye presentations.

**Future bounded visual test when a prime-authorized candidate exists:** set a temporary supplemental camera in a separate render process; check the actual optics/ray path through existing open doorway, shower glazing and wall/door/cabinet occlusions; verify **nontrivial simultaneously visible wet surface AND retained timber vanity/white basin** in one raster; freeze this camera/lens/lighting matrix for **current flat and candidate flat** comparisons; disclose all occlusions and missing context. Do not save the supplemental camera into r01 or count it as one of the six r02 overrides.

**Truthful cap if geometry/occlusion defeats a single frame:** label **“NO UNOBSTRUCTED SINGLE-FRAME WET+VANITY CONTEXT; WHOLE-ROOM COMPOSITION INCONCLUSIVE”** and provide two existing matched original camera views plus a separate accurate plan/sightline/threshold diagram. These are useful zone diagnostics, **not** a holistic wet/dry aesthetic verdict; do not crop/reposition the wood, delete a wall, use a composite/stitch and call it one optical frame, or grant aesthetic PASS by inference.

## Preconditions and eventual independent r02/DIAG01 readback

1. Prime freezes exact **N3-R04-B Capri wet-only** and whether current-Emerald-flat and optional **N3-R04-A Sage** are included; current critic scores **N3 A 7.575 REVISE / B 7.200 REVISE** are document-stage, not native-render scores. QA14 wet-use/lot/true-color ROI and source authenticity remain separate holds. No photo texture, painted tile seams, embossed grout, manufacturer-face/repetition/waterproofing or true-gauge claim in a flat diagnostic.
2. Builder clones r01 and isolates **three new neutral materials** over exactly **six original triangles**, without changing any vertex/UV/material users outside target polygons, source Emerald graphs, original glass slot, fixed fixture matrices, White Dove dry and Grey floor shared shader. CURRENT flat and Capri flat have the **same opaque nonmetallic texture-free shading** and differ only by source-photo-derived disclosed color. If a source ROI includes Capri's white presentation canvas or printed grout, mark **COLOR UNCERTAIN / SUPPRESS**, not a color fact.
3. Every output image has a permanent **NONRELEASE COLOR-MASS / NO ACTUAL TILE FACE, GROUT, RELIEF, WET DETAIL / NOT COLOR-CALIBRATED** banner and exact variant/scope. Historical glossy r01 Emerald must be labeled as **context**, never a same-method flat baseline. The separate conditional Capri body/joint course diagram remains **2D only**, not printed as fake 3D grout or tile over the wall.
4. On receipt of an **actual** saved derivative, an independent fresh-process reread must compare **all 5,059 North object states**, 46 assemblies/210 fixture refs, original geometry/UV/curve/normal/attribute data, 30 mounting corrections, mirror/wood/glazing/pan/drain, source material and shared floor graph hashes, all **28** camera settings/six override values, original packed textures and baseline SHA; only an authorized new-material/target-polygon delta is allowed. South unchanged. Require actual image evidence for wet/dry color and the additional context camera if it was authorized.
5. **Current verdict: NO ACTUAL CANDIDATE TO SCORE OR ACCEPT.** This file supplies a verified proposed mask and a narrowly bounded camera feasibility hypothesis only. It grants neither Blender edit authorization, Gate 3 material approval, Gate 4 appearance proof, independent critic PASS nor owner product/constructability approval.

### Reviewer coordination / small documentation correction

Worker-18 `CAN_IMPLEMENT_MATRIX.md` line 25 describes a **historical R03A** N3 wet-plus-dry direction. The controlling **R04** revision and `DERIVATIVE_DIAGNOSTIC_SCOPE.md` correctly supersede it with **six wet triangles only** and the dry White Dove retained. Do not use the earlier R03A wet-plus-dry interpretation to enlarge the pilot. Likewise, where worker-18 described an empty three-way intersection as “pairwise” disjoint, require the actual three explicit pairwise tests. These are **recipe clarity corrections**, not observed scene defects. Notify prime; do not alter worker-18's file.

**No Blender model, camera, source image, Revit, Smartsheet, producer source, or prior report was changed.** This is an independent read-only gate for a hypothetical diagnostic. Leave monitor active for subsequent candidate verification under prime instruction.
