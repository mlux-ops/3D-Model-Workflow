# North Bath4 and North Powders — face, joint, edge and fixed-contact controls

**Date:** 22 November 2026 | **Detail intent:** review-stage assembly hypotheses only | **Status:** interface/product/appearance HOLD.

These controls are dimensioned **from native read-only geometry receipts**, not from a field survey, shop drawing or approved substrate examination. They preserve the original room-side **finished-face plane** and all r01 fixtures, mirrors, stone and corrected locations. The proposed material differences require independent construction review. A bitmap swap never establishes space for a new body and adhesive. No original Blender, Revit or Smartsheet was edited.

## D1 — Bath4 real wet fields, stepped top and fitting coordination

**Source chain:** `../north_compact/LAYOUT_ADDENDUM_R04A.md`, `INTERFACE_DISPOSITION_R04B.md`, source `COMPACT_SETOUT_BASIS.json`, integrator `../visualization/INTERFACE_FINDINGS_R01.md`. North r01 model SHA-256 `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`.

| Verified native relationship | Read-only model measure | Detail implication |
| --- | ---: | --- |
| Lower mouth-to-step wet span | approximately **984.3 mm** | Actual body and end cuts change at step. A single rectangular elevation would falsely extend tile. |
| Upper mouth-to-step wet span | approximately **958.8 mm** | Preserve setback / true return without manufacturing an additional wall or recess. |
| Run between opposing wet faces | approximately **1,098.6 mm** | Two wet planes and any actual tiled upper/side return need independent face masks. |
| Step offset / sample datum | approximately **25.4 mm** at **Z = 0.101599999 m** | Use as a *conditional* shared course datum, not proof that the step's +Z surface is tiled. |
| Sampled upper underside / floor plane | Z approximately **1.616075 m / -1.524 m** | Flat source samples reveal neither a shower pan nor a tub, slope, drain assembly or accepted tiled ceiling. |
| Main fitting support | **IFC16275500**, local contact offset approximately **0–0.013 mm** | Do not imply a 9-mm porcelain overlay fits beneath white flange/outlet. |
| Opposite wet-face escutcheons | **IFC18131310**, local rear-most offset approximately **0.420 mm** | Same physical tile/adhesive/penetration conflict; no fixture moves. |

**N4-A, horizontal Bone Soft:** published **1198 mm long × 598 mm tall × 9 mm** flat actual body, initial **2 mm** field joint. Test *only* the already tiled wet masks, confirmed recess returns and existing upper termination. One step-referenced candidate set of joint-center Z levels: **-1.0984, -0.4984, +0.1016, +0.7016 m**. The corresponding gross course heights are roughly **424.6 / 598 / 598 / 598 / 242.6 mm**, *before* true top/bottom movement clearances. Check the last, smaller course visibly; do not disguise it with a hidden extended tile band. If the physical finish boundary or step invalidates the conditional grid, revise course origin on the **same existing faces** without relocating fittings.

**N4-B, vertical Clay Soft:** published **598 mm wide × 1198 mm high × 9 mm** flat actual body, initial **2 mm** field joint. A centered *joint* on the head arm crosses retained fittings: **reject** that earlier generic layout. Read-only r04a proposes a **centered 598-mm tile body** at world **X=-13.406000137 m**; body edges **X=-13.705000137 / -13.107000137 m**; 2-mm joint-center strips **X=-13.706000137 / -13.106000137 m**. Gross side-cut studies are **180.6 / 201.7 mm (lower)** and **155.2 / 201.7 mm (upper)** before perimeter deductions. Candidate shared horizontal joint-center Z **-1.0984 / +0.1016 m**; gross vertical course heights approximately **424.6 / 1198 / 842.6 mm**.

The new integrator receipt confirms these **four tested 2-mm joint strips intersect zero of four conservative fixture bounding envelopes**; the source check also shows strong distance to tested outlines. This is a *limited layout check*, not an accepted penetration, trim-setback, waterproofing or tile-setting plan. Every active wall/return, four mounts, head-arm, shower rail, protruding shelf/step and any existing recess must be inspected in **perspective and orthographic**, including real camera occlusion. No joint is permitted to run through a hardware flange merely because its mathematical *center* is clear. Verify the entire proposed joint width, penetrations and actual flange edges.

