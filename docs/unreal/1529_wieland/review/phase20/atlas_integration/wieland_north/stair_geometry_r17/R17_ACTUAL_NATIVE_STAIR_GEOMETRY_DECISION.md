# North first and second stair — R17 actual native receipt investigation

**Disposition: HOLD physical route change.** The R16 native capsule data strongly suggests most contacts are riser/nosing interference with the lower 13–33 cm of the modelled lower leg, but does **not** establish that these are harmless or that a new route XYZ is safe. Native camera view rays independently confirm severe close solid-wall occlusion, especially on second stair **3574–3664**. No candidate coordinate mutation is technically defensible until the target native traces isolate riser masking and connected lateral passage.

## Exact native receipt audited

- Source: `stair_geometry_r16/R16_NORTH_NATIVE_STAIR_RAY_BODY_RESULT.json`, SHA256 `a13a1b11c09c9f087a2b668d536ad0db92eb2d3f88e38f9e91cbc564ebe2dcad`, read-only native editor map `/Game/Wieland1529/L_Site_M4`.
- SHA-checked source R14 `8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d`, 6,714 frames, unchanged R15 XYZ, and planner `2421f9e61ecc7d3c9233bec934544f4b2e19fb6bf1973b6dcad29a43d88b0877`.
- Independent offline decomposition: `R17_NATIVE_RECEIPT_DECOMPOSITION.json` from `r17_analyze_native_receipt.py`. All 348 actual first-hit capsule records retain frame, exact source eye XYZ, impact XYZ, normal, initial-overlap flag, actor, and height above modelled walking foot.

## Native capsule hits: what they prove

R16 swept a vertical 19 cm radius / 81 cm half-height capsule, center **66 cm below** eye, so the capsule bottom is **13 cm above the inferred foot** (eye minus 160 cm), with top 15 cm above eye. The radius is included in the capsule's physical extent. A riser 13–33 cm above the modeled foot can intersect the rounded capsule bottom or lower leg even where a camera eye itself is free.

| Flight | Native adjacent-frame body sweeps | First-hit obstacles | Contact-height evidence |
| --- | ---: | --- | --- |
| Basement → first, frames 980–1469 | **227/489** contacts | **211** Riser_17; **11** Riser_38; **5** Partition Wall__114 | Riser_17 **12.85–31.38 cm** above foot, median **21.67 cm**; Riser_38 **17.32–32.82 cm**, median **25.49 cm**. Wall__114 **17.32–21.00 cm**, median **18.76 cm** |
| First → second, frames 3184–3715 | **121/531** contacts | **82** Riser_11; **33** Riser_12; **4** Riser_32; **2** Riser_33 | All risers **12.73–32.52 cm** above foot. Riser_11 median **20.40 cm**; Riser_12 median **17.25 cm** |

Across both flights, **zero impact points exceed 40 cm above the local foot** among the *reported first hits*. All **211 Riser_17**, **82 Riser_11** and **33 Riser_12** hits report `initial_overlap=true`; all 11 Riser_38, 4 Riser_32 and 2 Riser_33 hits report an entry rather than initial overlap. The five wall hits occur consecutively at **1075–1079**, four initial overlaps and one entering contact, all at ankle/lower shin elevation. The wall hits are separate from riser classifications and cannot be waived as a tread mesh by name.

This is **evidence for low-level contact dominance**, *not* proof of no torso collision. The R16 code uses `capsule_trace_multi` but retains only the **first non-passable contact** at each swept step, so a close riser can mask a wall, slatted partition or soffit collision elsewhere on the capsule. An impact normal with a large horizontal component is consistent with a vertical riser or wall face; it does not alone establish harmlessness. Raising the capsule bottom as a diagnostic will clarify this ambiguity, but such a result must not be treated as permission to remove lower-leg volume for a visitor path.

## Native camera wall/soffit evidence remains

R16 sampled source/R15 center rays to 300 cm at 55 first-stair and 62 second-stair stations. The first-stair R14 center had **0** first opaque hits under 120 cm versus R15 **14**. The R15 changes made first-stair near-obstruction worse; the main near hits at approximately **1090–1164** name `Walls_Basic_Wall_Interior_-_8__CMU_with_Furring_wall__both_sides__7` or `__6`. Rotation alone has already failed visually.

