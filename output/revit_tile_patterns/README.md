# Revit model patterns: Riad Turron 24x24, Medina Fes and Medina Ifrane 16x16

Revit MODEL fill patterns (`.pat`, stack bond), one per tile, matching the texture maps built 2026-11-13. Lines sit on the joint centres.

| file | pattern name in Revit | units | grid | matches maps in |
|---|---|---|---|---|
| `Riad_Turron_Honed_24x24_Model.pat` | Riad Turron Honed 24x24 - Stack, 23-15/16in tile + 1/16in joint = 24in grid | inch | 24" x 24" | `output/riad_turron_honed_24x24/` |
| `Medina_Fes_16x16_Model.pat` | Medina Fes 16x16 - Stack, 160mm tile + 2mm joint = 162mm grid | mm | 162 x 162 mm (6-3/8") | `output/porcelanosa_medina_fes_ifrane_6x6/` |
| `Medina_Ifrane_16x16_Model.pat` | Medina Ifrane 16x16 - Stack, 160mm tile + 2mm joint = 162mm grid | mm | 162 x 162 mm (6-3/8") | same; also use it, or the Fes one, for the mix |

Full paths:
- `E:\Claude\3D-Model-Workflow\.claude\worktrees\terrazzo-tile-maps-1db81a\output\revit_tile_patterns\Riad_Turron_Honed_24x24_Model.pat`
- `E:\Claude\3D-Model-Workflow\.claude\worktrees\terrazzo-tile-maps-1db81a\output\revit_tile_patterns\Medina_Fes_16x16_Model.pat`
- `E:\Claude\3D-Model-Workflow\.claude\worktrees\terrazzo-tile-maps-1db81a\output\revit_tile_patterns\Medina_Ifrane_16x16_Model.pat`

The joint widths are assumptions carried over from the maps: 1/16" for Turron, 2 mm for Medina. Neither manufacturer states one. A model pattern draws joint centrelines, so the joint width does not change the line spacing; only the module does.

## Loading in Revit

1. Manage > Additional Settings > Fill Patterns. Set Pattern Type to **Model**, then New.
2. Choose **Custom**, Import, and pick the `.pat` file. Select the pattern name from the list.
3. Import scale **1.0**. The file declares its own units (inch or mm), so the grid comes in at real size. Check that the dialog preview reads 24" (Turron) or 162 mm (Medina) before OK.
4. In the material, open the Graphics tab and set Surface Pattern > Foreground > Pattern to the imported pattern. Use the same material that carries the colour and normal maps.

## Lining the pattern up with the textures

- The pattern origin and the texture origin are the same physical point: a joint-centre crossing at the maps' top-left corner. The texture Sample Size is a whole number of modules: Turron 8'-0" x 4'-0" = 4 x 2 tiles; Medina 2592 mm = 16 x 16 tiles. So once one joint lines up, every joint lines up across the whole surface.
- On a placed wall or floor, Tab-select a pattern line and use **Align** to snap it to the face edge or the setting-out point.
- Check the texture against the pattern **in a model view** (Realistic elevation or 3D), not in the Material Editor's Graphics > Surface Pattern > **Texture Alignment** dialog. On 2026-11-13 that dialog's small preview showed the Medina pattern lines a few percent off the texture joints. Straight-on exports of every painted wall in the live model showed them coinciding (`live_fix/`). Dragging the texture in that dialog changes the material's texture offset, and would move the texture off the pattern on every wall. If a model view really is off, adjust Texture Editor Offset X / Y. The texture's joint centre sits exactly at the image edge, so offset only to match the setting-out point, never by whole modules.
- Medina's maps have slightly irregular tile edges. The joint centres stay on the straight 162 mm grid, so the pattern lines still run through every joint.

## Checks (`source/pattern_check.json`, from `source/make_patterns.py`)

- **File format:** re-read from disk. One `;%UNITS=` header, one pattern, `;%TYPE=MODEL` directly under its name, line families `0,0,0,0,s` and `90,0,0,0,s`, ASCII with CRLF line endings. Same structure as the delivered Vendome 47x47 pattern.
- **Alignment against the delivered 16-bit bump maps:** every pattern line runs on grout along its length (Turron 99.9%, Medina 100%; the 0.1% is grout-texture noise crossing the threshold). Every grout joint column and row in the maps lies within half a joint of a pattern line, with none offset (Turron 4 x 2 joints, Medina 16 x 16).
- **Not done:** loading the files in Revit's Fill Patterns dialog. The Revit API has no `.pat` import, and the dialog needs the user interface. If the import preview shows anything other than the stated grid, the file is at fault, not the settings.
