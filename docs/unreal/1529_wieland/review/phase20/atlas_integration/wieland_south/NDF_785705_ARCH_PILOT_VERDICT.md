# 1448 N Wieland: NDF_785705 native geometry pilot

**Decision: COPY-ONLY REVISION REQUIRED.** The current facade has **zero** genuine curved, semicircular-head windows, while the 1448 source image clearly shows **three** side-by-side semicircular lower residential windows surrounded by pale stone. The current technically valid mesh is a generic 2-axis punched-window grid on the front street-facing patch. It does not pass the photographic 1448 pilot.

## Exact native evidence

- Measured source: E:/Wieland1529_site_data/phase20/nearby_detail/meshes_clean/ND_785705.json; 95 triangles, original pivot local cm [11731.81, 3151.84, -41.20]. Original envelope local X -351.46..259.89 cm, Y -1330.11..1311.86 cm, Z -100.15..1550.05 cm.
- Generated source: E:/Wieland1529_site_data/phase20/nearby_detail/meshes_facade/NDF_785705.json; 3,987 triangles, 11,961 vertices. The import receipt records one UV channel, Nanite on, originally visible=false; current editor visibility is NOT verified by that historical import receipt.
- Exact Unreal mesh asset: /Game/Wieland1529/Surroundings/NearbyDetail/Facades/NDF_785705.NDF_785705.
- Exact actor: /Game/Wieland1529/Surroundings/L_Nearby_Detail.L_Nearby_Detail:PersistentLevel.StaticMeshActor_1364.
- IDs: model county 785705; City 2025 GIS footprint 832921. City and county IDs are not interchangeable.
- Material index 0 = MI_NDF_Wall_red_brick_2_10_10_9; index 1 = MI_NDF_Roof; index 2 = MI_NDF_Metal; index 3 = MI_NDF_Glass; index 4 = MI_NDF_Frame_bronze; index 5 = MI_NDF_Trim. All reside at /Game/Wieland1529/Surroundings/NearbyDetail/Materials/ and use their same-name material-object suffix. Saved wall color tint [1.02, 0.966, 0.94] and bronze frames are inferred presentation choices, not certified photograph matches.
- Actual triangle counts by material: wall 514, roof 25, metal 0, glass 74, frame 2208, trim 1166. Saved model has 36 procedural windows + one door, total 37 openings over the entire building; not 36 windows on the street front.
- Measured top Z 1550.05 cm was preserved. A prior native geometry check passed unchanged pivot, retained 25 source roof/nonwall triangles/UVs, 37/37 glazing first-hit probes, and a nominal 180-mm recess. This is a structural technical pass, not facade photo-fidelity acceptance.

## Street frontage: exact existing controls and opening positions

The archived facade-plan describes the principal street-facing exposed patch as **602.92 cm wide**, with 798,271.06 cm² wall area, six generated rectangular openings and calculated road distance 10.46 m. The photographed front is on the source model's near-negative-Y side. The exterior face is approximately Y=-1329 cm; generated recessed glazing is near Y=-1311 cm, with glazing inward-facing horizontal normal approximately (+0.004,+1.000). That normal is the winding direction, not the street-facing exterior direction. Source overall footprint spans 611.35 cm in local X; keep measured XY and roof Z.

At that street frontage, extracted material-3 glazing quads have the following *local coordinates*, approximate to 0.01 cm:

| Generic native feature | X center (cm) | Local Z sill-to-head (cm) | Width / shape |
|---|---:|---:|---|
| Ground rectangular door | -200.13 | 5.00–310.01 | 105 cm, flat top |
| Ground rectangular window | +101.33 | 93.00–278.00 | 135 cm, flat top |
| Next level windows | -200.13 and +101.33 | 480.52–665.52 | each 135 cm, flat tops |
| Upper level windows | -200.13 and +101.33 | 868.03–1053.03 | each 135 cm, flat tops |

Upper recessed/angled geometry additionally contains two window rectangles at Z 1255.54–1417.88 cm; it cannot be treated as the verified rooftop parapet design. **All 37 material-3 glazed openings throughout the generated mesh consist of exactly two triangles and four distinct corners**, with two flat top vertices; there are **zero curved glass arches**. The builder creates openings with shapely.box and flat lintels (nearby_facade_build.py lines 234–280), without any arch construction algorithm.

## Source photo observations and uncertainty

