# North Bath 2/3 — setout inputs and interfaces

**R03A update • 22 November 2026 • design calculation record, not fabrication drawings**

This replaces the nominal 14/24-inch North Bath 3 course hypothesis. Read R03A_MEASURED_ADDENDUM.md and CAPRI_SET_OUT_R03A.json first for the newly measured niche/liner/vanity planes, N2-A scope amendment and conditional actual-body Capri layout. Available source records establish fixture positions, sampled planes and some bounding boxes. They do not establish every finished tile face, niche return, mirror edge, substrate section or supplied tile body. No complete cut schedule is issued without those inputs.

## Evidence and coordinate convention

Corrected native source: North saved r01 SHA-256 76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d. Current fixture records: native/delivery/verification/North-final-r01-spatial.json. Static bounds: native/review_r01/North-review-data.json, all under /3d-model-workflow/output/wieland_bathroom_continuation_20261122/. Fresh layered material evidence: ../visualization/NATIVE_SURFACE_LAYERS.md.

Coordinates are world metres, Z vertical. Numbers below are computed model evidence, not field-survey precision. Fixture bounding boxes include projections such as handles and hoses; they do not identify every wall penetration. The companion setout_inputs_r03.json preserves the exact numeric source values and calculations for review.

## Product bodies and joints

| Proposed surface | Published format | Body available for calculation | Joint design input | Numeric pitch status |
|---|---|---|---|---|
| N2-A Cordova back/recess/low return | 24 x 48 nominal, 9.5 mm / 3/8-inch nominal gauge | Actual work size not found in inspected official sources | 3.175 mm | HOLD body-plus-joint values; no assumed 609.6/1219.2 mm bodies |
| N2-A Cozy Chalk controls/vanity plane | 60 x 120 / 24 x 48 nominal, 9.5 mm, 05216 versus 05216A | Actual supplied body unknown | 3 mm study; catalog suggests 2 mm | HOLD |
| N2-B Cozy Dove; N3-A Cozy Sage | Same nominal size/gauge, 05218/A and 05222/A | Actual supplied body unknown; factory sheet publishes tolerance only | 3 mm study | HOLD |
| N3-B Capri Oyster 101487718 | 24 x 48 nominal, listed actual 23.58 x 47.28 in, 8 mm | 598.932 x1200.912 mm from exact retailer dimensions, subject to lot check | 3.175 mm | Short course pitch 602.107 mm; long pitch 1204.087 mm |
| Retained Cortar Clay/Grey floor | 12 x 24 nominal | Official catalog298 x 598 x9 mm | Catalog minimum 2 mm; existing grout still to verify | Reference300 x600 mm; saved native shader304.8 x609.6 mm remains a disclosed discrepancy |

A listed body is distinct from caliber tolerance, joint and perimeter sealant. Exact mortar/backer/edge assemblies are not selected by this table.

## Setting-out calculation once faces are verified

1. Establish each **actual finished face polygon**, including clipping at tub, low-wall top, glazing, niche, ceiling, casing, baseboard and cabinets. Keep waterproofing and finished-face boundaries distinct. A shader-mask rectangle is not a cladding face.
2. Establish permitted perimeter movement-joint widths from the coordinated assembly. Define usable face width W and usable height H after those perimeter margins.
3. For a face using two balanced cuts from horizontal stock, c = (W - j) / 2. Check each cut against the actual long body dimension and edge treatment. Do not presume 30-inch pieces from a 60-inch object box.
4. For two end cuts b/t with n full intermediate courses of body height h, H = b + n*h + t + (n+1)*j. Joint centerlines are z0 + b + j/2 + k*(h+j), for k=0..n.
5. Test course centerlines and cut edges against the actual niche sill/head, escutcheon extents, fixing holes, glazing and retained mirror/counter/rail edges. Favor readable balanced cuts, but do not move a fixture or recess to force a preferred grid.
6. Record the chosen origin, each body cut, actual joint width, corner sealant/profile and source face assignment. Return unresolved conflicts for design review; a hidden joint behind an escutcheon is not automatically an approved waterproofing detail.

