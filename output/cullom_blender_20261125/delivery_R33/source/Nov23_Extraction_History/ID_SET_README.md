# 2300 W Cullom (26-030) - Interior Design Set, 11x17 (rev C, Hilltop format)

Generated 2026-11-22 by `id_build.rb` (SketchUp 2024 + LayOut Ruby API). The ID set goes in front of the TK trade set, which is not rebuilt here.

Rev B copies the sheet FORMAT of the 35 Hilltop interior package: series numbering, per-room concept and elevation sheets, and schedule columns. All content is Cullom's own.

## Files
- `2300 Cullom - ID Set 11x17 - 2026-11-22 rev C.layout` / `.pdf`: the current set, 61 pages.
  - Rev B (`... rev B.layout/.pdf`) and the rev A files (`... 2026-11-22.layout/.pdf`, 37 pages, ID-xxx numbering) are superseded and kept for reference.
- `schedules\*.csv`: **the single source of truth for every product, finish and quantity.** The ID set and the trade-set generator both read these files.
  - Columns: `tag, floor, location, rooms, areas, image, product, manufacturer, size, qty, finish, supplier, notes`.
  - `floor` is one of ALL / LL / 1F / 2F / RF / EXT.
  - `rooms` holds room-sheet keys (A.01 ... C.04), separated by `;`; `*` means every room.
  - `areas` holds Revit FIN room names, separated by `;`. These names drive the area tags on the F/E plans.
  - `image` is either `swatch:<file in schedules\swatches>` or `rgb:r,g,b`.
  - Encoding is UTF-8 with BOM.
  - To change a selection, edit the CSV and re-run the build.
- The schedule files:
  - `01_paint_wall_finish.csv`
  - `02_stone_tile_flooring.csv`
  - `03_millwork_finishes.csv`
  - `04_trim_door.csv`
  - `05_hardware.csv`
  - `06_lighting.csv`
  - `07_plumbing.csv`
  - `08_mirrors.csv`
  - `09_appliances.csv`
  - `10_electrical.csv` (feeds E.01)
