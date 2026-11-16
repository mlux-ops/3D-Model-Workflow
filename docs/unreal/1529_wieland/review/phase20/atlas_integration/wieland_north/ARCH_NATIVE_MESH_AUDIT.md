# Native 1533 arcade and 1525 roof comparison — offline follow-up

**Date:** 15 November 2026. **Decision: ACCEPT the already modeled 1533 architecture and the 1525 measured roof correction.** There is no evidence-based justification for rebuilding either arcade or the upper window rhythm. A targeted 1533 **roof appearance** repair remains conditional on prime's later native rendering, and any such repair must be a copied material/mesh operation. This decision concerns the saved native mesh, not independent verification that its architecture matches every opening of the building in November 2026.

## Source and method

Read source only:

- `review/phase20/nearby_detail/neighbours/audit_current_1533_opaque.npz`
- `review/phase20/nearby_detail/neighbours/refit_opaque.npz`
- `review/phase20/nearby_detail/neighbours/audit_current_1533_glass.npz`
- `review/phase20/nearby_detail/neighbours/audit_roof_controls.json`
- `review/phase20/nearby_detail/neighbours/south_roof_features.json`
- `review/phase20/nearby_detail/neighbours/audit_slots.csv`
- Saved `tools/nearby_neighbor_refit.py`, `nearby_neighbor_audit.py` and `nearby_south_roof.py`; prime's previously exported `atlas_integration/ue_snapshot_20261115.json`.

Mesh source actor is `R15_PART_opaque_xm05_yp01_part01`; its audit NPZ stores coordinates relative to the Phase-7 native tile origin. World coordinates below apply **(15482.32, 5053.70, 0.00) cm**, confirmed by the existing saved actor snapshot. Independent offline script: `inspect_neighbours.py` in this folder. No Unreal/asset calls or shared writes.

## Measured 1533 mesh

| Item | Native evidence |
| --- | --- |
| Opaque source and saved refit | **34,462 vertices; 17,906 triangles; 31 original material slots**, same vertex/triangle cardinality for both |
| Brick (slot 0) | **1,080 triangles** total |
| Pale limestone arcade/window surround (slot 2) | **3,154 triangles** total; **1,430 front-facing region triangles below Z 500 cm** in the filter |
| Curved portal/arch geometry | **Six** repetitive semicircular curved arch profiles, traced from actual native limestone vertices, measured apex X positions approximately **−2786.0, −2558.1, −2330.3, −2102.4, −1874.6, −1646.7 cm**; adjacent pitch **227.8–227.9 cm** |
| Arch curve world coordinates | Observable chain lies near façade front/back **Y −402.57 and −363.57 cm**; curved profile varies **Z ≈150–233 cm** after refit. These are sampled vertex-profile elevations, not clear opening heights or stairs |
| Upper dark glazing | **4** separately assigned glazed elevation bands (material IDs 1–4), **60 triangles per band, 240 triangles total**, with **five separated horizontal window groups** across the source's repeated x-centroid groupings. Division grid is modeled, not image-only |
| Framing/metal (slot 5) | **4,572 triangles** |
| Stone joints (slot 6) | **144 triangles** |
| Dark reveals (slot 7) | **252 triangles** |
| Flat roof (slot 4) | Exactly **4 triangles**, modeled projected roof area **378.1521 m²** |
| Roof XY bounds, world cm | **X −3949.40 to −1508.77**, **Y −2125.30 to −367.57** |
| Roof Z, original 1533 audit | **1438.767–1507.757 cm**, an upper-roof mismatch versus measured clean roof |
| Roof Z, refitted current opaque | **1364.14–1364.14 cm**, matching 2022 measured clean roof ~**1364.13–1364.14 cm** |
| Copied mesh preservation | `refit_opaque.json` documents **18,434** target vertices altered vertically, **16,016** unrelated vertices untouched, **XY unchanged**, **max lowering 143.6166 cm**; native copied asset saved |

The six-arch count comes from six separately repeated, numerical curved limestone vertex chains at the above x locations (not perspective-photo counting). Each chain follows an approximately constant **227.86 cm** horizontal module pitch, with curved peaks at Z around 225–233 cm. These arcs and substantial limestone/metal/reveal triangle allocations establish that this mesh **already contains articulated arcades and separated dark upper windows**, rather than simple rectangular boxes. The image can support their *general form*, but exact clearance opening count/width, ground-fence relation, and all story labels still require full projected view comparison.

The copied opaque mesh includes nearby unrelated/context polygons with higher extents: its **whole mesh** bounding box is X **−4662.68..−1508.77**, Y **−3026.30..−12.18**, Z **−75.93..1621.76 cm**. Do **not** confuse this whole composite mesh with the 1533 roof-only coordinates above. Current roof is a separately isolated four-triangle component.

The stored glass NPZ has **1,328 vertices / 664 triangles / 6 slots**. The refit script applies the same lower-level-fixed upper correction to glass, and the saved `refit_glass.json` should be used as the final record before any copy work. The photographic evidence's actual capture date and rights are unverified, and the roof parapet is clipped in the image; this does not diminish the measurable existence of arcs.

## 1525 roof: measured comparison

