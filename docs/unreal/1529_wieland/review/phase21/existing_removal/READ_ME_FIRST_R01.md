# Phase21 — existing freestanding furniture removal, offline source audit R01

**Scope and state (November 16, 2026):** Owner is beginning a new all-unit contemporary furniture/decor phase and wants **every existing loose furnishing removed**, including the Triplex B living/kitchen reference **after its style stills are preserved**. Existing basement furnishings are **not** a design precedent. This is an **offline, source-grounded actor classification only**. No Unreal calls, actor visibility changes, level saves, Revit edits, deletes, GLTF edits, or source overwrites were performed.

## Authoritative saved evidence

- Read-only Unreal 5.9 snapshot: `review/phase20/atlas_integration/ue_snapshot_20261115.json`; **5,181** actor rows; SHA256 `6a0ea9a333456e0ae56976f2987daff737a812a376152d441de510fad3b3de91`; original scene is `/Game/Wieland1529/L_Site_M4`. Snapshot is from **November 15**, before later Phase20 lighting work; a live read-only actor verification is required before hiding.
- Project Revit category metadata: `review/phase3/building_inventory_export_2.json`; **2,585** source objects. Exact unique label join to **148** Revit `Furniture` actors, including separately attached accessories and custom joinery. All source actor paths/class/mesh components recorded individually.
- **81** separately placed `PH_` legacy furniture/landscape placeholder actors from the Unreal snapshot do **not** occur in Phase3 Revit category metadata. Their original assets reside under `/Game/Wieland1529/Interiors/Generated/Placeholders/`. They require independent strict classification; treating Revit `Furniture` as the complete inventory would miss these.
- Additional freestanding items classified in other Revit categories: **6** Fritz-Hansen lounge seating meshes (Generic Models), **16** PI chair seat pads (Generic Models; all verified with neighboring PI dining chairs), and HOLD groups described below.

## Classified outcomes

| Decision | Count | Action |
| --- | ---: | --- |
| **ALLOW**: original category `Furniture` confirmed loose | **131** | Reversible exact-actor visibility hide |
| **ALLOW**: independently grounded generic Fritz-Hansen seating | **6** | Reversible exact-actor visibility hide |
| **ALLOW**: separate generic PI dining-chair seat pads | **16** | Hide together with corresponding loose dining chairs, avoids floating cushions |
| **ALLOW**: original legacy generated furniture placeholders | **42** | Hide independent loose chairs, desks, dressers, tables, sideboards, outdoor sectionals/dining furniture |
| **TOTAL exact original actor paths authorized for **future** native hide** | **195** | All four residential halves, basement included; no unit is exempt |
| **HOLD**: Revit-category ambiguous furniture/specialty | **19** | No automatic mutation |
| **HOLD**: generated legacy placeholders with fixed/mounting ambiguity | **39** | No automatic mutation |
| **TOTAL manual-review holds** | **58** | Leave original actors untouched pending physical/source assessment |

**195 ALLOW actors by unit:** North triplex **69**; South triplex **43**; North penthouse **42**; South penthouse **41**. Lower-level furniture is included in removal even though lower-level style is rejected as reference. The Triplex B reference obligation does **not** exempt any of its existing loose furniture from eventual hiding.

The 58 held objects are:

- **8** BNQ26 custom banquette bench/curved returns/end caps/associated tables (Revit Furniture category). Built-in integration unclear; avoid removing a joined architectural seating assembly without proof.
- **4** BB26 tripod stools (Revit Casework). These look like moveable bar stools but source Casework requires native source-object verification before an authorized extension of the hide allowlist.
- **4** BMX bicycles (Generic Models). They are loose belongings rather than furniture; hold for separately scoped clearing of personal/staging objects.
- **3** LG televisions/displays (Specialty Equipment). Whether mounted into architecture or freestanding is not established.
- **11** generated PH display shelves and **2** generated PH media cabinets. These might be anchored/integrated millwork.
- **24** PH terrace/roof planters. Potentially fixed landscape/waterproofing design; owner instruction to restyle furnishings does not establish planter structural removability.
- **2** PH garage cars. Vehicles, not furniture; leave for separate staged-garage direction.

**Protected examples:** **9** sanitary HEWI coat hooks / Hansgrohe towel rails incorrectly residing in the Revit Furniture category are preserved as fixed bath accessories. There are **529** explicitly mapped Revit Generic Models / Casework / Specialty Equipment actors classified PRESERVE, including cabinet work, countertops, stone, channel hardware, showers, railings, firebox, drapery track, and built-in architectural components. In addition, **all other category records and unmatched surroundings** stay outside the allowlist: walls, slabs, ceilings, stairs, doors/frames/leaves, glazing, structure, MEP, appliances, plumbing, lighting and source photometry, exterior, landscape, combined GLTF/FBX geometry, and neighboring buildings.