The physical pattern must use real manufacturer face dimensions and permitted orientations. A multi-tile marketing image cannot be stretched across one module, and rotating one recognizable face is not a complete variation library.

## Bath 2 — recorded limits and controls

| Source item | Recorded world bounds or point | Implication |
|---|---|---|
| Planning box | X [-13.862,-12.294], Y [20.188,22.422], Z [5.283,8.103] | Scene locator only |
| Native tub | X [-13.8177,-12.2935], Y [21.6086,22.4220], Z [5.2832,5.7787] | Approx60 x32 x19.5 in; scheduled59 x29.5 Duravit differs |
| Physical niche | Copper/Sandstone assignments share IFC wall 12459747 | R03A establishes back/sill/head: source height 457.200 mm, depth 88.900 mm. Exact visible ends, overlap and section/fall remain open |
| Controls wall | IFC wall 12459687; sampled X=-12.293704986, normal -X | Keep proposed tile on actual local wet face; do not treat the paint shader as a wet assembly |
| Partial wall | IFC wall 15501471; X [-13.8876,-13.7161], Y [21.5771,22.4217], Z [5.2832,6.5024] | Existing48-inch-high limit must stay |
| Ecostat15757001 | Host wall 15501471; mountZ6.502200127; boundsZ6.427199841–6.577199459 | Trim top exceeds recorded wall cap by about 74.8 mm. Verify actual supporting mesh/cap before edge design |
| Diverter04232000 | Mount[-12.293700218,22.016799927,6.375199795] | Preserve; whole assemblyZ6.332199097–6.418199539 |
| Arm, generic9-inch Chrome | Mount[-12.293700218,22.013999939,7.315000057] | Preserve; exact manufacturer identity remains open |
| Handshower04790000 | Mount[-12.294341087,22.296201706,6.578400135] | Whole assemblyZ6.180602551–7.209000111 is not a wall-hole schedule |
| Tub filler72411001 | Mount[-12.293700218,22.015270233,5.867199898] | Preserve native fixture; live product/mounting reconciliation remains baseline scope |
| Vanity/counter object | X [-12.6366,-12.1794], Y [20.1880,20.7961], Z [5.6919,6.1976] | Not the backing-wall dimensions; retain actual cabinet/basin and verify tile section behind them |

**Niche layout rule:** same selected wet material on every reveal. Choose course origin only after the measured sill/head and opening are available; retain real joint spacing, drainage direction and protected exposed edges. Do not infer niche dimensions from a camera crop.

**Dry-plane rule:** the actual controls/vanity plane is now identified. N2-A carries Chalk across that complete bounded plane; Cordova meets it at the actual back corner. Confirm all room, ceiling, casing, baseboard and fixture boundaries before assigning the finish mask. A collinear WC/accessory wall must be reviewed as a complete composition; no arbitrary cabinet-width tile rectangle.

## Bath 3 — recorded west-wall fixture envelopes

The wide shower back face spans X; the fixture face is the west liner at sampled X=-13.754189491, normal +X. Use Y along that face and Z vertically. The pan sample below the valve/arm is Z5.308599949. The object's60 x34-inch box does not prove the visible liner clear widths.

| Fixture | Y extent, world metres | Z extent above that fixture's sampled floor/pan | Design consequence |
|---|---|---|---|
| Roccesco valve/leverT755110-BNXLHP +HL75110-BNX | 22.890751–23.081249 | 1098.350–1288.850 mm; center1193.600 mm above pan | Avoid an unnecessary visible course intersection through the plate; actual bore/gasket detail still required |
| Levoir slidebar/handshower/hose88798-BNX | 22.664499–22.763159 | 795.910–1821.644 mm | Whole assembly envelope, not fixing-hole bounds; do not reserve the entire hose zone as a no-joint band |
| Arm/escutcheonRP71648BNX | 22.955000–23.017000 | 2020.722–2094.400 mm; mount2063.400 mm above pan | Check the actual wall bore/escutcheon against joints |
| Raincan81392-BNX-2.5 | 22.833601–23.138399 | 2002.900–2047.400 mm | Free projection below arm, not a second wall penetration |
| Dry square rail41767340 | 23.601997–24.257996 | 1507.800–1539.800 mm above sampled room floor | Exact backing plane and mounts fixed |
| Dry twin41787340 | 24.086500–24.133501 | 1406.200–1438.200 mm above room floor | Same west dry wall; protrusion is not spare tile clearance |
| Opposite spare41756340 | 23.631701–23.662699 | 1457.000–1559.000 mm above room floor | Separate east wall 14358111, normal -X; do not assign it to the vanity plane |

