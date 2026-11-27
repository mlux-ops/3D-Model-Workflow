# North Bath 2 and Bath 3 — observed baseline

Worker-5 • 22 November 2026 • design development evidence, not selection approval.

## Authority and scope

Read TASK_BRIEF.md, SOURCE_INDEX.md, REVIEW_GATES.md, AGENTS.md, WORKFLOW.md and relevant PROJECT_MEMORY.md entries. Native sources and live schedules are read-only. This worker owns only agents/north_secondary, with the standing exception to append errors to central PROJECT_MEMORY.md. No Blender work is performed by this worker.

Baseline root: `/3d-model-workflow/output/wieland_bathroom_continuation_20261122/native/`.

- `delivery/review/review-manifest.json` identifies the four selected views below.
- `delivery/verification/North-final-verification-r01.json` confirms saved North file SHA-256 `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`, unchanged geometry/UV/curve/material fingerprints, 247 packed images and 21 tile material checks.
- `delivery/verification/North-final-r01-spatial.json` supplies current fixture and host/material records. Use this for r01 positions.
- `checks/room-geometry-inputs.json` and `review_r01/North-review-data.json` supply planning room boxes and static-object bounds. Earlier viewer fixture XYZ values are NOT current corrected fixture placement authority. The r01 receipt establishes geometry preservation; its corrected placement records take precedence.

## Images actually inspected

Full native gallery JPEGs are 800 x 600 in the observed tool display. These are quick native render checks, not photographs, calibrated samples or survey drawings.

| Room/view | Relative path under native/delivery/review | SHA-256 from manifest |
|---|---|---|
| Bath 2 wet wall | renders/North/North-Bath-2-shower.jpg | 397c12c39d5e576e2d44e1ae9efbf7e70964ed8e2ec24982b8e00a38c191d5c3 |
| Bath 2 vanity | renders-r02/North/North-Bath-2-vanity.jpg | 56bcd6be4324a90da21c07d5863b4fbbe78bd0a26e66b8cad515e77539e666de |
| Bath 3 shower | renders/North/North-Bath-3-shower.jpg | 5b2735c6292e5ced31ff4e1bf4386c6ebb7cc7753ceeb6d9ddc38af9f0896f66 |
| Bath 3 vanity | renders-r02/North/North-Bath-3-vanity.jpg | 09cb5a2e245c1877b25af9bc55792ac25a7bfabc3f13fb2d59c5f6d408cdbc77 |

## North Bath 2

**Observed:** an orange/copper small-format vertical field above and below a long horizontal recessed niche, pale tile within the niche, a white controls wall, polished chrome fittings, a white tub at the lower image edge, a plain pale vanity/cabinet with white basin, and a warm beige visible floor. The full view corrects the brief's broad 'vertical accents around white central shower tile' description: the central white area is a physical niche, not permission to remove a decorative stripe by changing the wall geometry.

**Recorded native materials:** `Interior finish study | Tones Copper` and `Interior finish study | Tones Sandstone niche` both have visible user `IFC | IfcWall | 12459747`, X layout origin -13.8146. Packed source images are `Tones_Copper_BaseColor.png` and `Tones_Sandstone_BaseColor.png`. These are modeled material labels, not independently confirmed purchase SKUs. White controls host `IFC | IfcWallStandardCase | 12459687` reports `MI_WhiteDove_OC17_Eggshell`. A tile study that wraps this wall must remain a proposed wet-surface assignment, not treat a paint shader as a verified shower assembly.

**Planning limits (world metres):** X -13.862 to -12.294; Y 20.188 to 22.422; Z 5.283 to 8.103. Calculated box: about 61.73 x 87.95 in, 111.02 in high. These are rounded scene-planning extents, not field clear dimensions or a fabrication takeoff.

**Retain:** tub object `Plumbing_Fixtures_Bath-Apron-Waterworks-Durham_II_Left_Drain`, bounds X -13.8177 to -12.2935, Y 21.6086 to 22.4220, Z 5.2832 to 5.7787 (about 60 x 32 in footprint and 19.5 in modeled height). Retain its actual geometry and current configuration; object name alone does not confirm selected manufacturer. The basin object retains a Kohler Iron Plains K-5400 name. The current fixture receipt lists Hansgrohe 15757001 trim, 04232000 diverter, generic 9-inch chrome arm, 27629001 raincan, 04790000 handshower/bar, 75020001 vanity faucet, and 72411001 tub filler. Exact accessory package / GROHE alternate / generic-arm identity remain open in the baseline review.

**Design judgment:** the dominant orange/pale horizontal contrast and dense vertical joints divide a very small tub zone into competing readings. The white controls wall and entirely pale vanity make the tile appear isolated. A unified tub enclosure and one restrained finish behind the retained vanity should provide architectural continuity. Keep the existing niche opening, tub, mirror and fixture coordinates. No shower-pan tile is assigned to this tub room.

