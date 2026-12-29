# Fixture modeling and review

Start with [agent instructions](../AGENTS.md) and [fixture defaults](../WORKFLOW.md). Use this sequence for a new family, a finish extension or a markup revision. Keep the [review record](FIXTURE-REVIEW.md) with the job. For requested BOB work, also follow [BOB delivery](BOB-FIXTURES.md). The native Revit construction, editability and material requirements continue to apply to Revit deliverables.

## 1. Establish the comparison

- Build a schedule of exact manufacturer, SKU, market, size, finish, room, quantity and approval state. Leave unknowns blank. Separate included components from props, adjacent products and separately sold accessories. Treat attached briefs as source evidence and reconcile them against the user's latest scope.
- Preserve original files. Check the source manifest and hashes when available. Record page, figure and model code for each critical anchor. Read the model header on multi-product sheets. A neighboring prep faucet can look identical at thumbnail size.
- Use explicit dimensions for physical size, the correct section for profiles and exact-finish photography for appearance. Use parts diagrams for assembly relationships. Exploded spacing and pictorial hose routes are illustrative. Label direct callouts, scaled measurements and inferences separately.
- Pick a consistent unit basis for rounded dual-unit dimensions. Verify vector scale against two independent known spans before measuring. If they disagree, check page cropping, projection and model selection. Log unresolved conflicts and their impact. Use current manufacturer templates for fabrication.
- Define origin, host plane, forward direction and pivot axes. Distinguish reach from the swivel axis from reach relative to the mounting center. A sink opening can be centered left to right and offset front to back.

## 2. Build a representative variant

Group SKUs by verified shared geometry. Check control side, length, handedness, spray head and attachment details before grouping. Maintain a separate approved material key for each real finish. One geometry revision can feed several finishes, and one finish can feed several families.

| Detail | Construction and inspection |
| --- | --- |
| Bars and holders | Check the wall plane in section. Keep the rear bearing surface flat where shown. Match outer rolls and inner fillets independently. Check both faces of every recessed joint under grazing light. Confirm coplanar rail and return faces where called out. |
| Hooks and levers | Trace front and side profiles together. Use independent edge radii and a tangent root blend. Check for unintended tapers, angled tips, flat backs, cap bumps and bevels that shorten the silhouette. Rotate around the actual valve axis to match a photographed pose. |
| Faucets and showers | Solve straight tangents and individual bend radii from reach, apex, outlet height and spray angle. Check the flared connection, selector side, docking seam and nozzle recess. Keep moving components separable. Inspect the underside. |
| Basins | Build the rim, wall draft, each ledge, bottom cove, pitched floor and pressed opening from plan and section. Check the first and last ledge independently. Model a through-opening even when drain hardware is excluded. |
| Removable components | Model actual lips, support faces, rounded rack ends, perforations and hand clearances. Test seating against the sloped face. Check an accessible removal order and show hidden pieces in a separate view. |
| Branding | Use the exact visible mark, proportions, border and orientation. Conform curves to the host with enough subdivisions to preserve letter counters. Check at final size and zoom for gaps, faceting, mirrored text or overlapping surfaces. |

For native Revit, express the shape using editable forms, profiles, reference planes and parameters. Flex representative sizes, verify Edit Family or Edit Sketch and check the chosen host. Keep the native evidence alongside rendered evidence.

## 3. Separate camera error from shape error

1. Lock drawing anchors. Match the source pose, projection, azimuth, elevation, distance, field of view and optical center. Photograph framing may be off-center. A drift that grows along a straight stem is a reason to check perspective before bending geometry.
2. Match scale uniformly and register landmarks. Compare the native render and source at equal size. Exclude props and shadows consistently. For opaque backgrounds inspect the mask edges manually. Keep the original images beside any diagnostic overlays.
3. Overlay source-only and render-only regions in different colors. Optional silhouette IoU equals intersection area divided by union area. Record crop, mask and view. A high score can coexist with a missing switch, wrong underside or visible seam. There is no universal acceptance threshold.
4. Inspect matched crops at 200–400% plus a reverse view, a section or orthographic view and a grazing-light view. Render fresh close-ups when the crop lacks pixels. Resolve geometry before changing the appearance.
5. Treat a repeated markup as a reopened defect. Locate the precise edge on the current export, identify why the earlier edit missed it, and save a before/after from the same camera. Retest the neighboring faces and list every affected SKU.

## 4. Match finishes across families

Use one verified recipe per shared finish, including across AXOR and hansgrohe where the finish mapping is confirmed. Record base color and color space, metallic response, roughness, anisotropy, normal strength, physical UV scale, grain direction and texture hashes. Similar names alone do not establish equivalence.

Compare identical flat and cylindrical witness surfaces under one fixed neutral environment, exposure and tone mapper. Compare actual parts beside each other under that same setup. Inspect bright returns, midtones, shadow hue and grain at real size. Verify grain around bends and transitions, seams, tiling and normal orientation. A dull shower head can result from lighting, wrong UV scale, missing maps or roughness drift. Isolate each in turn.

Use a separate photo-matched lighting setup for the catalog comparison. Move broad lights and dark flags to reproduce reflection width. Keep the shared recipe fixed. Save both setups and identify which was used. A finish change requires reviewing every consuming SKU in scope.

## 5. Propagate and release

Complete the representative correction and its close-up checks before rebuilding siblings. Compare geometry and material signatures separately. For a finish-only revision preserve geometry, transforms and component names. For a geometry-only revision preserve material bindings. Compare frozen file hashes before and after. Keep approved releases intact and put explicitly requested exceptions in new copies.

Run the [review checklist](FIXTURE-REVIEW.md) on actual exports. Mark missing evidence as pending. An agent's successful technical check does not confer owner approval.
