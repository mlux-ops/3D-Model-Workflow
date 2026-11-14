# Touch Navy 3"x12": bump and normal maps with model pattern

L'Antic Colonial / Porcelanosa Touch Navy, SKU 100333142: gloss ceramic, 80 x 300 mm pieces, **vertical stack** (pieces standing, straight joints both ways). Joint 2 mm, assumed.

This package holds maps and patterns only. It contains no `.adsklib`; as you asked, the maps and patterns are the deliverable.

## Files

| tile | colour (8-bit) | bump (16-bit grey) | normal (16-bit, OpenGL) |
|---|---|---|---|
| **Flat** (flat pieces) | `textures/TouchNavy_Flat_Color.png` | `textures/TouchNavy_Flat_Bump16.png` | `textures/TouchNavy_Flat_Normal16_OpenGL.png` |
| **Textured** (lines, grid, dots and brushed-stroke pieces, mixed) | `textures/TouchNavy_Textured_Color.png` | `textures/TouchNavy_Textured_Bump16.png` | `textures/TouchNavy_Textured_Normal16_OpenGL.png` |

Model pattern for both tiles: `pattern/TouchNavy_80x300_VerticalStack.pat`. It is a MODEL pattern in mm, with horizontal joints every 302 mm and vertical joints every 82 mm.

## Revit settings, the same for every map

| setting | value |
|---|---|
| Sample Size | **984 mm wide x 1812 mm tall** (about 3'-2 3/4" x 5'-11 11/32"); type `984mm` / `1812mm` |
| Offset / rotation | 0 / 0 |
| Repeat | on, both directions |

| slot | Generic appearance | PBR (Opaque) appearance |
|---|---|---|
| Colour | Image = `_Color.png` | Color image = `_Color.png` |
| Relief | Bump = `_Bump16.png`, amount **0.3** | Relief / Normal = `_Normal16_OpenGL.png`, type Normal, scale **1.0** |
| Finish | Glossiness 0.92 | Roughness 0.08 |

Revit's relief slot takes one image. Use the bump map in Generic and the normal map in PBR. Outside Revit, invert the normal map's green channel if the renderer expects DirectX.

**Pattern:**
1. Load the pattern: Manage > Additional Settings > Fill Patterns > Model > New > Custom > Import `TouchNavy_80x300_VerticalStack.pat`.
2. Set it as the material's Surface Pattern (foreground).
3. Use Texture Alignment once to line the rendered joints up with the pattern lines.

## Relief, from the height field

- Texture 0.45 mm deep (grid 0.36 mm).
- Joint floor 1.2 mm below the glaze face.
- Rounded edge 0.6 mm drop over 2.5 mm.
- Glaze waviness 0.10 mm RMS.
- Lowest face point 0.27 mm above the joint floor.

The bump map's full black-to-white range is about 1.70 mm.

## Checks done

- **Maps:** an independent verifier passes (`qa_evidence/map_validation.json`). It checks bit depth, whole-module size, seamless wrap, unit normals and OpenGL signs, joints on the pattern lines, and the `.pat` geometry.
- **Revit 2025:** built these maps into materials in a test project, saved, reopened and read back every binding, size and the pattern, with zero warnings (`qa_evidence/revit_validation.json`). Realistic-view exports are in `qa_evidence/`.

## Not verified, and assumed

- The textures are procedural, rebuilt from the measured pitch and angle on the manufacturer's swatch. They are not scans, and their depths are estimates.
- The joint width and the per-piece tone spread are assumed.
- No ray-traced render was run.
- `TECHNICAL_NOTES.md` has the full method and sources.