## Deliverables

| File | Machine-readable purpose |
| --- | --- |
| `SAFE_REVERSIBLE_HIDE_ALLOWLIST_ALL_R01.csv` | **195** exact paths, actor labels, classes, original owning level, unit/floor, category/family/Revit ID where available, source mesh paths and original component visibility |
| `REVERSIBLE_HIDE_PREHIDE_BASELINE_R01.json` | Source SHA-locked **195** actor/component identity manifest, source baseline and a proposed reversible per-component visibility method; SHA256 `1f4c898a84d7f1c397b3b78f7d0f78b93a2a64a9adc812e295d013d530e15a39` |
| `AMBIGUOUS_HOLD_ALL_R01.csv` | **58** exact HOLD actor paths, category/family, component mesh/source identity and physical uncertainty reason |
| `FIXED_CASEWORK_ARCHITECTURE_PROTECTED_R01.csv` | **529** explicit casework, Generic Models, fixed accessories and specialty equipment actors with source family/mesh evidence |
| `PH_LEGACY_PLACEHOLDER_CLASSIFICATION_R01.csv` | Full **81** old PH placeholder inventory: 42 freestanding furniture ALLOW, 39 HOLD |
| `EXACT_LOOSE_FURNITURE_HIDE_ALLOWLIST_R01.csv` | The **153** Revit metadata-backed individual allowlist, independently auditable |
| `AMBIGUOUS_ITEMS_HOLD_R01.csv` | Revit metadata-backed 19 ambiguous actor holds |
| `REMOVAL_AUDIT_SUMMARY_R01.json` | Original strict source category counts and labels |
| `PHASE21_INVENTORY_PROBE.json`, `PHASE21_SUSPICIOUS_CATEGORY_PROBE.json` | Supporting original evidence, category family counts and source chair-pad pairing |
| `phase21_*.py` | Reproducible offline read-only source checks; generated files are restricted to this Phase21 folder |

**Important evidence limit:** Saved snapshot data gives `editor_hidden` and mesh-component `visible` flags, but does not independently certify all present-day **hidden in game**, world parenting, actor attachments, changed/replaced mesh, or later placed furniture. The source baseline is *not* a prehide immutable live backup. Prime must capture the current native state and verify **all** actor path/label/class/mesh/component/location identities before modifying visibility. Unlisted new loose furniture discovered at that gate must be classified separately, never hidden with a broad category/name filter.

## Exact reversible native operation for prime only (not executed)

1. **First preserve Triplex B living/kitchen style reference**: source-identified wide, medium and furniture-detail native screenshots, camera locations/FOV/exposure, existing material references and the current zone; record that basement is excluded from style authority. Source evidence has not unambiguously mapped Triplex B to North or South, so do not infer side solely from the name.
2. Prime read-only native preflight resolves all **195** actor paths in the target loaded `L_Site_M4` world. Require original interior owning level, exact `StaticMeshActor` class and label, component count/names, each mesh path, actor location within **0.5 cm** of saved source, and state preservation. Any failed match yields **HOLD**, with no partial assumption that the source actor still exists.
3. Prime creates a **new immutable live prehide JSON receipt** (full per-component visibility, actor hidden in game/editor flags, actor transform, level, mesh identity, parent/attachments, source SHA and time) and verifies its saved bytes before applying any hide. The R01 file is only a historical source baseline. The live backup must be the authoritative restoration input.
4. Apply only exact listed component visibility changes to original source actors: for each verified component, `static_mesh_component.set_visibility(False, True)`. Do not destroy actors, remove Datasmith assets, reimport or reshape geometry, change level streaming, modify materials, hide a whole category or combine meshes. Preserve parent/child state and every nonlisted actor. Make an immutable before/after receipt and restore immediately if one actor fails.
5. Validate named live readback for each target and unaffected walls, casework, appliances, lighting, plumbing, doors, glazing, and guards, plus representative all-unit screenshots and a full exact-actor census. Prime may explicitly **named-save only affected interior levels** after verification, never `Save All` or source geometry; resolve dirty state in coordination with concurrent editor work.
6. Restore using **the live prehide receipt**, per named mesh component, then readback and named-save affected levels. Do not restore all actors simply to `visible=True`; the original live state may differ from this older snapshot.

**Release status:** Offline strict classification finished. **No actor was hidden**. Remaining blockers are the prime's native current-world verification and Triplex B style capture, then the exact hide/restore transaction. Ambiguous 58 hold actors require individual review or remain visible.