For second stair, R14 center had **13** and R15 **15** near-opaque hits. Both view directions repeatedly strike `Walls_Basic_Wall_Interior_-_8__CMU_with_Furring_wall_5` around **3574–3664**, including frame **3588** (~106 cm first hit) and frame **3652** (~66 cm first hit). This provides native actor identity for a major camera visibility obstruction. The rendered dark slat facade may correspond to this close wall region, but the actor-to-visible-material identity is not established solely by the trace. A wider FOV may show more of the adjacent tread, but cannot remove a solid wall from the sightline.

All 21 R16 critical-station vertical upward traces (eye to eye+80 cm) produced no first opaque obstruction. This is only a **limited upper-eye clearance test**, not full body/headroom certification. At seven critical stations the first downward tread support gate failed: first stair **980, 1009, 1440, 1469**; second stair **3184, 3375, 3715**. A source path point can be supported by the historical 20 cm grid while the targeted native downward trace fails; the native gap must control the new route acceptance.

## Lateral offset screening

R16 evaluated **-35, -20, 0, +20, +35 cm** perpendicular to the local route tangent at each of 11 first-stair and 10 second-stair critical stations. The screen required (a) a short static 19 cm-radius body trace free of collision, (b) actual native downward support within 12 cm / upward normal z ≥0.60, and (c) no eye-up 80 cm obstruction. Every offset passed the eye-up check, but **no single offset cleared body and support at all stations**:

| Offset from source centerline | First stair all-three pass | Second stair all-three pass |
| --- | ---: | ---: |
| -35 cm | 1/11 | 2/10 |
| -20 cm | 3/11 | 5/10 |
| 0 cm | 3/11 | 6/10 |
| +20 cm | 3/11 | 5/10 |
| +35 cm | 1/11 | 1/10 |

At first stair frame **1061**, offsets **-35 through +20** all hit Riser_17; the +35 offset hits **Partition Wall__51**. At frame **1112**, offsets **-35 through +20** hit risers and +35 again strikes the partition. This makes a broad shift away from the stair visually tempting but physically unsupported.

At second stair frame **3588**, offsets **-35 through +20** hit Riser_32 or Riser_11; **+35 cm** hits `Walls_Basic_Wall_Interior_-_8__CMU_with_Furring_wall__both_sides__4`, and +20/+35 also fail downward support. The -20 cm offset is a possible *screening direction* at several second-stair stations, but fails on **3184, 3375, 3450, 3588, 3715** and therefore is not a route. The untouched centerline has 6/10 good stations compared with 5/10 at -20; route preservation currently has stronger native support.

The lateral trials were isolated **0.5 cm capsule sweeps at static offsets**. They did not test an approach/return connection at continuously varied lateral XYZ, so even a passing individual station could not certify a usable path.

## Smallest precise next native probe for prime

Execute **`R17_PRIME_NATIVE_LOW_RISER_DISAMBIGUATION_READ_ONLY.py`** *only after the editor is idle and L_Site_M4 is loaded*. It refuses to overwrite the receipt, validates R14 SHA and native R16 provenance, and writes a single new `R17_PRIME_NATIVE_LOW_RISER_DISAMBIGUATION_RESULT.json` with no UE scene/file mutation.

Native samples are **every 2 frames**, plus special frames in the following five *short* windows: **1072–1082** (first stair wall1075–1079), **1106–1118** (first riser and view around1112), **3252–3274** (second lower riser), **3578–3604** (second stair near opaque wall/low riser at3588) and **3646–3666** (second upper riser/view at3652). For each sample it compares the same 19 cm radius, eye-top+15 cm capsule with bottoms at **foot+13, +35 and +50 cm**, and separately repeats each with **all native Riser_* actors excluded from just the trace ignore array**, exposing any sidewall or structural first hit masked by a riser. It also repeats native down-support at only the selected critical stations, with -20/0/+20 cm lateral offsets.

**Interpretation and decision:**

