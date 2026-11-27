# North Bath 3 DIAG01 — bounded native read-only inspection disposition

**2026-11-22 | worker-18 | GPT-6 Extra High-assigned native integrator | NO SAVED MODEL / NO RENDER**

**Decision:** **GO for the narrow source-integrity and six-face material-scope preflight only. NO-GO for declaring a complete wet-to-vanity context camera or for starting derivative/material/render work without a new explicit prime written approval.** The four ray-tested supplemental camera seeds did not prove an unobstructed composition of both wet portal and retained timber vanity.

## Actual executed process / preservation

- Prime's first specific authorization: `audit/DIAG01_READONLY_PREFLIGHT_AUTHORIZATION.md`. First **single** Blender 5.3 read-only background open failed closed on a **scene/data object-count category mismatch**; original JSON/log remain unchanged as `DIAG01_NATIVE_PREFLIGHT.json` and `DIAG01_BLENDER_STDOUT.log`.
- Cause and recovery documented **before retry** in `COUNT_SEMANTICS_CAUSE_ANALYSIS.md` and append-only `PROJECT_MEMORY.md`. Prime's separate written one-time recovery authorization: `audit/DIAG01_READONLY_RETRY_AUTHORIZATION.md`.
- Exactly **one changed-method retry** then opened the original immutable `Wieland-North-Bathrooms-r01.blend` in **Blender 5.3.0, build 02f0899d78e3** with `--background --factory-startup --disable-autoexec`. Retried-script SHA256 **baaa8b96e753033cbbc88bc0c8ca83e19e4a55de3ba7ad3a5120de63e3ba8a22**.
- Second process finished **exit code 0**, native JSON `DIAG01_NATIVE_PREFLIGHT_R02.json`, permanent log `DIAG01_BLENDER_STDOUT_R02.log`; receipt SHA256 **abf58247b8eeadaf232e95bfd369725f3a0ed09b197de034d68133a3998d9d3b**.
- **North r01 SHA256 before and after BOTH opens was identical:** `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d` (497,566,595 bytes). The only Blender process afterward was the existing untouched **UI PID 20288** (original start 2026-11-22 15:38:40 local). Neither inspection rendered, saved a scene/derivative, added a camera, reassigned material, altered mesh/UV/fittings, or touched South/Revit/Smartsheet. No third native run authorized or performed.
- Before the first run, disk E had ~88.8 GB available and NVIDIA RTX 4080 had ~7,374 MiB/16,376 MiB VRAM in use at ~8% reported GPU utilization. **No GPU render was attempted.**

## Native original state: validated count semantics and masks

| Check | Actual saved source readback | Result |
| --- | --- | --- |
| Source scene object count | **5,059** active `scene.objects`, with **exact 5,059-name set equality** to frozen `North-native-baseline.json.objectStates` | PASS |
| All Blender object datablocks | **5,068** `bpy.data.objects`: 5,059 scene members + **9 data-only objects**; all nine are unused/unlinked tree assets, not other-scene members | PASS explained; earlier assertion erroneously compared these different categories |
| Additional scenes | Only `Scene`, with 5,059 linked objects; 0 additional-scene data-only members | PASS |
| Original 49 cameras | All names match frozen camera records, 49 in scene; full world matrix maximum residual **0.0**, checked lens/sensor/clip/shift against frozen settings | PASS |
| Original lights | **141** scene light objects | PASS count; full light-property/fill independent image parity is a future render gate |
| Source selected-view manifest | **28** view receipts, **6** historical r02 framing overrides, unmodified | PASS read-only manifest; no transient camera object created |
| Original fixture assemblies | Locked fixture record **46** North assemblies, hash verified from source receipt. Script independently resolved **37/37** names selected from its static/fixture-name subset; this is **not a full independent 210-component fixture matrix comparison** | Partial receipt plus complete original source-byte lock; no save/placement |
| Wet material use | Three original Tones Emerald material datablocks each used only by original North Bath 3 shower mesh. Mesh has exactly six slots, with source wet slots contributing exactly two polygons apiece | PASS |
| Protected wet host slots | Source shower slot0 steel/fittings **341 polygons**, slot1 porcelain **526**, slot2 clear glass **76**; unchanged. Wet slots3/4/5 each have 2 polygons | PASS; slot0–2 expressly excluded from future material scope |

The **nine data-only Blender objects** are `Tree_English_Oak_Forest_01_B`, `Tree_English_Oak_Forest_01_C`, `Tree_Ginkgo_01_A`, `Tree_Ginkgo_01_B`, `Tree_Ginkgo_01_C`, `Tree_Norway_Maple_Forest_01_A`, `Tree_Norway_Maple_Forest_01_B`, `Tree_Norway_Maple_Forest_01_C`, and `Tree_Silver_Birch_01_B`. The prior 5,059 number was a **scene-object count**, not an independently documented global datablock total. The retry did not suppress or delete these nine datablocks.

