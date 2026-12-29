# BOB fixture production and portability

Use this guide for explicitly requested BOB visualization assets. Follow the [shared modeling guide](FIXTURE-MODELING.md) for the shape and finish review. For Revit work follow [native Revit](NATIVE-REVIT.md) and the repository's editable geometry rule. A BOB scene or GLB cannot satisfy the native family requirement.

## Source and assembly

1. Record the BOB version, available backend and working directory. Prove the toolchain with one small textured object before a batch. On a remote workstation verify the intended machine and project folder before writing. Keep credentials and machine-specific settings outside the repository.
2. Keep references, authored surfaces, candidate exports, review renders and released files in distinct locations. Use a new revision directory. Give each concurrent worker a separate scratch directory. Build shared textures once and treat them as read-only during rendering.
3. Use named parts and consistent units. A tested convention uses millimetres during construction, converted once to metres for BOB with Z up. For that convention the exported GLB uses metres and Y up with (x, y, z) mapped to (x, z, -y). Confirm with an asymmetric landmark and known length in the exported scene.
4. Use stable tangent frames for sweeps and sufficient sections around tight curves. Keep the brush direction continuous along the path. Triangulate concave caps with constrained boundaries and preserve holes. Check winding, nearly zero-area faces, self-intersections and highlight continuity. Smooth shading cannot repair a kink in the actual profile.
5. Keep placement and detail variants explicit. A faucet may have an above-deck model and a complete assembly. A sink may have an assembled workstation, a continuous bare shell and an accessory layout. Do not place two versions on top of each other.

A tested BOB 1.3.3 assembly pattern uses a named line per authored surface. Choose the smoothing angle and material from the part under review.

```text
Body = load("Body.obj") | smooth(28) | mat("Study",color=(.65,.65,.65),metallic=1,roughness=.3)
```

Keep the model recipe separate from the camera, environment and render recipe. Use distinct stems even after case folding. On Windows, generating a render called `kit` can overwrite `Kit.pipe` and unexpectedly add a camera to the next export. Use `Kit.pipe` and `Kit_review.pipe`.

## Export and inspect

Run from the SKU directory containing the relative OBJ and texture references. These examples assume the matching executables are available on the path and the scene recipe includes a camera and lighting.

```text
bob eval --strict --scene --out placement.glb model.pipe
bob-gpu-windows-x86_64 render --gpu --out comparison.png --size 1600x1800 --spp 192 scene.pipe
```

Use a supported local renderer when the GPU executable is unavailable. Record the actual backend. The example sample count is a starting point. Increase it for noisy metal close-ups. Preserve the original native render.

- Read back the GLB. Match expected node names, transforms, triangle counts, dimensions, material keys and image bindings. Check finite coordinates, valid indices, visible normals, embedded images and absence of unexpected external URIs. Inspect the imported asset in the intended viewer for material differences.
- Check individual solids for closure and consistent winding. For a continuous sheet split into named regions, first confirm matching boundary loops. Weld coincident positions on a diagnostic copy at a stated tolerance, then verify the assembled shell. Preserve authored UV seams and independent moving parts. Offer a one-piece shell when useful.
- For a basin and five independent pieces, check all 6 × 5 / 2 = 15 pairs. Use bounds for early rejection and solid intersections for remaining candidates. Record overlap volume, units, tolerance, expected contact and seating gaps. Zero overlap alone can hide floating pieces. Repeat for every bowl size and relevant arrangement.
- For speed, test one family first, cache unchanged maps by hash, parallelize independent exports and reserve high-sample renders for accepted geometry. Preserve quality checks when accelerating.

## Prove portability

Copy only the recipes, their relative dependencies, review lighting, native sources, exports and usage notes into a clean release folder. Check every referenced path including case. Avoid absolute machine paths. Include dimensions, axes, placement datum, inferred details and variant selection notes.

Extract the archive somewhere else. Set the process working directory to each extracted SKU directory. Rebuild into a separate verification directory. Compare original and regenerated hashes for deterministic builds. If bytes differ, investigate node lists, cameras, transforms, geometry and texture payloads before accepting a documented difference. Check archive integrity and transferred checksums. Record tool version, command, exit status and evidence in the [review record](FIXTURE-REVIEW.md).