1. If a named riser overlap disappears as bottom increases from +13 to +35/+50, with **no remaining wall hit in the riser-excluded trace**, classify it as *lower-body/riser contact isolated* (not as passable). Retain the original route unless a physically supported alternative is independently established.
2. If a wall or soffit hit persists with risers excluded, especially in **1075–1079** or **3588–3652**, treat it as *physical obstacle requiring a verified spatial change or a different filming beat*. Narrow the next targeted native clearance to that actor, height band and frame range. Do not move XYZ solely because a center ray hits a wall 66–106 cm ahead: that is a visibility problem, not proof of a capsule intersection.
3. If any source/lateral station lacks confirmed tread support or any prospective offset requires untested joining movement, **HOLD** new XYZ. Only after a fixed source coordinate with a measured lateral change clears continuous capsule sweeps, floor/step support and overhead/head checks may the prime build the smallest copy-only R18 route and short native image proof.

No Unreal editor calls, source modifications, active route changes or renderer operations were made in R17.

## R17 executed-native addendum — 2026-11-16 04:04 CST

**New receipt inspected:** `R17_PRIME_NATIVE_LOW_RISER_DISAMBIGUATION_RESULT.json`, SHA256 `4446cb6ac75ee99631f7139c2a058c4233376b59572656d69125b619f27e2d16`, 83,484 bytes. Prime executed the read-only script successfully in `/Game/Wieland1529/L_Site_M4`. It verified original R14 SHA `8de00e84...`, R16 SHA `a13a1b11...`; ignored exactly 41 riser actors for the secondary diagnostic. Zero UE actors changed, zero packages saved, zero frames rendered.

### Conclusive separation of low-body contacts

| R17 native cluster | Sweeps | Original capsule foot+13 cm | Bottom foot+35 cm | Bottom foot+50 cm | Foot+13 excluding risers |
| --- | ---: | ---: | ---: | ---: | ---: |
| First flight Wall__114, frames 1072–1082 | 9 | **5** | 0 | 0 | **5** |
| First flight riser near 1112, frames 1106–1118 | 7 | **7** | 0 | 0 | 0 |
| Second flight lower riser, frames 3252–3274 | 13 | **13** | 0 | 0 | 0 |
| Second flight dark-slat/riser, frames 3578–3604 | 14 | **14** | 0 | 0 | 0 |
| Second flight upper-riser/wall-view, frames 3646–3666 | 11 | **8** | 0 | 0 | 0 |

The **five actual wall contacts** are exclusively frames **1075–1079**. All have the same native contact coordinate **(-868.53, -1920.00, -65.34) cm**, actor `Walls_Basic_Wall_C1010_Interior_Partition__3-1_2__Stud_W__2_GYP__114`, which the prior scene snapshot separately identifies as visible StaticMeshActor_1547 in `L_W1529_NorthTriplex` (actor origin approximately **(-862.500, -1847.831, -152.400) cm**, yaw 90°). The five contacts have:

| Source frame | Eye XYZ (cm) | Impact normal XYZ | Impact above modeled foot | Entry / initial overlap |
| ---: | --- | --- | ---: | --- |
| 1075 | (-884.56, -1920.00, 72.99) | (-1.000, 0, 0) | 21.00 cm | Entering, 0.455 cm sweep |
| 1076 | (-883.35, -1920.00, 74.32) | (-0.786, 0, 0.619) | 19.78 cm | Initial overlap |
| 1077 | (-882.32, -1920.00, 75.44) | (-0.733, 0, 0.680) | 18.76 cm | Initial overlap |
| 1078 | (-881.49, -1920.00, 76.36) | (-0.687, 0, 0.727) | 17.94 cm | Initial overlap |
| 1079 | (-880.84, -1920.00, 77.08) | (-0.649, 0, 0.761) | 17.32 cm | Initial overlap |

The constant impact coordinate and increasing upward normal are consistent with the capsule's **rounded lower end passing close to a solid partition boundary**. They do not establish that the modelled wall is passable or that the lower leg can be omitted. Native full-height capsule and riser-excluded capsule both show **five wall contacts** at foot+13. At foot+35 and foot+50 the full-height test is clear for all nine samples in that cluster, proving **low-body localization at these sampled positions**. Native traces found no additional torso wall hit *at the tested stations*, but the route remains physically on HOLD at foot+13.

### Measured local tread support for the proposed micro-correction zone

