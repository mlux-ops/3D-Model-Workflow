# Phase20 R17 bath station and aim review — HOLD

**Decision: no alternate source-room camera station is approved.** Existing R16 native floor and capsule receipts support several original owner-route point coordinates, but no new screenshot proves a wide vanity, mirror, and shower composition. The North route also contains a real door/body obstruction. No R14/R15 route or Unreal scene was changed. The three new 1920×1080/FOV84 screenshot filenames were confirmed on disk. Their substantive appearance is taken from the prime's reported actual views; independent image open returned a viewer transport error.

## Source input and visual failure

- North original R14 SHA-256: `8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d`. At original owner point **169 = (-1284,-2432,688) cm**, reported native image `R16_NORTH_BATH_R14_POINT169_SOURCE_VANITY_AIM_FOV84.png` yaw -164.90°, pitch +5.35° shows mainly wall/sconce. The same point, pitch -26° in `R16_NORTH_BATH_POINT169_REAIM_DOWN26_FOV84.png`, shows mostly wall and basin corner. Neither is an acceptable room composition.
- South original R14 SHA-256: `19058e66512a1bd11992ac7d85ff3075e34aa420bf65f3392d33f5961e50e85c`. At owner point **20 = (-261,-2383,1013) cm**, `R16_SOUTH_BATH_STATION20_SOURCE_SINK_AIM_FOV84.png` yaw -32.54°, pitch -6.60° shows window and blank wall corner; no composed vanity.
- Native R16 receipt: `review/phase20/atlas_integration/bath_camera_geometry_r16/R16_BATH_NATIVE_STATION_FLOOR_LOS_CAPSULE_RECEIPT.json` (read-only, scene `/Game/Wieland1529/L_Site_M4`). Historic R08 eye rays were misleading as composition evidence: both labeled **above-sink** look targets fall roughly **78–83 cm above the actual native lavatory meshes**.

## Critical correction: real fixture geometry vs historical aim

| Bath | Exact source fixture actor | Native fixture world AABB z (cm) | Historical above-sink target z | Corrected *bounded target hypothesis*, NOT a proven surface impact |
|---|---|---|---|---|
| South 3F | `L_W1529_SouthPenthouse.StaticMeshActor_1758` | **904.40–920.44**; actor origin [-155.27,-2450.45,919.48] | **998.48** (78.04 cm above AABB top) | [-155.27,-2450.45,920.44], top-of-AABB screen only |
| North 2F | `L_W1529_NorthTriplex.StaticMeshActor_110` | **595.05–612.19**; actor origin [-1353.51,-2450.76,614.74] | **694.74** (82.55 cm above AABB top) | [-1353.51,-2450.76,612.19], top-of-AABB screen only |

These are world **bounds**, not confirmed exposed surface positions or sink-bowl camera targets. A ray ending at this AABB top must show a genuine actor mesh hit within tolerance before a shot can be considered source-grounded. The North mirror has no verified source actor; South sconces/mirror/shower are unverified and may not be claimed visible. The North two real sconces `StaticMeshActor_1394` and shower `StaticMeshActor_1356` are present, but the shower could be seen only as glass.

## Smallest physically screened alternate original stations

