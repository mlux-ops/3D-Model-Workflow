# 1525 and 1533 N Wieland: baseline pilot audit

**Disposition: baseline native integration PASS; source-faithful pilot acceptance CONDITIONAL.** Do not edit a correctly matching existing building simply because a new photograph has arrived. A no-op acceptance is valid when measured roof/wall geometry, contemporary source identity, and appearance are demonstrated to agree within the gates below.

## Verified from archived native receipts and current snapshot

The offline neighbor_baseline_receipt.json validator cross-references the 5,181-actor exported checkpoint. The five placed neighbor components are visible and correctly reference existing native assets. P17Z_780226, P17Z_781632, SB_780226 and SB_781632 have editor_hidden=false but component.visible=false, so they do not create coincident visible shells. All eight selected review screenshots are intact 1920x1080 PNGs with hashes and byte counts. The files prove captures exist, not that the architecture depicted is accurate.

| Property | Baseline checks already qualifying | Native source receipts | Still requires proof |
| --- | --- | --- | --- |
| **1533 N Wieland, county 780226** | Copied opaque and glass actors visible at the existing fitted transform [15482.32,5053.7,0] cm; source P17 and SB hidden through component visibility; opaque roof uses MI_Neighbour1533_Roof in slot 4 | refit_opaque.json: saved copied mesh, 18,434 target vertices, 16,016 unrelated unchanged, max lowering 143.62 cm, roof target Z 1364.14 cm, XY/source assets unchanged. refit_glass.json: 1,248 target vertices, 80 unrelated unchanged, maximum lowering 129.26 cm. Earlier journal says native roof readback 1364.140015 cm | Independent world-space roof residual <=30 cm from measured surface, parapet/coping and lot wall joints, physical 1533-1537 shared frontage, source-era identity and date, roof material image and anti-repeat at grazing |
| **1525 N Wieland, county 781632** | Original fitted opaque/glass retained and visible; main gable unchanged; new Neighbour1525_RoofFeatures component visible with saved 32-triangle measured roof additions; P17 and SB hidden through component visibility | south_roof_features.json: source P17RZ_781632.json triangles 16-47, 32 triangles, main_gable_changed=false, source dimensions preserved, inferred surface finish | Geometric join and roof addition height/XY matching clean measured roof, main gable residual, survey wall ties, contemporary 1525 identity distinct from historic 1527, texture/lot wall review |

**Do not reapply historical errors to the new meshes.** audit_roof_controls.json measured the old 1533 roof median +107.25 cm versus scan; the roof was subsequently lowered on new opaque/glass mesh copies. Its 1525 maximum 229.36 cm roof discrepancy included two previously missing raised forms, which have now been added. An as-built world-space native mesh export remains needed before claiming those corrections satisfy the 30 cm roof gate.

## Archived visual review

The original street, side, and roof images show the first diagnostic camera sequence. Earlier native records specifically found the initial lot sides cropped, the original 1525 roof obstructed by project geometry, the street fronts partially tree-obscured, and the original 1533 roof streaked by bitumen texture. Corrected captures exist:

- 1533_lot_side_full_realtime.0000.png and 1525_lot_side_full_realtime.0000.png: wider wall frames.
- 1525_roof_clear_realtime.0000.png and south_features_review/1525_roof_features_realtime.0000.png: isolated roof and later feature additions.
- refit_review/1533_roofXY_neutral_realtime.0000.png and refit_review/1533_roofXY_grazing_realtime.0000.png: later roof texture/exposure tests.

**Updated visual QA:** Full-size native PNG forwarding initially failed, but 960x540 local previews were successfully opened and inspected. The previous 1533 roof screenshot has numerous repeated, nearly vertical bright streaks; the post-refit neutral and grazing views show a uniform dark-brown, matte roof without those streaks or obvious UV seam. The later 1533 post-XY pilot image from prime also shows the uniform roof and continuous parapet edges. This closes the specific **visible stretched roof-texture defect at these camera distances**, and no further material change is warranted for that issue. Source-specific hue/actual assembly remains inferred. The wider 1533 lot-facing brick wall has a complete outline in view without an obvious gap, but its relationship to survey ties and current openings is not independently proved. The 1525 full lot-side view shows a complete gabled siding wall, but it is dark and has no independently confirmed photographic match. The 1525 after-addition roof view shows two large raised/back-roof forms, a planar brown rectangle and a tall rear block, visibly additional to the shingle gable. Their source classification and geometry fit should be checked numerically; their simplified rendering should not be treated as a current verified architectural detail. The street images show modeled windows, trim and stairs but trees obscure significant portions of the elevations. Full-resolution final visual gate and dated photographic match remain pending.

