# North Wieland offline QC and handoff — 2026-11-15

## Verified offline

1. The City June 2025 GIS inventory contains exactly **29** N Wieland **1500–1599** footprint entries. They include both sides and an explicit 1544 rear coach house; a footprint does **not** equal an independently verified facade. The local `north_wieland_gis_schedule.csv` preserves all 29 source IDs, geocentroids, side assignments, source record URLs and non-certification holds.
2. The atlas north collector's **16** address/alias candidates produce **six** image-linked primary records. All six source files resolve; computed SHA-256 equals the original collector manifest **6/6**. Remaining ten records lack assigned primary facade images and retain explicit gap notes. Six candidates include one 1534 orientation-uncertain photo, so photograph-backed street-elevation quality is lower than six.
3. Role2 ruling confirms separate identities: `781632` = 1525, `781331` = historically represented 1527, `781075` = historically represented 1531, and `780226` = physically one 1533–1537 arcade building. The last two historical project-lot actors are excluded from the active facade extension and remain condition holds; neither demolition is independently confirmed. The proposed matches for all other rows remain **provisional**.
4. Prime's `ue_snapshot_20261115.json` was read off-line: **nine** pertinent actors extracted into `pilot_ue_actor_receipts.json`. Both actual neighbor P17 sources and SB alternatives, 1525 additive roof features, 1533 copied opaque/glass pair and two historical ND holds were identified by exact asset paths, mesh references and transforms. No Unreal calls made by worker.
5. The 1533 photograph itself was viewed locally and supports a brick façade with pale arched entry procession, dark punched glazing, fences and an entry marked 1533; photo cuts top parapet. The 2022 W8 photograph was viewed locally and supports red-brick piers with recessed full-height glazing and dark spandrels; construction fencing remains. This is **dated prior-condition evidence** only. Photo rights are uncleared.

## Crosswalk and missing evidence

| ID | Role2 physical ruling | Scene evidence | Hold/disposition |
| --- | --- | --- | --- |
| 1525 / GIS 306143 | `CC_781632` | P17/SB and roof-features actors exact | Pilot A; photo currentness unavailable, details inferred |
| 1527 / 305926 | `CC_781331` historic | ND actor stored but component hidden | No demolition confirmation; keep historical replacement inactive |
| 1531 / 815230 | `CC_781075` historic | ND actor stored but component hidden | No demolition confirmation; keep historical replacement inactive |
| 1533–1537 / 815229 | `CC_780226` one facade | Twin copied R15 and P17/SB alternatives | Pilot B; measured roof fixed; photo extent/rights and story count holds |
| 1526–1528 W8 / 305968 | Pending split/alias | county 781415 broadly maps 1524–1530; 1530 county 781095 separate | 2022 photo; avoid two coincident street shells; 2026 currentness unknown |
| 1543 | GIS front ID missing | No exact county actor proven | Dated occupancy supports new building, parcel join needed |
| 1547 | GIS front ID missing | No exact county actor proven | 2025 vacant lot and 2026 construction activity; state unknown |
| 1550 | GIS 303275 spans 1548–1550 | City obsolete 3-storey info contradicts documented six storeys | Match actual Northland corner footprint/UE asset; do not duplicate address as actor |

## Still pending / not claimed

- Native facade heights, openings, measured coordinates and all four Level Variant Sets option visibilities require prime/acceptance independently checked exported evidence. Actor component flags alone are insufficient.
- Three immediate source conflicts demand positive inspection: roof/front parapet on 1533 image clipped; City story count differs from listings; true full elevation of 1525 lacks independent current photo.
- Additional primary photos and licensed/reuse-cleared sources for the 1500–1552 span, especially 1530/1532/1534/1536/1542/1544, are unavailable in the atlas. A current-condition image is needed at 1527, 1531 and 1547 to settle demolition/construction.
- No measured photo-scale arch count, exact sill depths, facade dimensions, LOD geometry totals, surface-overlap checks or native render verification has been invented. Original atlas stays private; final distribution can use only factual observations and separately licensed seamless color materials.

**Next prime action:** take the two `PILOT_RECIPES.md` building records into the actual measured source meshes under one current Level Variant Sets option, produce fresh real camera / object census readbacks, and request roles7/8 to review the pilot before activation of batch changes. Any geometry modifications must be performed solely by prime.
