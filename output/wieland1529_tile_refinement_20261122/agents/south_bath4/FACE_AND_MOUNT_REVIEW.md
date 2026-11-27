# South Bath 4 — native face and mounting review

**2026-11-22 | worker-9 | revision02, evaluated-interface addendum incorporated | NOT installation or geometry acceptance**

This responds to S4-A/S4-B in [Gate2 review01](../luxury_critic/GATE2_REVIEW_R01.md). No Blender process was opened. Existing JSON was read and filtered into this owned folder. Model/source geometry and fixture transforms are unchanged.

**Current update:** the new [interface disposition](CURRENT_INTERFACE_DISPOSITION.md) supersedes the earlier requests for current fitting hosts, evaluated footprints, sampled overhead and drain/floor evidence. Those facts have now arrived and their receipt bytes were verified. Actual finish visibility, full2D setting-out and physical assembly remain open; the original source-plane analysis below remains valid.

## Evidence and limits

- Integrator [South-room-face-probe.json](../visualization/evidence/r01/South-room-face-probe.json), date2026-11-22T22:57:18.443758+00:00, reports source hash `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`.
- Exact Bath4 subset and original JSON hash: [bath4_room_probe_subset.json](evidence/bath4_room_probe_subset.json).
- [bath4_contact_schema.json](evidence/bath4_contact_schema.json) groups the source's actual polygon vertices into axial planes and includes fresh static-object bounds.
- [bath4_native_objects.json](evidence/bath4_native_objects.json) retains relevant object states/properties/transforms from the existing native baseline snapshot.
- The probe explicitly calls its surfaces **candidate source faces in a planning search envelope, not accepted finish boundaries**. Full polygons and clipped vertices are distinct. A wall mesh can continue above a ceiling or beyond the room; its union box is not a visible tile extent.

## Confirmed source planes

Coordinates below are model metres. They describe the native snapshot, not a site survey.

| Surface | Actual source evidence | Implication |
| --- | --- | --- |
| Main wet-wall candidate,16428805 | Room-side normal+Y plane atY22.65660858; polygons4/5. Source face spansX−2.84490466 to−1.20025468, Z8.53439999 to11.58240032. | The face extends through/past the thickness of the adjacent return. Clip at the actual room-side return, not the full mesh box. Its top is not proven to be the visible ceiling line. |
| Right shower/vanity/toilet host,16428814 | Room-side normal−X plane atX−1.32090461; polygons0/1. Y22.65660858 to24.79655838; Z8.53439999 to11.26593590. | This supplies an actual contiguous host plane linking the wet area and vanity/towel bars. It does not by itself approve covering the entire face or establish its tile/adhesive build-up. |
| Opposite return/door host,16428619 | Room-side normal+X plane atX−2.84490466; relevant polygons26/27/28/29/30/31/33. Source extends beyond Bath4 and around a door opening. | Do not apply material to the complete wall object. Preserve actual door opening/returns and isolate room-side polygons plus valid local bounds. |
| Original wall texture mask | Main mask approximately1524.4×2431.4mm; actual source wall geometry is taller. | The earlier course diagram remains a **mask-height hypothesis**. Recompute against the confirmed visible upper finish/ceiling junction before accepting cuts. |

The two inner side-wall planes imply a nominal interior distance of **1524.00005mm**. The mask width is1524.4002mm, approximately0.4002mm wider. The old mask centre joint atX−2.08300000 is approximately0.0954mm from the actual inner-plane midpoint. That tiny difference is secondary: the current evaluated valve is on the **west return**, while rail/arm/accessories are on the **east return**. Their real footprints govern the return/dry-plane course study.

## The dry wall cannot be assumed to accept an added tile layer

The actual retained mounts are already at the current wall surface:

