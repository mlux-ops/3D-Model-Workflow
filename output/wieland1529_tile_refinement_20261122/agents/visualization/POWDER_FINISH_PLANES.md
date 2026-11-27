# Powder finish-plane verification

2026-11-22 · read-only native evidence derivation. This closes the missing South wall-plane measurement requested in the powder team's mirror-edge control. It does not establish a buildable tile/mirror assembly.

## Observed planes

| Model | Existing room-side wall | Wall normal | Wall plane Y, metres | Retained mirror face Y, metres | Wall minus mirror face |
| --- | --- | --- | ---: | ---: | ---: |
| North | IFC IfcWallStandardCase 15803346, Camel/Wheat assignment | -Y | 10.759883880615 | 10.759880065918 | +0.003814697 mm |
| South | IFC IfcWallStandardCase 12384944, Earth Lines assignment | +Y | 18.741834640503 | 18.741830825806 | +0.003814697 mm |

Both native interfaces are effectively coincident within floating-point model precision. In South the room-facing mirror face is its **maximum Y bound**; in North it is its **minimum Y bound**. This distinction follows the observed room-facing wall normals.

## Exact scope

North source wall polygons: `4, 5, 14, 25, 26, 29, 30, 31, 40, 44, 45, 46`. Their material-slot bounds are X [-10.077554703, -8.817079544] m; Y constant as above; Z [2.032000065, 5.283199787] m. Total native polygon area is 3.169026063 square metres.

South source wall polygons: `4, 5, 14, 15, 20, 29, 30, 31, 41, 42, 44, 45`. Bounds are X [-7.393092155, -6.121504784] m; Y constant as above; Z [11.785599709, 14.833600044] m. Total native polygon area is 2.970314807 square metres.

These bounds and areas describe material-slot geometry before room occlusion and are **not finished-wall heights, visible cladding areas, purchase quantities or a claim that the bounding rectangle is solid**. Preserve polygon topology and existing openings. The source supplement retains the exact world-space vertices.

## Derivation and limits

[scripts/derive_scope_planes.py](scripts/derive_scope_planes.py) reads the immutable North/South surface supplements, groups eligible material-slot polygons by axis-aligned plane, and computes area from their actual ordered vertices. No Blender process, model open, save or render was used. [surface-plane-inventory.json](evidence/r01/surface-plane-inventory.json) records input SHA-256 values, source .blend hashes, exact polygon IDs and full bounds.

Mirror bounds are cross-referenced to the powder producer's [ELEVATION_BASIS.json](../powder_rooms/ELEVATION_BASIS.json), which is explicitly derived from the original r01 receipts. The wall measurement is independently derived from this integrator's fresh native polygon capture. It is not a new physical site survey or an independent mirror fabrication check.

Retain the fixed mirror, shelf, vessel and faucet. A tile shader changes appearance on the existing finish plane. It cannot prove substrate recess, adhesive thickness, tile tolerances, mirror mounting, sealant compatibility or exposed cut-edge behavior. The powder team's [MIRROR_EDGE_CONTROL.md](../powder_rooms/MIRROR_EDGE_CONTROL.md) therefore remains open for physical assembly verification, including South Caliza's stated +2.9 mm nominal tile-only increase.