The shower assembly object bounds are X [-13.7669,-12.2429], Y [22.5423,23.4059], Z [5.2832,8.1026]. A sample pan point and a drain bounding box do not define perimeter elevations or waterproofing falls. Drain BT062415-BNX remains at approximately[-13.005000114,22.986799240,5.308599949], with its actual4-inch square bounding footprint preserved.

No new Bath 3 niche is verified. The scheduled allowance remains a source question.

## Bath 3 — dry-wall bounding clearance, source continuation now verified

The corrected rail and twin sample wall 16437951 at X=-13.766904831. Vanity faucet650110LF-BNX backmost bounding X=-13.753397942, nearY24.508. Fresh R03A source polygons confirm that plane at the faucet's Y/Z location:

- Source plane-to-box gap = 13.506889 mm; this is not operating or installation clearance.
- Cozy nominal9.5 mm body would leave only about4.007 mm before adhesive, tolerance, handle operation or installation clearance.
- Capri nominal8 mm body would leave about5.507 mm before those same allowances.

This is **not a verified collision or clearance pass**: the source backing plane is now established, but faucet profile/handle sweep, actual assembly and field dimensions are not measured. It does show why adding a zero-thickness material to white paint is insufficient construction evidence. The wall-mounted accessory backs already sit at the existing wall plane.

The vanity/counter object's back is approximatelyX=-13.7669 and overall bounds are X [-13.7669,-13.3097], Y [24.2187,24.7965], Z [5.2324,6.1474]. Its box is not a countertop cut profile. The basin and faucet must be retained.

**Section goal for review:** preserve the approved visible fixture positions and current finished-face plane where possible through a coordinated substrate/finish section. This is an unresolved design detail, not proof that recessing a substrate is permitted or possible. Do not shift fixtures, cut cabinetry, recess mirrors or thicken walls without separate authorization.

## Integrator inputs requested before numeric cut schedules

| Missing input | Required evidence | Why it matters |
|---|---|---|
| Bath 2 full niche and reveal geometry | Evaluated face vertices/planes, opening polygon, sill/head and depth; source-object attribution | Governs body cuts, returns, corner joints and drainage |
| Bath 2 low wall/trim support | Actual cap is measured; verify fixture backing at the plate perimeter | Actual cap confirms the 74.8 mm source trim projection; supporting section remains unresolved |
| Both complete dry backing planes | Plane/normal, real bounded polygon, glazing/casing/baseboard/mirror/counter edges | Establishes actual finish stops and quantities |
| Bath 3 liners | R03A closes existing tile-face polygons/dimensions; confirm actual finish margins, corner/profile and pan/base junction | Source dimensions support a conditional layout, not assembly or field acceptance |
| Both tile-to-fixture sections | Body, mortar/backer/waterproofing and retained mount/handle/trim clearance | Prevents impossible zero-thickness finishes |
| Cozy/Cordova supplied work size | Current exact order code, lot/caliber, face dimensions and installation joint | Enables real body-plus-joint courses |
| Genuine manufacturer face sets | Individual clean faces, dimensions, permitted rotations and color/profile sample | Enables authentic non-repeating native material |
| Bath 3 pan system | Product, drain/flange, actual perimeter levels, cut/fall plan and setting assembly | Needed for any technical pan acceptance |

No required input is marked passed solely because this document gives a formula. R03 critique can assess the revised composition; fabrication and full-room technical release remain held.