**Finite Bath4 edge and wet assembly hypotheses:**

1. **Existing wet-to-painted upper boundary:** keep the current modeled painted band. Compare tile/paint termination with a level datum and source-faithful actual tile thickness; if the top edge is exposed, propose a supplier-approved restrained matching edge closure and compatible movement/sealant treatment. No metal feature stripe or extra tile above the existing limit.
2. **Inside corners and 25.4-mm step:** set continuous grid datums where the actual wall faces permit; treat changes of plane as assembly-specific movement joints, not rigid grout wrapped across corners. The source material-slot name on a +Z ledge does **not** establish a tiled horizontal face. Tiled returns are proposed **only** where mapped/visible original geometry verifies them.
3. **Fixed head/valve/outlet mounting:** existing front/back mesh offsets are effectively zero. Candidate finish **must replace the source finish at the same real finished-face location** with documented tile + adhesive + backing and a coordinated gasket/waterproof seal. No assumed overlay, tool-generated wall extrusion, hardware relocation, revised drain, pan or new niche.
4. **Floor/bathing:** the level Bone floor is *retained* as an appearance baseline, not new installed-floor approval. The missing basin/tub and wet bathing configuration prevent quantity, pan/curb/slope/drain detail. Do not make wet floor use assumptions from a Soft wall label or numerical DCOF alone.
5. **Physical witness:** request a test tile, matching grout cure, real edge profile, wet membrane/adhesive build-up, cuts around all true flanges and cleaned finished corners. Material page's **wet areas** descriptor is not a full assembly submittal.

## D2 — North Main Powder: actual returns, uninterrupted mirror flanks

**Source:** `../powder_rooms/NATIVE_EVIDENCE_ADDENDUM_R02B.md`, `MIRROR_EDGE_CONTROL.md`, `POWDER_INTERFACE_EVIDENCE_R02B.json`, `../visualization/POWDER_FINISH_PLANES.md`.

| Native front-view control | Measured evidence | Bound on design |
| --- | ---: | --- |
| Vanity host | **IFC15803346** | All proposed material is within this existing single focal plane only. |
| Actual intersecting returns | **IFC15803155 / IFC10534455** | Terminate at true left/right inside corner intersections; exclude hidden source-wall backside. |
| Viewer-left flank / mirror / viewer-right flank | **330.105 / 457.2 / 352.520 mm** = **12.996 / 18 / 13.879 in** | Preserve mirror offset. No assumed symmetric 16-in flanks or widened wall. |
| Older raw source-polygon left width | **17.746 in** (partly hidden) | This old visible-width objection is **withdrawn**; it is not a real exposed sliver. |
| Overhead relative to mirror top | sampled **-5.1 to approximately 0 mm** | Do not use raw 128-in source-wall top as actual ceiling edge. Confirm last exposed course. |
| Retained mirror face / room-side wall | Y approximately **10.759880066 / 10.759883881 m** | Offset only **~0.004 mm**, effectively coplanar within native model precision. |
| Shelf back | **Y=10.759880066 m** | Keep the nearly coplanar mirror/shelf/wall relationship. |

**N-PW-A Espresso:** 16 × 32 **nominal**, published **8 mm** rectified porcelain, **actual working calibre unknown**; manufacturer and dealer SKU discrepancy **1104976 versus 1102916** unresolved. Use long side vertical, tentative **1/8-in / 3.175-mm** field joint. Both visible flanks are *under* nominal 16-in width, but actual body, saw kerf, return gap and mirror edge joint govern whether one usable piece per flank is feasible. The powder r02b arithmetic uses two nominal **812.8-mm** vertical courses plus two 3.175-mm field joints and yields gross **394.95–400.05 mm** terminal remainder across sampled upper elevations; it is **not a construction cut length**. Avoid a small/sliver cut visibly intersecting the faucet or shelf. Match selected joint origin across mirror and below stone, while preserving mirror/shelf/faucet exactly. Trial **5079 Cocoa** and secondary **5007 Chocolate** only against a real cured sample and actual lot.