| Retained object | Fresh source geometry | Meaning |
| --- | --- | --- |
| 8-inch bar6947110, both wall mounts | RearX maximum−1.32090461, equal to the room-side wall plane. | Essentially zero modeled clearance for an added wall layer behind the fixed mount. |
| 24-inch bar6924110, wall mounts | RearX maxima approximately−1.32120717/−1.32120728. | About0.303mm from the current face, not9mm plus adhesive. |
| Stone deck / open Iron Plains cutout | RearX maximum−1.32087708 versus wall plane−1.32090461. | Aligned within about0.028mm of the wall face; no general added-finish allowance is established. Tile must terminate correctly at the retained counter interface. |
| Shower slide-bar feet and arm flange | Fresh bounds lie on the same right-wall contact region; their rear faces are within submillimetre model tolerance of the host. | Do not hide a new tile layer behind fixed mounts or flatten relief locally without a real mounting detail. |

**Design disposition:** a9mm tile body cannot simply be added in front of this dry-wall plane while claiming all retained mount contacts remain correct. The proposed full Clay/Bone dry plane remains conditional on an independently reviewed finish assembly that **maintains the current finished-face location**, with a real substrate/tile/adhesive and edge detail. No existing substrate recess, available backing depth or suitable current wall assembly has been verified here.

This is not authorization to recess or rebuild the wall, move fixtures, cut the counter or model paper-thin tile. If the required finish assembly cannot fit the fixed geometry, the author must revise the dry-zone material extent/concept and obtain a new critique. A source-material change by itself cannot prove constructability.

The mirror location/interface has not been established in this subset. Preserve all source objects; do not invent a mirror or assume an unmeasured flush edge clears the tile.

## Current footprints received; finish and assembly evidence remains

The old fixture metadata names a main-wall host and original valve point. The new evaluated receipt establishes valve support16428619 and rail/arm/accessory support16428814. **Do not treat historical reviewMetadata.xyz or retained “Mount host” text as current geometry.** The exact current envelope table and source hashes are in [CURRENT_INTERFACE_DISPOSITION](CURRENT_INTERFACE_DISPOSITION.md).

The finite next evidence is now:

1. Use the already received current world/contact data; do not repeat the same extraction. Distinguish part/rear-vertex envelopes from actual mounting holes and concealed support.
2. Resolve full2D course/edge/vertical-joint geometry at actual visible finish limits. Conditional old-grid screening found three A and two B envelope intersections; alternate offsets are examples only. Hardware remains fixed.
3. For B, verify complete front-plane visibility, openings/other fixings and true relief profile. The known valve/rail/arm are on side planes, but that does not certify a fully penetration-free front wall or exact wet use.
4. Resolve upper finish/infill and corner/recess edges. Sampled ceiling is approximately59.288mm above the east host top and360.024mm above the old tile mask; it is not itself an accepted tile height.
5. Obtain physical pan/drain/fall/assembly evidence beyond the model. Current source floor/drain sampling is essentially flat and supplies no sloped pan or waterproofing construction. No slope/geometry edit is authorized.

No current plate/joint, floor/pan or physical assembly PASS is claimed. The [conditional screen receipt](evidence/coordination_r07/Bath4-course-interface-screen.json) describes its limited assumptions and exact input hashes.

## Additional source identity discrepancy

The fresh native basin object is labeled Kohler Iron Plains **K-5400**. This is a model label, not confirmation of the purchased catalog configuration.

The scheduled toilet is TOTO Aquia (ST446EMNA#01 / CT446CEFGNT40#01 / SS124#01), while the fresh native toilet object is `Plumbing_Fixtures_Toilet_1_270AA_101_10` with an American Standard white vitreous-china material label. **Preserve the existing geometry and record the model/schedule identity discrepancy.** A family/material name alone does not establish the actual purchased toilet, and this tile task does not authorize replacing it.

The earlier Bath4 brief's unqualified “White TOTO toilet” wording is corrected to distinguish the schedule from the native object. No fixture change follows from that correction.

## Response status

This analysis narrows the dry-wall extent/mount issue to an actual host plane and exposes a real added-layer conflict. It does not close the whole-room constructability, floor/pan, source-face or Ribbed wet-use gates. The critic must review the revised brief and eventual actual native comparison after independent product/assembly QA and prime authorization.