The new R17 receipt tested floor support at **f1075** (eye -884.56,-1920,72.99 cm) and **f1077** (eye -882.32,-1920,75.44 cm) for lateral Y offsets **-20, 0, +20 cm**. **All six** downward native traces hit a stair tread horizontal surface at **Z=-81.88 cm** with upward normal **(0,0,1)**. Foot heights were -87.01 and -84.56 cm, respectively, giving surface-minus-foot offsets of **+5.13 cm and +2.68 cm**, inside the prior 12 cm tolerance. The frame1075 support actor was `Riser_38`, and frame1077 `Riser_17`, from the native actor naming; the hit normals demonstrate horizontal walking support at the six station points. This provides real local footing evidence **only at those two X stations**; no tread-support clearance exists yet for the intervening f1076/1078/1079 lateral points, ramp-in/ramp-out transitions, or for the same offsets against Wall__114.

There is **no verified smallest changed XYZ**: the current R17 lateral checks measured floor support only and did not perform capsule clearance against Wall__114 at any shifted candidate position. A ±20 cm Y move could preserve a tread surface yet remain completely blocked by the wall (its measured impact Y is -1920); similarly a small negative X move is geometrically plausible but does not prove passage past the fixed wall corner. It would be erroneous to infer clearance from the wall contact's fixed X alone without the wall collision hull. This also does not resolve separate first-flight camera view obstruction and second-flight dark-slat wall sightlines.

### Precise minimal remaining native step (no source model changes)

Prepared `R17_WALL114_LOCAL_XY_NATIVE_PROOF_READ_ONLY.py` as a **prime-only** read-only test, syntax-checked but **not executed** by this worker. It SHA-gates the executed R16 and R17 receipts plus R14 and the exact planner, checks the same Wall__114 identity, and writes an exclusive receipt `R17_WALL114_LOCAL_XY_NATIVE_PROOF_RESULT.json`. Its first stage tests **24 small offsets** (DX=-20,-15,-10,-5,0 cm; DY=-20,-10,0,+10,+20 cm; original 0/0 omitted) at **each frame 1075–1079**. Every offset receives native 19 cm radius, full-body stationary collision and a second riser-excluded collision; downward floor first-hit/normal/±12 cm support; and upward eye+80 cm clearance. The code does not assume the wall is a narrow plane or that a positive/negative shift works.

Only the **three smallest** offsets passing the riser-excluded wall/body and tread-support static gates are then evaluated with a smoothstep **1060→1075 hold→1079→1094** in-memory displacement. The connected test traces every adjacent-frame **1060–1095** capsule sweep with and without riser actors and checks native downward support at every frame and midpoint. It reports original and shifted XYZ for each sample and whether any native non-riser obstruction or insufficient tread appears. It does **not** replace the 6,714-frame route, save a UE asset, or certify a complete owner-facing film.

**Acceptance gate:** A candidate is *only eligible for further review* if all 5 static contact frames and the complete blended window have zero non-riser capsule collisions, verified tread support and no short overhead hit. To establish actual 19 cm full-body clearance, **all original riser contacts must also clear** without waiving risers; if they do not, record the lower-leg riser conflict as unresolved. The geometry must still tie back to the owner route's original stair centerline and pass exact turn/step/visual acceptance. Until all of those gates pass, retain **HOLD**, do not alter route XYZ or actor geometry.

**Updated R17 final disposition:** The executed native probe localized all five Wall__114 first-flight hits to the modeled lower leg; its secondary riser-mask test confirms the wall itself is physically hit. Native horizontal tread support at two critical X stations is positive for three Y positions each. These findings **do not demonstrate a connected safe offset or justify editing the camera route**. Prime's next smallest useful operation is the single bounded Wall__114 native XY probe above, not a wide second stair rebuild.

## R18 reconciliation of subsequently executed Wall114 XY native receipt — 2026-11-16

**Executed source:** `stair_geometry_r17/R17_WALL114_LOCAL_XY_NATIVE_PROOF_RESULT.json`, SHA256 `077a54b30c825af650ea541cbf8581844a7cb5e09c7fa5453cd1c9b695723a9a`. The prime ran the 24-offset read-only native XY screen. **Zero** variants passed the combined static body/tread gate; therefore **zero connected variants** were actually attempted by R17. Read `stair_geometry_r18/R18_R17_WALL114_NATIVE_FAILURE_AUDIT.json` for every candidate/frame, actor, surface height, normal, collision and failure reason. This supersedes the prospective native XY-probe instructions above.