- `schedules\swatches\`: textures exported from the SketchUp model materials:
  - oak chevron
  - white oak
  - Taj quartzite
  - marble large-format
  - bronze
  - generated for rev C: `oak_herringbone_tex.png` / `oak_herringbone.png` (herringbone, 3.5 x 21 in planks as drawn; plank size TBD), `tile_24.png`, `tile_mosaic.png`
- `id_build.rb`: the build script. The source model is the single constant `ID_BASE`.
- `run_id_build.ps1`: run `powershell -NoProfile -ExecutionPolicy Bypass -File run_id_build.ps1 [-Base <copy of live model.skp>]`. It takes about 12 minutes.
  - It copies the base to `id_source.skp` (a working copy that holds the scenes), then runs SU 2024 via `id_start.rb`.
- `revit_finfloors.json`, `revit_rooms.json`: read-only Revit dumps.
- `id_geo.json`, `id_out.txt`: measured geometry and the build log.

## Sheet index (61 pages)
| Sheet | Title |
|---|---|
| G.00 | Cover |
| G.01 | Sheet index, series key, code prefixes, general notes |
| G.02 | Material palette (model-material swatches + supporting finish chips from the CSVs) |
| R.01 - R.09 | Renderings (Lumion r16) |
| F.01 \| 01-03 | Ceiling + lighting plan (RCP): ceiling height sampled from the model + PT-02 + LT tags per area; LL / 1F / 2F |
| F.02 \| 01-03 | Furniture plan: furniture as modeled, room names, built-ins list |
| F.03 \| 01-03 | Flooring plan: material fills, Revit IDs, pattern + products, TR-01 transition marks |
| E.01 \| 01 | Electrical + low-voltage legend (10_electrical.csv) + notes |
| E.01 \| 02-04 | Electrical + lighting plan: EL / LC tags per area |
| A.01 \| 01/02 | LL rec room: concept + key notes / millwork + interior elevations |
| A.02 \| 01/02 | LL spa |
| B.01 \| 01/02 | Entry + gallery |
| B.02 \| 01/02 | Living |
| B.03 \| 01/02 | Dining |
| B.04 \| 01/02 | Kitchen + pantry |
| B.05 \| 01/02 | Powder |
| C.01 \| 01/02 | Primary bedroom + closet |
| C.02 \| 01/02 | Primary bath |
| C.03 \| 01/02 | Bath 2 |
| C.04 \| 01/02 | Bath 1 |
| S.01 \| 01 | Paint + wall finish schedule (9 rows) |
| S.02 \| 01-04 | Stone, tile + flooring schedule (47 rows) |
| S.03 \| 01-02 | Millwork finishes schedule (19 rows) |
| S.04 \| 01 | Trim + door schedule (14 rows) |
| S.05 \| 01 | Hardware schedule (9 rows) |
| S.06 \| 01 | Lighting schedule (20 rows) |
| S.07 \| 01-02 | Plumbing fixture schedule, by room (22 rows) |
| S.08 \| 01 | Mirror + glass schedule (10 rows) |
| S.09 \| 01 | Appliance schedule (8 rows) |

Series letters: A = basement, B = 1st floor, C = 2nd floor. D = roof (doghouse + main deck) is reserved; there are no interior room sheets for it yet. Owner 11/22: the main-deck pergola is replaced by a covered roof extending from the doghouse, with 2 open sides (new rows LT-23 + EL-HTR, both proposed); the garage-deck pergola stays. The renderings pre-date this change.

Each room `| 01` sheet has:
- an enlarged plan with an A-D elevation key and Revit finish tags
- a concept image: a Lumion render, or a SketchUp cutaway where there is no current render
- a room data block
- KEY NOTES for the trades, grouped by category: general, floor/tile/stone, walls + ceilings, base/trim/doors, millwork, plumbing, lighting, hardware, mirrors/glass, appliances, electrical. Each note is generated from the CSV rows whose `rooms` include that sheet.

Schedule columns follow Hilltop: TAG / LOCATION / IMAGE / PRODUCT + MANUFACTURER / SIZE / QTY / FINISH / SUPPLIER / NOTES.
- Rows are grouped in floor bands; plumbing is grouped by room.
- A yellow "require owner approval" bar runs across the top.
- TBD text is shown in bronze.

## Owner decisions applied (11/22)
- Powder floor is tile T-01, at the 11/22 model position (`OVR` in `id_build.rb`).
- Entry hall is encaustic-look tile T-11. Revit FL-06 is to be revised.
- 7" painted base FC-01 throughout.
- Bath mapping: spec "hall bath" = Bath 2 (C.03); spec "Bath 3" = Bath 1 (C.04).
- The helix stair runs LL to roof.
- Built from `base_1122b.skp`.

## Rev C changes (owner 11/22)
- **Oak floors are HERRINGBONE.** The FL rows, G.02 and the F.03 / key notes are updated. The SketchUp material "Finish White Oak Chevron" keeps its name and chevron texture in the live model; the build re-textures it to herringbone in the working copy only.
- **Tile floors show as tile.** Where a Revit tile FIN area (baths, powder, laundry, spa, entry) has a non-tile model floor, the build lays a tile face 1/4" above the floor in the working copy, and logs it as `TILE ...` in `id_out.txt`.
- **Ceilings per owner:** 1F 8'-11 7/8", 2F 9'-0", LL = model value capped at 8'-11 7/8" (`OWNCLG`). Applied to the F.01 tags (marked *), the room data blocks and the elevation dims.
- **Powder location per SketchUp** (governs). Revit will be updated to match. The FL-09 back-hall fill is suppressed on F.03.
- **Section poché is solid black** on all plan and elevation cuts.
- **Escape fix:** no literal backslash-u escapes left in the script or CSVs. S.07 now reads "Plumbing fixture schedule – by room".
- **Main roof deck:** the pergola is replaced by a covered roof (see above).
- **LL laundry (owner 11/22):** side-by-side washer + dryer and a 24" sink replace the stacked LG WashTower (AP-10, new PF-15). Dryer exhaust via chase DV-1 + booster fan; heat-pump dryer is the alternate.
- **Sunken entry (owner 11/22):** 1 riser down, 6-7/8". Entry tile T-11 on thinset over an uncoupling membrane.
- **LL Bath 3, "LL Option 3" (PROPOSED, awaiting owner OK):** draft rows only: PF-20 to PF-22, SA-02 (6'x5' sauna, N corner, glass door), T-12, TW-06, ST-05, GL-03, MR-03. Double vanity ~65", 36x60 shower, separate WC. Plans and elevations still show the current model layout.
- **Tile overlay clip** samples walls at 3'-0", 5'-0" and 7'-0" and takes the most-hit face, so tile runs wall to wall.

## Open items
1. **Oak pattern: CLOSED.** Owner 11/22: herringbone. The model texture is still chevron; the spec and Revit already say herringbone. Plank size and run direction are TBD.
2. **Revit to revise:**
   - FL-06 changes to T-11.
   - Revit will be updated to match the SketchUp powder location (handled by the Revit session).
   - FL-10 / FL-11 pre-date the 11/22 core.
   - The foyer FIN box does not match the modeled encaustic area: the tile in SU sits partly over Revit FL-05 (coat closet). See F.03 | 02.
3. **Proposed tags new in this set** (each is noted "Tag ... proposed" in its CSV), to confirm:
   - Lighting: LT-10, LT-15, LT-20, LT-21, LT-22, LT-23
   - Stone + flooring: ST-04, FL-22
   - Doors + trim: DR-04, DR-05, DR-06, FC-02, FC-03
   - Hardware: HW-02 through HW-07, HR-01
   - Millwork: MW-11, MW-12, CL-02, CL-03, CL-04
   - Plumbing: PF-10, PF-13, PF-14
   - Mirrors + appliances: MR-02, AP-10
   - all EL- device groups (incl. EL-HTR)
4. **Transitions.** TR-01 marks are computed where Revit FIN floors of different material meet. Only two were found: LL rec/laundry and 1F foyer/living. Tile rooms behind doors (baths, powder) do not touch the oak FIN boxes in Revit, so no mark is drawn there. The note on F.03 covers every change of material.
5. **Ceiling heights** are per owner 11/22 (1F / 2F); LL is the model value capped at 8'-11 7/8". Revit to match.
6. **Renders.** Primary suite (C.01/C.02) images are SD+ V1 from 11/15. No current renders exist for entry, powder, baths 1/2 or the LL rooms; their sheets use cutaways. The r16 renders are 1920x1080.
7. **Library + window seat (MW-10)** appear in the renders but not in the budget.
8. **SU vs Revit drift (TK-001)** is not corrected.
9. **The TBD list for owner selections** is every CSV cell containing "TBD" (it can be regenerated from the CSVs).
