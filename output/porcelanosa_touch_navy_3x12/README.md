# Touch Navy 3"x12" (L'Antic Colonial / Porcelanosa, SKU 100333142): Revit materials, maps and model pattern

Built 2026-11-13. Folder: `E:\Claude\3D-Model-Workflow\.claude\worktrees\revit-porcelanosa-tile-materials-d54dfc\output\porcelanosa_touch_navy_3x12\` (branch `claude/revit-porcelanosa-tile-materials-d54dfc`).

Status:
- The maps, the model pattern and the four Revit materials are built and verified in a disposable Revit 2025 project.
- **The `.adsklib` is pending.** It is a Material Browser export that has no API route; the steps are below.
- Drive delivery waits on the library.

## What the product is

A gloss ceramic wall tile, 80 x 300 x 8.5 mm, not rectified, shade V4. Grout is Colorstuk Antracita.

Per the tech sheet, "each box contains flat pieces and pieces with the various textures in a random percentage". There are therefore two materials:

| material | pieces | relief |
|---|---|---|
| **Flat** | the flat pieces only | rounded edges, glaze waviness, joint |
| **Textured** | the textured pieces only, a random mix of the four textures on the manufacturer swatch | as Flat, plus the moulded texture |

The four textures are vertical combed lines, a small-square grid, dot dimples and diagonal brushed strokes. In the Textured map each appears on exactly 18 of the 72 pieces. No two touching pieces share a texture. The layout was also searched to avoid the same texture two pieces apart and repeated course sequences (`layout_grid` in `source\build_report.json`). Sources and measurements are in `SOURCE_SELECTION.md`.

**Layout: vertical stack. Pieces stand 80 mm wide x 300 mm tall in straight columns, with continuous joints both ways** (user instructions: "stacked pattern not common bond", then "use vertical stack"). Earlier half-bond and horizontal-stack builds were replaced. Each piece's moulded texture turns with the piece, so the "vertical lines" texture runs across the standing piece.

## Maps (`textures\`, all 3936 px wide x 7248 px tall, 4 px/mm, pixel-registered)

| file | format | use |
|---|---|---|
| `TouchNavy_Flat_Color.png`, `TouchNavy_Textured_Color.png` | 8-bit sRGB | colour |
| `TouchNavy_Flat_Bump16.png`, `TouchNavy_Textured_Bump16.png` | 16-bit grey | bump / height |
| `TouchNavy_Flat_Normal16_OpenGL.png`, `TouchNavy_Textured_Normal16_OpenGL.png` | 16-bit RGB | normal map, OpenGL (green = +Y up); invert green for DirectX |

**Revit Sample Size (every map): 984 mm wide x 1812 mm tall** = 38.740 in x 71.339 in, about 3'-2 3/4" x 5'-11 11/32". That is 12 pieces across x 6 rows of an 82 x 302 mm module. Enter width first, height second, in millimetres; Revit accepts `984mm` in an imperial project. Repeat on in both directions, offset 0, rotation 0.

The atlas holds 72 pieces. In a stack bond the repeats line up in exact columns and rows, so the textured layout was searched to avoid regular runs.

- **Joint 2 mm is assumed**: no source states it. The piece size is from the tech sheet.
- **Colour:** sRGB (45, 64, 78), the median of the swatch pieces. On top of that there is a ±2.5 % per-piece tone spread (assumed, because the V4 shade is not measurable from a render) and in-piece clouding from the swatch's flat pieces. Glaze is slightly darker in texture recesses and slightly lighter over the rounded edges. Grout is (58, 60, 63), assumed for Antracita.

### Relief (one height field per material, mm)

| term | value |
|---|---|
| texture relief (Textured only) | **0.45 mm** (grid 0.36 mm); 0.35 mm lost out to glaze glints in the Revit view |
| grout step (joint floor below glaze face) | 1.20 mm |
| rounded edge | 0.60 mm drop over 2.5 mm; edge wanders ±0.2 mm (not rectified) |
| glaze waviness | 0.10 mm RMS, 40-140 mm wavelengths |
| per-piece bow / tilt | up to about 0.1 mm |
| clearance, lowest face point above joint floor | Flat 0.27 mm, Textured 0.27 mm (positive) |
| bump PNG full range | 1.70 mm (both); see `source\build_report.json` |

The texture and joint depths are separate terms, so the texture was deepened without touching the joint. The moulded texture fades out over the rounded edge.

## Model pattern

`pattern\TouchNavy_80x300_VerticalStack.pat` is a MODEL pattern in mm units: horizontal lines every 302 mm and vertical lines every 82 mm, continuous. It is one pattern for both materials, because their joints share the same module lines. The Revit materials already carry it as their surface pattern, created natively with identical grids and read back after reopening.

The pattern lines sit on the joint centrelines. To register them with the rendered joints, open the material's Graphics tab > Surface Pattern > Texture Alignment once and line the render appearance up with the pattern. This is a Revit UI step; it was not tested here.

## Revit materials (in `qa\TouchNavy_QA_DISPOSABLE_R2025.rvt`; library export pending)

| material | appearance | maps |
|---|---|---|
| `Touch Navy 3x12 Gloss - Flat` | Generic: glossiness 0.92, reflectivity 0.06 / 0.9 | Flat colour; Flat bump, amount 0.3 |
| `Touch Navy 3x12 Gloss - Textured` | Generic | Textured colour; Textured bump, amount 0.3 |
| `Touch Navy 3x12 Gloss - Flat (PBR Normal)` | PBR Opaque: roughness 0.08, F0 0.04 | Flat colour; Flat normal, scale 1.0 |
| `Touch Navy 3x12 Gloss - Textured (PBR Normal)` | PBR Opaque | Textured colour; Textured normal, scale 1.0 |

Settings common to all four:
- Class Ceramic. Shading colour (45, 64, 78).
- Surface pattern `TouchNavy_80x300_VerticalStack`, grey 125.
- Manufacturer, model and URL filled in.
- Texture size 984 mm wide x 1812 mm tall on every image.

The relief slot holds one image, so bump and normal are separate materials. Use the Generic pair by default. Use the PBR pair for physically based rendering.

`source\revit_validation.json` records the checks. Revit 2025.4 built the project, saved it, reopened it, read every binding back, found zero warnings and passed all gates. `qa\grazing - 3D View - *.png` are Realistic-view exports with grazing light at a 15° altitude.

What Revit showed:
- Generic bump draws in the Realistic view. Gloss reflections break into broad wavy patches, and the textures read on the textured pieces.
- PBR normal draws more softly.
- Revit's Realistic view is not a ray-traced render; no render was run.

## Loading notes

- An ADSKLIB stores **absolute** image paths. This one will point into this worktree's `textures\` folder. If images show as missing after a worktree cleanup or on another machine, open each material's Appearance and repath the images to the package's `textures\` folder. Keep the file names.
- Use the Generic materials (bump) for the Realistic view and everyday renders, and the PBR Normal materials for physically based renderers. On another renderer, use the `_Normal16_OpenGL` map and invert green if it expects DirectX.
- To use the `.pat` file on its own: Manage > Additional Settings > Fill Patterns > Model > New > Custom > Import. The verifier parsed and checked the file, and the materials carry an API-created pattern with identical grids. Revit itself has not yet imported this file.

## Library export: owner step (2-3 minutes)

1. Open `E:\Claude\3D-Model-Workflow\.claude\worktrees\revit-porcelanosa-tile-materials-d54dfc\output\porcelanosa_touch_navy_3x12\qa\TouchNavy_QA_DISPOSABLE_R2025.rvt`.
2. Manage > Materials. In the library pane choose Create New Library, and save it in this product folder as `TouchNavy_3x12_R2025.adsklib`.
3. Select the four `Touch Navy 3x12 Gloss - ...` materials, right-click, choose Add to > `TouchNavy_3x12_R2025`.
4. Close the project without saving.

Then the library gets an archive readback, a check of whether the surface pattern survives a library load, packaging and Drive upload.

## Rebuild

From this folder, run:
1. `C:/Python314/python.exe -P source/extract_tiles.py`
2. `source/build_maps.py`
3. `source/verify_maps.py`
4. `pyrevit run <abs path>\source\build_revit.py --revit=2025 --purge`

## Limitations

- The colour and texture sources are a manufacturer render at about 1.8 px/mm. The textures are rebuilt procedurally from measured pitch and angle, not copied, and their depths are estimates. The 3D tile rule was applied: texture 0.45 mm against a 1.2 mm joint, with 0.27 mm clearance.
- No Touch brochure PDF was found; the manufacturer images and tech sheet were used instead.
- The atlas repeats every 0.98 m across and 1.81 m up. On review, the vertical-stack room-scale preview (`source\_PREVIEW_*_room_3x3.jpg`, 3.0 x 5.4 m) and the native 8 ft wall exports show no repeating column or landmark piece.
- The joint width and the per-piece tone spread are assumed.
- The page lists "Relief: No", but the product's photos show moulded textures, so the Textured material models them.