**Why support failed:** With source camera XYZ unchanged, native downward rays report the local **upper horizontal surface** at **Z=-81.88 cm**. At DX **-20/-15/-10 cm**, native full 19 cm body and riser-excluded capsule tests clear all five frames 1075–1079, but the downward ray hits a second **horizontal** surface at **Z=-103.69 cm**, **21.81 cm lower**. Relative to source modeled foot Z, the measured residuals are **-16.68, -18.01, -19.13, -20.05 and -20.77 cm**. All 75 such downward hits have **normal z=+1** but none satisfies the **±12 cm** source-foot support gate. The actor name `Runs_...Riser_38/17` does not mean that the actual hit is a vertical riser face; the normal and impact location establish the returned horizontal lower surface.

DX **-5 cm** clears all five body screens but suffers the same lower-surface hit for the first three frames. Its best case (DY=-20 cm) additionally hits a sloped edge at f1078 with **normal z=0.24**, below the 0.60 upward-surface gate, and only f1079 passes both surface elevation and normal. All four DX **0 cm** candidates (DY ±10/±20; 0/0 was deliberately omitted) show **5/5 valid upper tread supports** (Z=-81.88 cm; surface minus foot **+5.13→+1.04 cm**) but **0/5 full-body and 0/5 riser-excluded body clearance** because Wall114 remains in the way. A Y-only move of up to 20 cm does not remove the collision. The native Wall114 bounds center at this live test was **(-862.50,-1965.70,-32.42) cm**, extents **(6.03,117.87,119.98) cm**; this is the native actor bounding-box center, distinct from any stored transform pivot.

**Smallest source-grounded physical hypothesis, still HOLD:** Preserve original **X/Y exactly** and test a localized camera-eye **Z increase** to match the native upper surface. Original f1075 eye = **(-884.56,-1920.00,72.99) cm**, upper tread Z=-81.88 cm; eye offset defined by source is 160 cm; predicted upper-tread-aligned eye = **(-884.56,-1920.00,78.12) cm**, a peak **+5.13 cm**. At f1076–1079 the same target Z=78.12 cm requires **+3.80,+2.68,+1.76,+1.04 cm**. The offset eases in from f1068 and out by f1082, maximum planned sample-step **2.927 cm/frame**; original camera-eye rotation and all other frames/source files remain unchanged. These are exact measurable **in-memory probe XYZ**, not an accepted source route or a new camera sequence. A Z lift does not by itself guarantee separation from Wall114 or prevent riser/step intersection.

The reproducible files are under `stair_geometry_r18/`: `r18_offline_audit_r17_wall114.py` (executed), `R18_R17_WALL114_NATIVE_FAILURE_AUDIT.json` (24-candidate native evidence), `r18_build_wall114_z_probe_input.py` (executed), `R18_WALL114_SINGLE_Z_PROBE_INPUT_HOLD.json` (17 preserved-XY frame poses, SHA256 `b9dcd2437baadd54de6a68f1ea5ffbf16d936e557c2540ac0de033c1969ebd27`), and `R18_PRIME_NATIVE_WALL114_SINGLE_Z_READ_ONLY.py` (syntax-verified, **NOT executed**). The single native R18 probe compares the original and same-XY Z-adjusted full 19 cm radius body sweeps **f1067→1083**, verifies real downward support and normal at every start/mid/end and 80 cm eye-up rays, and reports wall/riser contact, body clearance and step speed. It writes an exclusive `R18_WALL114_SINGLE_Z_NATIVE_RESULT.json`. No Unreal calls have been made by worker-11.

**Final R18 disposition:** **HOLD**, pending the one bounded native Z-only probe. A local pass would demonstrate only this 16-sweep patch; it would not prove a continuous full-body route across both stairs, the earlier 227/121 capsule hits, usable camera sightlines or release of either walkthrough. If any low-body Wall114/riser hit, unsupported foot, non-upward normal, headroom ray or motion bound remains, retain HOLD. No original R14/R15 route, native editor or live renderer changes are authorized by this evidence.