**Fresh 1533 native pilot (prime):** atlas_integration/pilot_postfix/1533_roof_post_xy_atlas_pilot_realtime.0000.png and pilot_receipt.json confirm a new 1920x1080 realtime image rendered after the repaired XY mapping, eight samples, 64-frame warmup, with Nanite 0, append 10000, and pre-exposure 4 restored. The comparison against neighbours/1533_roof_repaired_saved_realtime.0000.png demonstrates the earlier streak artifact is absent. This supports **no-op for the 1533 roof appearance** at the inspected scale; it does not waive source geometry or identity checks.

## Exact acceptance gates

1. **Baseline native and suppression: PASS.** Correct actor mesh/material identities, 1525 additions, 1533 roof copies, named assets and effective component visibility are already proved; no edit is warranted here.
2. **Source geometry: CONDITIONAL.** Export roof triangles and sample against clean measured 2022 geometry (world Z, roof mask and 0.5 m grid; median/p10/p90/max and no-data count). Roofs pass on reliable corresponding patches only when absolute residual <=30 cm, with separate 1525 gable and two additions. Verify surveyed XY wall ties and 1533 opaque/glass continuity, plus no new project lot intrusion and no active coincident geometry.
3. **Identity and condition: CONDITIONAL.** Accept 1525 and 1533 only with correct stable physical-frontage/parcel/atlas/UE mapping, dated current-condition source and rights. 1525 != historic 1527; 1533-1537 can be one common physical frontage. The 2022 scan is roof evidence, not proof of the facade appearance in November 2026.
4. **Appearance: CONDITIONAL.** Compare the corrected full-street/lot-side/roof frames against current source photos with known dates and rights; assess window bays, roof returns, seamless/non-repeating color bitmap, grazing relief and siding, and separate inferred details from observed.
5. **No-op if already acceptable.** If all above gates pass, prime should write a signed NO_CHANGE_ACCEPTED receipt with source IDs/dates, geometry residuals, visual-review frame paths, stable identities, four-option visibility readback and source limitations. **Do not change geometry/materials/variants as a ritual.**
6. **Edit only for confirmed failure.** If residual >30 cm on trustworthy comparable roof segments, or a demonstrably incorrect current opening/roof feature, prime may correct a copied named asset, preserve surveyed horizontal positions and original source, then rerun checks. Missing current evidence creates a HOLD rather than permission to invent/demolish.

## Minimal read-only Unreal exporter fields

Export a JSON neighbor_pilot_export_v1 under prime-owned review, using one read-only editor call. Include precise source map and timestamp, and for only 1525 and 1533:

- Stable physical ID, county IDs 781632 and 780226, full address and known aliases, parcel IDs, atlas/source IDs, condition/photo dates, observed-versus-inferred attributes and source rights.
- The five live actors plus four suppressed SB/P17 source actors: labels, actor paths, source level, asset path/mesh revision or hash, actor world translation/rotation/scale, actor-hidden and **component.visible**, shadow state, bounds, all mesh/material slots, color/diffuse bound maps and mapping parameters. Record four surroundings-option visibility states.
- Actual world-space triangle vertices with original source face IDs and material IDs, limited to 1533 roof slot 4, adjacent parapet/upper opaque and glass seam, 1525 shingle gable slot 3, its 32 new roof feature triangles, 1525/1533 sidewall corners and opening returns. Include UV0, normals and world transforms. A stable compact reprojectable grid is fine when raw triangle export is large.
- For each roof, source 2022 measured/clean surface comparison sampled at 0.5m XY, with main-gable versus rooftop-addition masks, model/source elevations in cm, p10/median/p90/max absolute residuals, comparable sample count and no-data count. Record 2025 survey wall XY distances separately; do not mix scan and plat authority.
- Fixed camera/lens/sun/exposure for two full wall frames plus 1525 rooftop and 1533 neutral/grazing; image paths/SHA, temporary project isolation flags and restore readback. Include native map dirty/errors, material bitmap paths/license and both buildings' exact suppression/collision state.

This bounded export is sufficient; do not dump 5,181 full meshes for a two-neighbor pilot.

## Local audit/tool errors

- Initial full-resolution local image forwarding failed with a gRPC transport error, underlying cause unknown. Workaround: inspect existing prime-saved 960x540 previews and make additional reduced JPGs strictly inside acceptance folder; pixel-based roof texture and gross wall outline reviewed, full-resolution/source match remains pending.
- Read-only rg with Windows wildcard neighbor* failed WinError 123. Corrected with explicit source folder/file names.
- First audit_neighbor_pilots.py run had NameError from using undefined out instead of outcome; corrected and successful re-run produced neighbor_baseline_receipt.json with zero failed baseline checks. Prime should log these occurrences in shared PROJECT_MEMORY.md per standing project policy; worker owns only acceptance folder.