The original private 1448 source is Zillow image 1448_N_Wieland_zillow_c4a90dfe81.jpg, 1536×1080 pixels, SHA256 c4a90dfe81fe4cda143959df61a128c5547ff7599d99ec1e00eed31756e01b4a. The **1448** number is visible on the center townhouse; 1446 and 1452 are separate buildings at left and right. On 1448, exactly **three** stone-trimmed semicircular windows occur together above the garage at the first raised residential elevation. Also visible: red brick facade, pale stone arch jambs/belt courses, recessed entry and raised stair on **the viewer's right**, sunken garage, dark iron fence/guard, upper rectilinear windows and a shaped upper masonry crest. The photo shows shape and order, but does **not** certify 2026 current condition or supply surveyed arch diameters, sill Z, doorway width, parapet peak or stair rise; tree branches interrupt the upper view. Source-image rights are uncleared.

Do not equate the generic procedural OSM four-storey split (387.51 cm each) with verified elevations in the photograph. The generic front has only **two** window axes, whereas the photographed first raised level has **three** arched axes; its doorway is on the viewer's right, which cannot be assigned to an exact local X without confirming camera orientation relative to facade X. The current front grid should be replaced on a copy rather than merely decorating its existing two windows with curved lintels.

## Copy-only revision recipe for prime

1. **Copy and identify** native NDF_785705 to a distinct candidate mesh, with a new actor and material instances. Preserve original source ND_785705, source XY footprint, pivot, party-wall interfaces, all measured roof/mast triangles and UVs, and top local Z **1550.05 cm** exactly. Reconcile county 785705 against City 832921/PIN before switching visibility. Keep current arrangement in all surroundings variants until the new copy is independently accepted.
2. **Select the true front face** using the exposed 602.92-cm-wide street-facing patch, near source local Y=-1329 cm (outward approximately negative Y). Isolate that facade from other 1448 side/rear patches and neighbors 1446 and 1452. The existing main front generic glass plane is Y~-1311 cm; do not transform all 37 openings.
3. **Rebuild this front wall's cut-outs** with three distinct adjacent semi-circular-head residential windows at the raised level. Use a compound profile with straight jambs and a true upper semicircle: for each clear width w, the semicircular arc radius is w/2. Recommend 24 arc segments per half-circle for nearby street views, and wall triangulation after subtraction of curved aperture polygons. Extend 180 mm wall reveals to the curved arch, and create curved-top recessed glazing and frames with proper winding/UVs. No flat brick strip may remain across an arch crown.
4. **Build three real pale-limestone arch rings**, not a flat arch photograph or material imitation. Connect parallel inner/outer curved half-circle profiles with segmented ring triangles; form matching stone jambs, sill/base and horizontal band courses with a material distinct from red brick. Existing trim slot 5 is available for material assignment on the copy. Bind seamless color/diffuse maps and verify brick dimensions and stone under neutral and grazing light. Do not include the Zillow pixels in UE/material exports.
5. **Fit actual bay positions to measured constraints.** Full frontage flat patch is 602.92 cm, but the image does not dimension the three arch centerlines/widths, spring height or sidewalk Z. Request a verified front elevation or prime's exported actor/camera/grade measurements to determine their exact local coordinates. If working within the owner's already authorized inferred-detail scope, use a review-only three-bay layout inside the measured patch with every dimension explicitly labeled inferred; never claim photo-derived absolute measurements. Do not change roof top or footprint to force photo perspective.
6. **Restore architectural sequence:** garage beneath raised three-arch room level, a separate recessed right entry, stair/cheek walls, dark perimeter guard/fence, upper rectangular window tiers, stone belts and visible roof crest detail as supported. Exact garage/stoop/courtyard grade and projection are held for survey/sidewalk review. Keep openings out of source party walls and avoid overlapping the neighboring building.
7. **Accept only after new numeric and native checks:** exactly 3 genuine lower semicircular arch apertures and 3 pale stone arch rings in the visible *street* elevation; verify their local centerline and actual radii, distinct curved-top Z vertices, glazing-recess depths, no source wall obstruction, no inverted/degenerate triangles, top/pivot preserved, complete roof UV identity, correctly bound materials, correctly suppressed original copy/variant overlap, no sidewalk collisions. Review matched street-eye, oblique and raised camera views privately against the source photograph. Record both photo-inferred and physically measured dimensions separately.

**Verdict:** The batch NDF_785705 mesh does **not** already contain the distinctive three stone semicircular windows. Revise on a copy. Only the **three-arch count, order, pale stone framing, raised right entry, garage and guard** are photo observations; exact physical placement remains a measurement/visual QA hold. No live Unreal calls or edits outside this worker folder were used.

Audit artifacts: audit_native_1448.py produces audit_1448_native_evidence.json with source and generated mesh SHA256, source/control bounds, exact import actor/asset, material counts and geometry, and individual 37 glazing quadrilateral coordinates.
