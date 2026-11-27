# Independent r01 archive and tile-team workflow audit — 2026-11-22

**Scope:** Owner-supplied Google Drive archive `1aKItoc0r-og7CAp5RIWz1SmOTGieAvxN`, the mounted and local copies of `1529_Wieland_Bathrooms_Blender53_20261122_r01.zip`, and the existing seven-agent tile refinement run `1a50fd2e-5c5d-4287-ab30-efbd4c4d0928`. This is an independent preservation/workflow review, **not a finish selection, construction compliance certification or owner approval**.

## Archive integrity — PASS

- Google Drive metadata: exact archive name, `application/zip`, 1,041,867,050 bytes, parent `1WoLM7G88CPMq-7-w_dloZiqDmk7hjd7W`. Cloud checksum fields were not returned, so no independently proven remote SHA-256 equality is claimed.
- Newly recalculated SHA-256 of **local archive** and **mounted Drive copy**: `304c6d7e0aa45dfd746e2c3dfa855ab3662a7958e8fce8e2a13ee52a4bc597f5`; both equal the previously recorded archive digest.
- Fresh streaming read of **all 58 ZIP members** found zero decompression/CRC errors, duplicate names, unsafe archive paths or missing records.
- Fresh member hashes: North model `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`, South model `fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864`; both match prior immutable baseline hashes.
- Independently parsed `review/review-manifest.json`: 11 rooms, 28 selected final images, 4 before/after comparisons, 5 contact sheets. Every referenced member exists, and every selected final-image SHA-256 matches the bytes inside the ZIP.
- Parsed `review/index.html`: all **73 local href/src links** resolve to ZIP members.
- Full machine-readable checks and scope are in `INDEPENDENT_ARCHIVE_AUDIT.json`.

**Disposition:** r01 archive is a sound immutable geometry/fixture/camera/appearance baseline. The historical technical acceptance is **not** approval of current tiles, modeled/scheduled product identity, wet suitability, owner selections or current project A/B designs.

## Active agent workflow — CONDITIONAL PASS / HOLDS

Current CoS status: **seven active GPT-6 Pro agents** (workers 5–11); worker-3 source QA is detached, worker-4 old monitor sleeping. No eighth Pro worker was started. Prime has routed independent material-QA findings and a read-only Blender plan to active workers.

| Gate | Independent status | Specific evidence and action |
| --- | --- | --- |
| 0 — Source identity and preservation | **PASS with mapping caveat** | r01 archive and current 11-room image/model baseline verified. The separate historical 13-room/26-instance tile program is **not automatically equivalent**; reconcile if product decisions cross into that program. |
| 1 — Real built precedents and A/B options | **IN PROGRESS** | Worker-10 independently inspected all 28 views and produced `BASELINE_CRITIQUE.md`; room workers 5–7 have produced written A/B drafts and sources. South workers 8–9 continue; full product matrix and global integration are not accepted. |
| 2 — Independent luxury critique | **HOLD** | Baseline critique rejects current North Main Powder stripe composition and calls for revision in all other nonprimary rooms. **Scheme-specific** critic scores, revisions and acceptance are still required. No self-approval by design authors. |
| 3 — Product/technical QA | **HOLD** | Worker-3 created `CURRENT_TILE_REGISTER.md` from 42 live tile rows and r01 receipts, but final candidate QA matrix is not complete. The QA worker is detached; independent final QA must be reactivated/reassigned within seven-active-worker limit. |
| 4 — Native Blender A/B proof | **HOLD / READ-ONLY PASS** | Worker-11's `IMPLEMENTATION_PLAN.md` and fresh read-only scene/camera parity evidence are appropriate. No accepted candidate palette, new derivative .blend or matched A/B render has been demonstrated. Keep r01 immutable; only worker-11 may implement authorized tile changes after Gate 2 and QA. |
| 5 — Final critic, prime and owner decisions | **NOT STARTED** | No final native render critique, no final scored room matrix, no owner approval, no construction release. |

### Critical cross-discipline discrepancies

1. **Primaries:** North native Carbone Ash + Capri Oyster versus scheduled Cortar Clay; South native Capri Oyster versus scheduled Cortar Bone. A visually liked render does not resolve the specification conflict.
2. **Wet-product suitability:** Tones Opal shower wall, Bone Ribbed shower wall, Clay/Bone relief variants and Clara Caviar niches require exact factory evidence; do not transfer dry-wall or flat-tile approval to wet relief. MSI Soreno and Praia Crema have contradictory DCOF evidence; floor use held. DCOF for level wet interior tile is not standalone approval for sloped shower pans.
3. **SKU crosswalks:** North secondary Cozy/Piemme factory code discrepancies and South secondary MILEstone Dust Blue manufacturer-versus-ELM SKU discrepancies must be resolved before a product can be listed as orderable.
4. **Fixture/configuration mismatches:** North Bath2 modeled Waterworks tub versus scheduled Duravit; North Bath3 scheduled 'tub surround' versus modeled walk-in and point drain; South Bath3 modeled tub versus scheduled drain. Preserve existing geometry and identify as owner/schedule holds.
5. **Native truth:** Existing shared floor shaders use spatial masks; material names/slots alone do not prove a tile is visibly used on a particular face. Worker-11 found retained North primary Cortar Clay side-wall and anti-slip pan slots with **zero polygons**; no claims of a visible Clay field should be made from those slots. Verify material/face/mask boundaries before replacement.
6. **Textures:** single retail face photos are not proven multi-face manufacturer atlases. Avoid visible repetition, baked lighting, fabricated relief and incorrect physical modules. Retain all original fixtures, UV/geometry, 30 corrections, 85 fixture assemblies, and r02 camera parity.
7. **External research:** OpenAI Deep Research session was **successfully started** in the current conversation, but its report is **not received**. All worker docs should update prior 'unavailable' statements to 'started; report pending' on next revision. No agent should fabricate or preempt the report.

### Immediate enforcement

- All seven active workers received precise QA/revision directions. Worker-10 must issue room-specific scored Gate 2 reviews of actual written A/B files; designers revise, not self-certify.
- Worker-11 is held at read-only inventory/camera parity; later render the same scenes and lighting for baseline/A/B, with explicit niches, corners, grout, floor transitions and grazing-light closeups. Preserve and re-open each versioned derivative; compare object/fixture/UV/geometry hashes.
- Source QA must be independent of the producing designer and must resolve exact SKU, wet application, physical module, grout/edge/transition and supplier provenance. A product can be aesthetically preferred but technically **held**.
- Do not edit live Smartsheet, Revit, r01 archives or source .blend files. No product order, specification publication or owner acceptance has been authorized.

**Overall verdict:** Baseline archive **PASS**. Team's sequencing and preservation approach **CONDITIONALLY CORRECT**, with significant product-identity, wet-suitability, independent scheme-critique and native-render proof gates **OPEN**. No current tile selection may be marked final.