| Bath | Station candidate (source R14 owner index) | Exact eye XYZ, cm | Native R16 floor / static capsule / adjacent sweeps | Aim at actual fixture AABB top | Decision |
|---|---|---|---|---|---|
| North 2F | **168**, 14.32 cm from failed 169 | **[-1271,-2438,688]** | Floor **PASS** (+0.32 cm), static body **PASS**; 167→168 and 168→169 sweeps have no capsule hit | yaw **-171.21°**, pitch **-42.24°**, FOV84, horizontal range ~83.49 cm | **HOLD visual + full route**, smallest useful test among clear neighboring original stations |
| South 3F | **19**, 22.09 cm from failed 20 | **[-263,-2361,1013]** | Floor **PASS** (+0.44 cm), static body **PASS**, 18→19 and 19→20 sweeps **PASS** | yaw **-39.70°**, pitch **-33.47°**, FOV84 | **HOLD visual**; likely too similar to original view |
| South 3F | **18**, 48.04 cm from failed 20 | **[-263,-2335,1013]** | Floor **PASS** (+0.44 cm), static body **PASS**, 17→18 and 18→19 sweeps **PASS**; direct anchor20→18 capsule **PASS** | yaw **-46.98°**, pitch **-30.38°**, FOV84 | **HOLD**; first meaningful view-change test within original owner points |
| North 2F | **167**, 27.29 cm from failed 169 | **[-1257,-2436,688]** | Floor **PASS** (+0.32 cm), static body **PASS**, 167→168 **PASS**; 166→167 **FAIL** door | yaw **-171.30°**, pitch **-37.83°**, FOV84 | **HOLD access**; greater standoff but owner-path body blocked |

The North original index **166** at [-1234,-2433,688] has static capsule initial overlap with `Doors_Single-Flush1_30__x_96__-_IN_UNIT_12` at about [-1224.29,-2433,631.58]. Native direct capsule sweep 166→168 or 166→169 also hits this door. The 166→167 adjacent leg is obstructed. Thus North index168 can only be used to inspect a static view; the existing connected approach is **NOT safe**. A room-valid route through the door has not been proven. The R16 camera body uses radius **19 cm**, centered **66 cm below eye**, half height **81 cm**.

Every South station above is supported by the native Shell third-floor slab `StaticMeshActor_740` and had no static-body hit in the receipt. South Phase11's available north-only grid is a **mirrored proxy** and cannot prove that South stations are in the same enclosed bath room. The source mesh actor for the sink is present, but full vanity cabinet/mirror geometry remains unverified. **Do not treat a floor-supported eye point as a certified room-valid viewpoint.**

## Prime's shortest read-only next native proof

1. Probe **North index168**, eye [-1271,-2438,688], aim toward the real source sink mesh AABB top [-1353.51,-2450.76,612.19] (yaw -171.21°, pitch -42.24°), with existing **FOV84, exposure, and 1920×1080**. Report target mesh first triangle/actor hit and visible counter proportions in a single screenshot. Separately acquire one native screenshot at the already verified `StaticMeshActor_1394` sconce pair and `StaticMeshActor_1356` shower target; a single vanity+shower frame has not been proven. Do not invent a mirror.
2. Probe **South index18**, eye [-263,-2335,1013], aim [-155.27,-2450.45,920.44] (yaw -46.98°, pitch -30.38°), FOV84, matching exposure. The closest index19 is a backup static proof, yaw -39.70°, pitch -33.47°. Compare actual views with failed index20; require sink/counter occupy a legible fraction of image and no dominating exterior window or blank wall. Confirm line trace's first actual sink triangle; AABB-only alignment does not pass.
3. Before selecting a new route, complete **consecutive native 19 cm radius × 162 cm high capsule sweeps** on the whole affected original access: North 164→165, 165→166, 166→167, 167→168, 168→169 (known 165→166 and 166→167 door blockers), plus reverse path if shot moves; verify no initial overlap, walls/doors/fixtures, exact floor normals, ceiling and body headroom. On South verify original contiguous 16→17→18→19→20→21→22, and direct anchor20→18 only if needed; perform floor, wall, door and same-room containment (not just ground trace). Native collision-channel pass alone cannot rule out transparent glass or photographic obstruction.
4. Any accepted station must reproduce room-valid multi-target proof, visually readable lavatory/counter, confirmed fixture actors, controlled FOV/exposure, and physical entry/exit path. Existing results **do not** establish that all requested vanity, mirror, and shower elements exist together or fit within one view.

**Final R17 release state: HOLD.** R17 provides exact *probe* coordinates, screen angles and the narrowest native checks; no new route coordinates, editor calls, model modifications, source mutations, or new acceptance claims. The prior source R14/R15 images and paths remain untouched.