**N-PW-B Terra:** actual **598 × 1198 × 9 mm** flat Soft Textured body; initial **3-mm** field joint (Cortar manufacturer minimum 2 mm). A **1198-mm full center-height body** and two equal upper/lower pieces is the current high-level layout study, with end-cut sensitivity about **411.45–414.00 mm** *before* perimeter allowances. This range derives from overhead samples and selected body/joint, not a newly surveyed ceiling line. Carry one joint datum across flanks and below existing stone. The source image is square, labelled 60X60; a genuine 598×1198 full face with physical variation is **still missing**. No edited hue, synthetic brick module, or invented engraved/ribbed character.

**Common Main Powder visual edge rule:** the 18-inch mirror stays at its native location; a **~3-mm flexible mirror perimeter joint** is a *concept* between the genuine tile cut edge and retained mirror face, not the 3mm field-grout joint or an agreed sealant SKU. Retain the deck faucet Vivenis 75042141, bronze finish, existing soap dish, right towel ring, pale honed Taj Mahal modeled shelf and figured Pietra Grey vessel. The installation should read as a single plain material behind them, with no decorative line or plinth. The Brizo GL accessory designation elsewhere in the powder program is distinct from Hansgrohe **Brushed Bronze** and cannot be represented as a verified exact metal match.

**Gauge discrepancy:** baseline **Haze Camel/Wheat** published **40 × 124 × 8 mm**, while the live schedule says **8.5 mm**; neither is an installed-assembly gauge. Relative tile-only change for Espresso **0 mm vs published / -0.5 mm vs schedule**; Terra **+1 mm vs published / +0.5 mm vs schedule**, excluding adhesive and manufacturing tolerances. Do not choose the “favorable” discrepancy to waive the flush-mirror hold. North Main Powder does **not** use Vera Forma Earth Lines; that separate old-gauge conflict belongs to South Powder (8.6mm published vs7mm scheduled), described below as a house coordination caution.

## D3 — North Lower Powder: two unequal flanks / true soap contact

**Source:** `../north_compact/LAYOUT_ADDENDUM_R04A.md`, `INTERFACE_DISPOSITION_R04B.md`, `COMPACT_SETOUT_BASIS.json`; native substrate **IFC18798112**. Face **Y=21.188171387 m**, room normal +Y, modeled 18-inch mirror nearly coplanar by approximately **0.002 mm**. Sidewall intersecting planes X **-8.683730125 / -7.645504475 m** define an actual clear feature-plane width of **1,038.2 mm**, not the wider shelf/host bounding box. Room viewing is toward -Y, making **X-max the viewer's left, soap-dish side**.

| Measured above-counter condition | Native result | Consequence |
| --- | ---: | --- |
| Viewer-left soap-side flank | **352.695465 mm** | Preserve the wider visible flank and existing wall-mounted soap location. |
| Actual mirror | **457.2 mm / 18 in** | Off center; no repositioning or new frame. |
| Viewer-right flank | **228.329659 mm** | The narrow field needs a legitimate exposed edge. |
| Shelf top to mirror top / near ceiling | **2285.999954 mm** | Sampled ceiling matches mirror top nearly exactly; no tile to hidden higher host polygon. |
| Mount body envelope | approximately **31 × 32 mm** | Bounding rectangle only, not a manufacturer's usable bearing-area requirement. |
| Mount rear vertex envelope | approximately **27.6 × 28.6 mm** | Does not prove tile groove support or functional fastening. |
| Native mount-to-wall rear-most offset | effectively **0 mm** | No verified body+adhesive overlay capacity. |

**Two-course common layout study:** study two equal large courses with one **2-mm** aligned horizontal field joint; gross each body height **1141.999977 mm** before actual perimeter clearances. Let top and bottom perimeter allowances be **a_top** and **a_bottom** (mm). Then

`cut_height_mm = (2285.999954 - 2 - a_top - a_bottom)/2`

`joint_center_Z_m = 0.406399995 + (a_bottom - a_top)/2000`