**Extent qualification:** static evidence also records IFC | IfcWallStandardCase | 15501471, X [-13.8876,-13.7161], Y [21.5771,22.4217], Z [5.2832,6.5024], approximately 48 inches high beside the tub. A third full-height solid wet wall is not established by the available records. Integrator must retain actual partial-height wall/glazing limits and verify face attribution before finish extension.

## North Bath 3

**Observed:** dark olive/green glossy-looking slender tiles on shower liner walls, bright contrasted grout, dark raincan/controls, white dry wall, and a pale basin on a strong wood-grain vanity. The shower image has bright highlights and darker lower areas; its apparent gloss and exact hue are not physical-sample facts. The vanity image shows mixed dark metal reflectance; do not relabel all fittings as generic matte black.

**Recorded native materials:** `Interior finish study | Tones Emerald on visible shower liner` and .001/.002 use `Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3`. Recorded origins include X -13.7416 and Y 22.5454. The packed source is `Tones_Emerald_BaseColor.png`. Pan hits report `MI_W1529_R_Porcelain__Ivory`. These names establish native assignments, not manufacturer suitability or schedule acceptance.

**Planning limits (world metres):** X -13.767 to -12.243; Y 22.555 to 24.771; Z 5.283 to 8.103. Calculated box: 60.00 x 87.24 in, 111.02 in high. Modeled shower object bounds: X -13.7669 to -12.2429; Y 22.5423 to 23.4059; Z 5.2832 to 8.1026, approximately 60 x 34 in footprint. These are object bounds, not waterproofing or accessibility certification.

**Retain:** square point drain `BT062415-BNX`; current r01 mount approximately X -13.0050, Y 22.9868, Z 5.3086 m. Do not invent a linear drain or level pan. Keep Brizo Roccesco `T755110-BNXLHP + HL75110-BNX`, Levoir `88798-BNX`, arm `RP71648BNX`, 12-inch raincan `81392-BNX-2.5`, Roccesco vanity faucet `650110LF-BNX`, and drain cap `RP72414BNX`. Existing AddStoris accessories are Hansgrohe Brushed Black Chrome (41767340, 41787340, 41756340), not the same physical finish as Brizo Black Onyx. Keep the corrected towel rail on the solid wall. Vanity basin retains a Kohler Kathryn K-2330 object name; visible wood species and stone identity are not independently established.

**Design judgment:** a less saturated, lower-contrast green surface could retain identity while allowing the wood and dark hardware to read clearly. A materially distinct pale mineral alternative could make the wood the primary source of richness. Both require the dry-zone finish to relate to the wet wall, with clear stop lines at existing corners and retained glazing. No new niche is allowed merely to improve a render.

## Shared unresolved verification

- The shared floor's primary-named material is not the local tile identity. The fresh integrator audit confirms Cortar Clay in Bath 2 and Cortar Grey in Bath 3; exact shader records are below. Their masks are not finished-face surveys. R03 retains these assignments, with native pitch/product caliber and construction acceptance unresolved.
- Independent live schedule read on 22 November 2026 observed sheet 8569278453206916 version 2127 and returned all 51 Triplex Bath 2/3 rows unsampled. Bath 2 remains Copper/Clay/Sandstone (rows 353/354/355); Bath 3 Emerald/Grey/Sandstone (357/358/359). Saved evidence: evidence/live_north_secondary_rows_v2127.json. Independent candidate product QA remains pending.
- Live Bath 2 row 130 lists Duravit 700332000000090, 59 x 29.5 inches, against the native Waterworks-named approximately 60 x 32-inch tub. Preserve the study geometry and hold exact tub junction setout. Bath 3 row 150 explicitly documents a walk-in shower; row 357's tub-surround wording is inconsistent. A scheduled niche quantity does not establish native niche geometry.
- Lighting rows 267/269 retain Milan TLG604508 as the base procurement fixture under documented PM resolution; historical client TBD comments remain. Do not silently adopt Better/Best alternates or change source lighting for material comparisons.
- Niche depth and full reveal dimensions, wet-wall extents, finished clear dimensions, tile gauge/calibre, substrate build-up, slopes and corner sections need exact confirmation before fabrication or construction.
- Existing lights and mirrors may fall outside these camera crops. Preserve all source objects and lighting for matched comparisons. Any alternative lighting prescription is a design note requiring separate proof, not authority to relocate fixtures.
- A/B schemes remain draft until source QA, critic review, native appearance proof, external Deep Research disposition and prime signoff.


## Fresh native shader evidence — R03 reconciliation

Source: ../visualization/NATIVE_SURFACE_LAYERS.md and MAP_SOURCE_REVIEW.md, read-only audits of the unchanged saved r01 model. No source edit or candidate material assignment was performed by this worker.