| Item | Evidence |
| --- | --- |
| Main legacy fitted gable | Sampled main roof median difference to measured clean geometry **+3.65 cm**, p10 **−4.95 cm**, p90 **+40.58 cm** |
| Main measured gable Z | **597.26–872.01 cm** |
| Complete measured clean roof Z | **597.26–935.36 cm**, including **two raised rooftop structures** |
| Original legacy roof Z | **663.812–887.802 cm** |
| Missing features in original legacy | Area sampled beneath raised additions **21.938 m²** (351 × 25 cm grid samples); legacy minus added top median **−96.25 cm** |
| Correction already saved | Separate copied `SM_Neighbour1525_RoofFeatures`, **32 triangles**, sourced from clean mesh triangles **16–47**; main gable explicitly **unchanged** |

**Accept the existing main gable and separate 32-triangle roof feature asset.** The previous global +1.02 m roof adjustment would overcorrect the original main gable and conflates measured additions with preexisting roof. Roof addition finish (light trim and granular roof) remains inferred, not photographic proof. Compare existing roof-feature actor's known transform **(313.69,−1030.97,−2.64) cm** with its P17 world coordinates and source mesh; do not move the whole 1525 neighbor.

## Copy-only prime pilot decision

1. **1533 architecture ACCEPT-AS-IS:** Retain `SM_Neighbour1533_opaque` and `SM_Neighbour1533_glass` with existing pale limestone arcade and existing dark glazing/metal/reveal allocations. No six new arches, added window bays, global wall moves or upper storey count guesses. The model already has measured individual curvature and window subdivision.
2. **1533 roof Z ACCEPT-AS-IS:** Keep the saved refit of opaque/glass/brick/stone/metal to measured **1364.14 cm** main flat roof. Preserve 31 opaque source slots and six glass slots. Avoid reverting to the legacy **1438.77–1507.76 cm** warped roof.
3. **Roof appearance PENDING FRESH FRAME, with a subsequent fix already installed:** The highly streaked `1533_roof_repaired_saved_realtime.0000.png` is timestamped **2026-11-16 01:05:50 UTC**, as is `1533_roof_slot_diagnostic_realtime.0000.png` at **01:07:28 UTC**. Both **predate** the recorded copied roof-parent/material repair at **01:25:32 UTC**, so the images prove a **previous shader failed**, not that the latest fix failed. The installed copy-only corrective setup is explicit: `/Game/Wieland1529/Surroundings/NearbyDetail/Materials/M_Nearby_RoofXY` (a duplicate of `M_W1529_Opaque`), and the MI `/Game/Wieland1529/Surroundings/NearbyDetail/Materials/MI_Neighbour1533_Roof`, on the placed opaque actor **slot 4**. The source script `tools/nearby_neighbor_fix.py` replaces the parent custom coordinate expression with `float2(WP.x*c+WP.y*s,-WP.y*c+WP.x*s)*0.01` (in metres, world XY independent of `VertexNormalWS`), then supplies PolyHaven `asphalt_03` BaseColor and Normal, a 2×2 m physical repeat, AntiRepeat enabled, 0.035 macro variation / 4 m variation size, 0.4 normal scale, 0.82 roughness, metallic 0 and specular 0.25. The 01:25 UTC material readback records `UseMeshUV=false`, `AntiRepeat=true`, `Weathering=false` and unchanged geometry; `changed_slots=[]` means the same instance path was already assigned, **not** that the scalar/parent content did not change. **Prime should first take a new fixed-camera neutral + grazing real-time image with the 01:25 MI**; assess it before creating another material. If that fresh image still shows bands, isolate whether the source color/normal bitmap or secondary anti-repeat UV is causing repetition by temporary copy-only material instance tests; then choose a low-contrast neutral asphalt/roof membrane with properly licensed seamless diffuse + normal and nonrepeating macro noise, keeping world-XY coordinates, existing geometry and all other material slots unchanged. Reuse the already copied parent rather than mutate shared `M_W1529_Opaque`.
4. **1525 ACCEPT-AS-IS:** Preserve original gable, separate 32 measured feature triangles, source roof planes, and side wall/grade. Only revisit if latest measured native comparison or project deck camera demonstrates actual protrusion/visible geometry conflict. Material changes require color-bound seamless maps.
5. **Final independent evidence gates:** Prime's actual Level Variant Sets choice/visibility and saved-asset readback; role7 compare the six modeled arch modules to photo without reusing the photo as a texture; role8 verify roof/lot clearance, no coincident P17/SB/R15 shells, continuity of front glazing/stone arch interfaces, and neutral/grazing material response. Treat source photographic date, real-world conditions and rights independently from valid internal geometry.

**Decision limits:** No 2026 site-verification evidence, current camera capture, exact surveying of arch clearance, or variant-state audit was performed here. The previously exported scene snapshot is sufficient to identify matching actors but not to certify live option visibility. No native or source files were modified.

## Local processing note

Initial offline script had a wrong parent-directory index and raised `FileNotFoundError` pointing to a duplicated `review/review` path. Corrected only owned `inspect_neighbours.py` to use `parents[4]`; rerun successfully printed native counts, slots and bounds. No source file was changed by the failed read.