These formulas expose why zero-perimeter arithmetic cannot be released. An unequal joint edge treatment moves the centered datum. The mirrored surface/contact and visual joint line must agree. Horizontal continuity is desired **across the two separate flanks**; never span the mirror with a fictitious uninterrupted tile body.

**N-LPW-A genuine Bone Reed:** published actual stock **598 × 1198 × 9 mm** nominal relief body, fine concave **vertical** lines, not broad convex Bone Ribbed. A provisional stock layout yields one **352.7** plus one **228.3-mm** flank cut from a **598-mm stock width** for each 1142-mm course. Gross used width **581.025 mm**, leaving **16.975 mm total** for kerfs and outer trimming **before** perimeter allowances. This is tight and may fail on real supplied work size, usable factory ends or the selected blade. Source arrangement suggests **two different authentic full face bodies** for the two courses, but those faces have not been obtained. A wide 2560×900 source fragment and a Cuit archive crop are not complete selected-body maps. The original source plus manufacturer article supports **concave vs convex** relief direction only; true pitch/depth/max finished gauge, tolerance and color order crosswalk remain unresolved.

The wall-mounted soap dish (native object **41746340** and host **IFC18798112**) touches its original plane. A reeded body may create variable contact points: require a manufacturer-confirmed mounting substrate/anchor/fixture bearing section and actual **peak-to-back finished thickness**, plus the approved waterproof/splash interface if applicable. Do **not** flatten the reeds under the dish, insert an imaginary flat stone plate, thicken the whole wall, “float” the mount, bury it into a texture, or invent a second soap cavity. If the fixed mount is incompatible with authentic Reed, **this scheme stays on HOLD** pending prime direction and independently reviewed alternate. Measured relief amplitude, pattern-to-grout-floor clearance and cleanability must be recorded before any physically claimed grazing render.

**N-LPW-B genuine Topo:** published **1200 × 1200 × 8.5 mm**, Porcelanosa **100308549**, matte/textured rectified porcelain. Four separate 1142-mm-high raw strips at widths 352.7 + 228.3 + 352.7 + 228.3 yield gross **1162.050 mm** across one stock square, leaving **37.950 mm for all kerfs/edge trimming** before accepted movement allowances. This proves only a possible **planar nesting** from one sheet of actual stock, not print continuity, face variation, order quantity, cutting yield or the distinct real pieces a supplier will ship. Genuine Topo clouding must remain. Do not stretch a rendered showroom photograph, mirror a source panel, smooth out mottling or call it Antracita. Factory catalogue pairing **Colorstuk Rapid Cemento 100236449** is a *grout sample*, subject to actual tile/stone installation approval.

**Baseline Vera Forma check:** North Lower Powder scheduled **Indigo Edge** 6×6 glossy, pressed, high-V3 relief, official published **8.6 mm** and **3/16 in (~4.8 mm) recommended field joint**. Its existing native grayscale/grid appearance is not the selected product's authenticated glaze. That 8.6mm is a source fact, **not measured installed assembly depth**. Bone Reed tile-only change roughly **+0.4 mm** vs 8.6mm; Topo **-0.1 mm** vs 8.6mm before adhesive/profiles/tolerances. The separately documented **South** Powder Vera Forma **Earth Lines** discrepancy (published 8.6mm vs scheduled 7mm) must not be misassigned to this North Indigo Edge wall. The full catalog, selected finish and as-built baseline still need QA.

## D4 — actual finish-face section and cut/edge hypotheses

Define **F** as the **existing room-facing finished plane shared by the selected source tile shader, the retained 18-inch mirror's visible face and the floating shelf rear contact** in each powder. In the source model those offsets are effectively **zero within mesh precision**. Let **t** be genuine selected tile thickness including the relief's documented peak gauge when relevant, **a** the selected compressed adhesive bed, and **b** the legally/physically available build-up behind F. A candidate that keeps F requires a reviewed substrate/setting-face depth no shallower than the *real* body-plus-adhesive assembly, so **b must accommodate t + a and specified tolerances**. The **additional recess relative to existing schedule = (new t - baseline t) + (new a - baseline a)**, but both baseline t and a may be unknown. This is a **geometric relationship and a proposed review diagram**, not approval to recess gypsum, change wall fire rating/waterproofing, remove studs, relocate mirror, change stone or alter the face coordinate.