| Room | Local image / shader / final mask | Saved world mask in metres | Saved pitches and origins |
|---|---|---|---|
| Bath 2 | Cortar_Clay_BaseColor.jpg / Principled BSDF.002 / Mix Shader.001 | Normal.Z >0.92; Z 5.2712002–5.2951999; X -13.8624001 to -12.2934999; Y 20.1877995–22.5107994; higher-priority .003/.002 masks excluded | X 0.6096 at -14.1289997; Y 0.3048 at 20.3117008 |
| Bath 3 | Cortar_Grey_BaseColor.jpg / Principled BSDF.003 / Mix Shader.002 | Same normal/Z condition; X -13.7671003 to -12.2426996; Y 22.5548000–24.7714005; higher-priority .003 excluded | X 0.6096 at -13.5193996; Y 0.3048 at 22.4453011 |

The shared material remains Interior finish study | North primary bath and WC | Carbone Ash 24 x 48. A global replacement would affect unrelated rooms. R03 withdraws the proposed Soreno floors and leaves these local assignments intact. The supplier Cortar catalog body 298 x 598 mm plus 2 mm joints gives 300 x 600 mm pitches, different from the saved 304.8 x 609.6 mm. This is a documented native-layout discrepancy; no correction or final floor acceptance is claimed.

The packed-source audit confirms single Cortar bitmap bindings rather than delivered full-face distributions. The actual native floor shown in the retained views remains the comparison baseline, with these authenticity limits disclosed.

## R03 measured-interface findings

**Bath 2 low-wall trim:** static wall 15501471 top is Z6.5024 m. Corrected r01 Ecostat15757001 host ray hits this wall at X-13.7161045; its mount is Z6.5022001 and trim bounds Z6.4271998–6.5771995. Recorded trim top is about 74.8 mm above the recorded wall cap. This is a source-record conflict requiring current evaluated-face/backing verification, not a confirmed field defect or authority to raise the wall/move the trim. Finish extents must not conceal it.

**Bath 3 fixture wall:** valve, arm and slidebar have west-liner normal +X at X-13.7541895. The valve is not on the broad X-spanning back face. Use the source mounting records and whole-assembly bounds in SETOUT_AND_INTERFACES_R03.md before proposing joints.

**Bath 3 dry clearance:** rail/twin backing rays sample west wall 16437951 at X-13.766904831. Vanity faucet650110LF-BNX has backmost bounding X-13.753397942, near Y24.508. If the sampled wall plane continues behind that faucet, the bounding gap is 13.5069 mm. That continuation and the true faucet/handle sweep are unverified: this is a conditional bounding check, not a collision clearance certificate. Wall-mounted rail/twin backs already sit on the sampled finish plane, so an added tile layer cannot be justified by a shader-only material swap.

A future construction detail may aim to keep the existing finished-face plane through substrate coordination; no recess depth, substrate permission or field build-up is proved by the model. Actual counter, mirror, casing, rail fixings and wall extents remain for integrator/architect resolution.

## R03A source-face update

The newly read integrator ROOM_FACE_ROUTING.md and exact polygon JSON close part of the earlier measurement hold. Full derivation and caveats are in R03A_MEASURED_ADDENDUM.md and evidence/R03A_SOURCE_FACES.json.

- Bath 2 controls and vanity are the same continuous plane, wall 12459687, X=-12.293704987, normal -X. Current N2-A amendment uses Chalk across this shared wet/dry plane, with Cordova confined to the back/recess and existing low wet return; no arbitrary color split on the flat face.
- Niche source back is 88.899612 mm behind its front, clear source height 457.200051 mm, sill 1219.200134 mm above source floor. Rear full width overextends the controls face by50.800324 mm and is not clear opening width. Sill/head are currently painted source faces; the queried sill is planar horizontal.
- Actual low-wall cap Z6.502399921 confirms Ecostat trim top 74.799538 mm above that host. No source correction or field defect diagnosis.
- Bath 3 existing tile polygons 404/405 west, 406/407 back, 708/709 east define back 1498.600006 mm, sides 850.900650 mm and height 2764.599323 mm at Z5.335999966–8.100599289. They begin 27.400017 mm above the valve's sampled pan point; base/pan/glazing remain separate.
- Dry wall 16437951 source geometry does extend through the faucet's Y/Z position. Its bounding gap is 13.506889 mm. The wet liner projects 12.715341 mm ahead of that dry plane, leaving 0.791548 mm to the faucet box if extended flush into the dry zone; this is not an acceptable operating-clearance claim. Current rail/twin mounts remain on the original dry plane.

R03A provides a conditional actual-body Capri calculation, not a final field setout, finish quantity, source-face library, wet assembly, accepted native appearance or prime authorization.