### Exact N3 original wet-polygon allow-list, zero shared assignment

**Single source host:** `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3`; mesh `SM_W1529_R_Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Pa.002`.

| Wet plane | Original triangle indices | Existing material slot | Normal | Result |
| --- | --- | --- | --- | --- |
| West fittings wall | **404,405** | **4**, Tones Emerald `.001` | **+X** | PASS |
| Back wall | **406,407** | **3**, Tones Emerald | **+Y** | PASS |
| East wall | **708,709** | **5**, Tones Emerald `.002` | **-X** | PASS |

Each pair is disjoint; union six triangles. They are the only visible users of their three independent Emerald wet materials. Original r01 dry **White Dove** vanity/rail paint, **Cortar Grey shared room-floor branch**, separate original point-drain shower pan/BT062415-BNX, glazing, basin, wood cabinet, mirrors and all original fixture materials are **out of scope**. No color or face/shader changes were made.

## Supplemental one-frame room context: four ray probes, **NOT yet viable**

All four tests used **only mathematical camera vectors and Blender scene geometry ray casts**. No native camera was created, no image was rendered and no geometry was concealed. Optic frustum checks used 36-mm horizontal sensor and a 4:3 sampling ratio, not a native camera validation image. Ray hit stacks include glazing, fixture geometry and existing background objects; a ray reaching one chosen point is **not equivalent to verifying the spatial composition of an entire shower and whole retained vanity**.

| Probe, model XYZ m; target; lens | Wet/vanity coverage result | Inference |
| --- | --- | --- |
| **Seed original**: eye `(-12.45,24.65,6.68)`; target `(-13.25,23.88,6.45)`; **15mm** | All five sampled points lie in approximate frustum, but **every first ray hit is `W1529 Linen \| N845 \| Right sheer`**, an unrelated physical model object | **NO-GO** for unobstructed two-zone view |
| **East doorway**: eye `(-12.36,24.72,6.70)`; target `(-13.30,23.91,6.46)`; **14mm** | Same `W1529 Linen \| N845 \| Right sheer` obstruction across all sampled rays | **NO-GO** |
| **Central doorway**: eye `(-12.62,24.70,6.71)`; target `(-13.35,23.91,6.47)`; **14mm** | Same unrelated sheer obstruction across all sampled rays | **NO-GO** |
| **Southeast**: eye `(-12.38,24.50,6.73)`; target `(-13.24,23.90,6.46)`; **14mm** | Wet back and vanity front/faucet test points are in approximate frustum. Wet-back ray intersects the original shower mesh before ending at target; wet-west fixture ray first hits `Casework_Casework_11_Casework_11`; wet-east point is **outside frustum**. Vanity-faucet-wall ray first meets the retained faucet, while vanity-front chosen point has no early geometric hit. | **PARTIAL GEOMETRIC CANDIDATE ONLY**; actual amount of shower wall, glass and wood cabinet visible together cannot be established from these rays. Additional visibility/occlusion and near-camera placement checks are necessary before any new view is considered proven. |

**Conclusion:** Existing r02 shower view shows predominantly wet enclosure, original r02 vanity view shows predominantly retained white basin/wood. The southeast seed may be a useful future **controlled look-at hypothesis**, but is **not certified as an unobstructed context camera**. Three seeds are clearly blocked by an unrelated sheer object; no authority exists to hide or remove it. Even the fourth is partially obstructed and does not include every wet wall. Mark **WHOLE-ROOM WET/DRY CONTINUITY VISUAL PROOF = INCONCLUSIVE / HOLD**, not PASS.

## Precise GO/NO-GO gate for prime

**GO:** immutable-source geometry/slot/scene/camera **read-only preflight complete**, 5059/5068 partition explained, independent face user masks confirmed, and failure/retry versioning is auditable. These facts are sufficient to specify a **future conditional** three-state flat color-mass study on **exactly six wet triangles** (current Tones Emerald / R04 Sage / R04 Capri), with all non-wet materials preserved, **if prime separately approves** the exact versioned creation/render recipe.

**NO-GO / HOLD:** no candidate exists; product supplier lot, true factory face pack, pigment calibration, wet-wall assembly and point-drain-pan construction are unresolved. A single camera showing the whole shower portal **and** wood vanity is **not verified**. No independent after-image/photoreal/per-tier score, approval, construction authorization or owner release exists. Prime must explicitly choose whether the limited two-existing-view diagnostic is still useful, or whether to seek separately authorized additional camera-only geometry study; this inspection alone never authorizes either render.

**Source evidence:** original failed receipt/log; frozen North r01 source and source-hash receipt; `North-native-baseline.json` exact-name/49-camera inventory; original `camera-parity-manifest.json`; versioned successful `DIAG01_NATIVE_PREFLIGHT_R02.json` with per-target frustum and hit stacks. No inferred rendering or future callback is represented as completed work.