1. **Finish face fixed:** maintain F at mirror/shelf/soap mount and full-room camera views. No 8–11.5-mm body stacked outward onto a coplanar mirror, no zero-thickness shader called a valid construction detail. If depth or load path cannot be documented, leave assembly HOLD and return product choice to prime.
2. **Mirror edge:** conceptually **3 mm horizontal flexible gap** between true tile cut and fixed mirror, at a level coplanar tile land, with compatible sealant and manufacturer's movement-joint guidance. A relief tile's peak/groove must be physically detailed; never smear the texture flat into the mirror. No added frame, picture border or concealed visible raw tile edge.
3. **Stone shelf/top junction:** accurate stone rear and slab bearing/silhouette, flexible movement/sealant as required by system, with a clean true tile cut and an actually supported edge. Do not grout hard against natural stone or raise the shelf to conceal the tile.
4. **Inside corners:** terminate only at proven intersecting room-side returns; the unfinished edge needs a selected finish edge (factory/compatible profile or tested mitre only where the body permits). Match grout color to tile and use a separate movement joint at changes of plane. Never run the material into hidden portions of source IFC face polygons or around nonexistent cavities.
5. **Fixture contacts:** retain *all* current hardware positions. Get fixture manufacturer flange and anchor clearances, substrate/load path, vessel edge, faucet service/handle operation and tile/adhesive thickness. A bounding-box clearance calculation is not a fixture installation submittal. Do not enlarge/model an escutcheon to hide a junction or invent a flat mounting pad.
6. **Material/UV fidelity:** a published actual tile size is a body size; set **body+joint** as separate dimensions. Each genuine selected face must have verifiable boundaries and correct scale, compatible registered color/roughness/normal maps, no repeated recognizable marks across the largest surface and no invented relief from image luminance. For Reed, use real measured concave relief and show the relationship among **pattern depth, grout step and positive clearance** under raking light.
7. **Appearance versus installation:** initial grout/cut/edge proposals here are **sample hypotheses**. A beautiful static render neither establishes shower suitability nor proves field substrate depth, working space or the installation permit/document set.

### Evidence the technical reviewer/sole integrator must actually deliver

| Interface | Necessary receipt / image | Decision it enables |
| --- | --- | --- |
| N4 actual wet masks / stepped return | Native polygon/visibility list with each tiled face, upper painted termination, complete four fittings and sample finish at true depth | Confirms original topology, legitimate tile extents, valid candidate joint strips and physical penetration detail |
| N4 basin/tub/floor | Owner/prime disposition and separate assembly sheet if a new pan/drain/floor is eventually proposed | Prevents accidental new wet construction disguised as an appearance swap |
| North Main Powder exposed wall top/inside corners | Corrected native orthographic and room view showing 12.996/13.879-in flanks, actual last tile cut, retained shelf and mirror | Establishes visible course/edge truth; withdraws obsolete 17.746-in width concern |
| North Lower Powder off-center mirror/soap | True flank measurements + exact soap mount bearing section + Reed/Topo stock cut sketch | Tests actual 352.695/228.330-mm asymmetry, not a symmetric art-board |
| Genuine selected products | Elm/Porcelanosa/MILEstone verified SKU/finish/size, full face maps, sample board, Reed measured pitch/depth, lot, grout cure, cleanup method | Sets source-faithful image and physical fixture/material constraints |
| Both powders flush existing F | Physical tile + adhesive + substrate + mirror/shelf + fixture mounting section and dimensional witness | Determines whether any candidate can be represented as installable without moving originals |
| Exact views | Identical camera/light/color management baseline vs A/B; complete room, hardware closeup, true edges/returns and neutral/grazing view; saved derivative reopened | Supplies independent critic with actual, attributable visual evidence |

**Technical disposition now:** Joint layouts have a credible provisional coordinate basis; every selected product remains **REVISE** for actual-room/assembly/source proof. None of D1–D4 creates a physical clearance that the native file or field survey did not establish.
