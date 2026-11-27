# South Bath 4 — native face and mounting review

**2026-11-22 | worker-9 | read-only analysis of integrator evidence | NOT installation or geometry acceptance**

This responds to S4-A/S4-B in [Gate2 review01](../luxury_critic/GATE2_REVIEW_R01.md). No Blender process was opened. Existing JSON was read and filtered into this owned folder. Model/source geometry and fixture transforms are unchanged.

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

The two inner side-wall planes imply a nominal interior distance of **1524.00005mm**. The mask width is1524.4002mm, approximately0.4002mm wider. The balanced mask centre joint atX−2.08300000 is approximately0.0954mm from the midpoint of the actual inner side-wall planes (X−2.08290464). That tiny difference is not the important unresolved issue: the **current hardware footprint on the actual plane** still controls the layout.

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

## Main-wall joint and B relief contacts remain a specific evidence request

The old fixture review metadata names the main-wall host and an original valve point near the proposed centre joint. The current native valve plate has a nonidentity transform; other fresh corrected fittings are on a return. **Do not treat historical reviewMetadata.xyz or the retained “Mount host” text as a current measured bounding box.**

Required from the integrator's read-only geometry evidence:

1. Current world vertices/bounds and actual host plane for the valve plate, rail/feet, arm flange and every wall penetration.
2. Overlay the proposed A centre joint and horizontal courses against those fixed footprints; adjust tile setting-out, never fixture positions.
3. For B, identify which complete existing plane can carry the verified Ribbed profile without an invented flat patch or moved mount. The material wet-use/profile holds remain separate.
4. Actual visible ceiling/upper finish line and all corner/recess limits. The source wall box extending above a ceiling is not an installed height.
5. Existing floor/pan polygon normals/elevations, point-drain centre/body and boundary geometry. The shared Charcoal branch and historical drain metadata do not establish pan falls.

No current plate/joint PASS is claimed from this analysis.

## Additional source identity discrepancy

The fresh native basin object is labeled Kohler Iron Plains **K-5400**. This is a model label, not confirmation of the purchased catalog configuration.

The scheduled toilet is TOTO Aquia (ST446EMNA#01 / CT446CEFGNT40#01 / SS124#01), while the fresh native toilet object is `Plumbing_Fixtures_Toilet_1_270AA_101_10` with an American Standard white vitreous-china material label. **Preserve the existing geometry and record the model/schedule identity discrepancy.** A family/material name alone does not establish the actual purchased toilet, and this tile task does not authorize replacing it.

The earlier Bath4 brief's unqualified “White TOTO toilet” wording is corrected to distinguish the schedule from the native object. No fixture change follows from that correction.

## Response status

This analysis narrows the dry-wall extent/mount issue to an actual host plane and exposes a real added-layer conflict. It does not close the whole-room constructability, floor/pan, source-face or Ribbed wet-use gates. The critic must review the revised brief and eventual actual native comparison after independent product/assembly QA and prime authorization.

