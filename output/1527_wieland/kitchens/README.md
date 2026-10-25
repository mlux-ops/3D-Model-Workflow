# 1527 N Wieland - kitchens brought up to the north triplex (2026-10-24/25)

Model: `Autodesk Docs://25-006 1527 N Wieland St/25-006 1527 N Wieland.rvt`, edited live in the owner's open
Revit 2025.4 session. **Nothing was saved or synchronised with central by Claude.** Review, then Save and Sync.

## What changed (three undo steps, in order)

| Undo step | What it did |
|---|---|
| `Kitchen 101B -> 101A mirror (Claude 2026-10-24)` | Mirror-copied 32 elements of the north triplex kitchen (101B) across the party wall x = -532.7004 into 101A, then deleted 101A's old fit-out (12 elements). |
| `Kitchen 401B -> 401A mirror (Claude 2026-10-24)` | Same for the duplex: 21 elements from 401B into 401A, 14 old elements deleted. |
| `KM 3054-1 cooktop swap (Claude 2026-10-25)` | Loaded `Miele_KM3054-1_Gas_Cooktop_R2025` (accepted 2026-10-22), placed it on the countertop face in all four kitchens, deleted the four SketchUp hob imports. |

Project warnings went from 188 to 186. The exact element ids are in `scripts/sets.json` (what was copied / deleted
and why some source elements were skipped) and in `logs/mirror_*_apply_*.json`, `logs/swap_cooktops_apply.txt`.

### 101A now has (mirrored from 101B)
In-place casework Countertop15/16/17/18/19 and Casework 4/5 (the tall oven wall, the wet-bar wall with its slab, both
island shells, the fillers), Miele H 7180 BP + H 7170 BM, Kohler Undertone + Hansgrohe Talis N (party-wall run),
Roca ROMA 700 + Hansgrohe Talis Select M54 (island), 13 Richelieu Gola channels re-hosted on the new in-place
shells, 3 Ethnicraft Osso stools, the fridge-column DWG, and the KM 3054-1 family (id 18186498).
Removed from 101A: Countertop38/51/11/12, 2 x Miele H 7270 BM, Miele KWT 6722 iS wine column, Kohler Undertone,
Brizo Odin bar faucet, Brizo Odin semi-pro + lever handle, Roca ROMA 700, the old hob SKP.
Lights (cans, Trinity pendants, Oyster sconce) were already mirrored and were left alone.

### 401A now has (mirrored from 401B)
Countertop11/12/20 + the Codex island drawer stack and pocket, Kohler Decree + Talis Select + Talis N, Kohler
Undertone + Talis N, 5 Gola channels, Thermador T48IT100NP fridge, 4 Kinnarps stools, KM 3054-1 (id 18186501).
Removed: Countertop103/107/118, Thermador PCG486WD rangetop, old T48 fridge and stools, Kohler Decree/Undertone,
3 Brizo Odin faucets + lever handle.

### Cooktops
| Kitchen | Instance | Host | Front faces |
|---|---|---|---|
| 101B | 18186492 | Countertop30 slab | +X (room) |
| 401B | 18186495 | Countertop92 | +X (room) |
| 101A | 18186498 | Countertop16 | -X (room) |
| 401A | 18186501 | Countertop12 | -X (room) |

### Upper cabinets: two-material layout (2026-10-25, later session)
Undo steps `Fluted upper bands (Claude 2026-10-25)` and `Paint fluted bands`. The north triplex uppers are a
Cabinet Wood Veneer run with a fluted (grooved) top band over flat light lift-up doors. The duplex uppers were a
single flat Cabinet Light Wood face, so the band was added as new geometry: four DirectShapes (Casework, painted
Cabinet Wood Veneer, 1/2 in plate + 1/2 in ribs at 1 in pitch) on the top 2.15 ft of each upper run:
18186748 401B cooktop wall, 18186749 401B sink-wall upper, 18186750 401A cooktop wall, 18186751 401A sink-wall upper.
The doors below stay Cabinet Light Wood. The two small sink-wall upper boxes (Countertop95 / Countertop20) have no
material of their own and could not be painted through the API; they still read light grey. Mudroom, vanity and
foyer uppers were inventoried (`logs/uppers.txt`) and left alone. Check images: `evidence/CHECKCAM_ELEV_401B_N_after2*`,
`CHECKCAM_401B_after*`, `CHECKCAM_401A_after*`.

### Full cabinet material scheme (2026-10-25, later session)
Undo step `Cabinet material scheme (Claude 2026-10-25)`. Scheme from 101B: tall = Cabinet Wood Veneer, base =
Laminate, Linen, Glossy, uppers = Cabinet Light Wood + fluted veneer band, island body = veneer (101B's island is
veneer), island top = Countertop. Applied in 401B and 401A by face painting (`scripts/apply_scheme.py`, which
paints in-place faces through the face reference's element id). Where one in-place face spans both tall and base
(cooktop-wall run), the face is laminate and the tall fronts carry 1/2 in veneer door panels: DirectShapes
18186801 / 18186802 (401B), 18186803 / 18186804 (401A). Sink-wall base cabinet, island and island drawer stack
painted directly. Checks: `evidence/*_scheme*`.

### Tall sides, fridge cut-outs, 3/32 in seam reveals (2026-10-25, later session)
Undo steps: the paint step inside `Cabinet material scheme`, then `Cabinet seam reveals 3/32 in (Claude 2026-10-25)`
once per unit. Every side face of the cooktop-wall tall run is veneer (`scheme_sides.json`). The seam layout came
from the division lines the in-place families already carry; each seam is a 3/32 in x 3/4 in void cut
(`families/CLAUDE_Gap_Void_V_R2025.rfa`, `_H_`) where Revit accepts it, and a flush 3/32 in `Laminate, Black`
DirectShape strip where it refuses ("Can't cut instance out of its host": island front, upper door divisions,
tall/base boundaries). 401B: 33 cuts + 18 strips; 401A: 29 cuts + 22 strips. The Thermador T48 fridge models
(15414257, 18183130) were deleted after their door and drawer outlines were cut into the veneer run.
Checks: `evidence/*_seams*`.

### Tall-cabinet door panels split at the seams (2026-10-25, later session)
The stove-wall tall fronts carry veneer DirectShape panels, which hid the seams cut into the face behind them.
`scripts/tools/split_panels.py` now splits those panels at the family's seam lines with a 3/32 in gap between
pieces: 401B 18190261-18190271 (7 left + 4 right), 401A 18190303-18190313; the single panels 18186801-18186804
were deleted. Checks: `evidence/*_panels*`.

## Checks done
- `scripts/collect.py` after the mirrors: every 101B/401B fit-out element has a same-family twin at the mirrored
  position in 101A/401A; the only unmatched target elements are the ones deliberately kept (a ceiling slab
  `Generic Models 7` and a 4 in post `Casework 3`).
- `scripts/verify_cooktops.py`: four instances, facing vectors as in the table, no SKP hob imports left.
- Visual: `evidence/CHECKCAM_101A*.png` and `CHECKCAM_401A*.png` are the designer's "Interior Room Reference"
  cameras mirrored into the south units, beside `CHECKCAM_101B_source` / `CHECKCAM_401B_source`.

## Not done / for your decision
- **Blanco sink**: no Blanco family exists on this machine (443306 Inteos was NEEDS_USER in the 2026-10-02 delivery and
  was never packaged; the Precis 21 in. on sheet ID1.0 was never built). Island sinks stay Roca ROMA 700 (1st floor)
  and Kohler Decree (4th floor).
- **Duplicates in the guide kitchen 101B, not copied**: a second Talis Select M54 (18072441) on top of 18058325; eight
  extra fridge DWG instances (16506359-16506366) at the same origin as 16506358. The second island shell Countertop104
  (18058221) *was* copied because the island Gola and faucet are hosted on it. Say the word and I delete the
  duplicates in 101B as well.
- 401B was used as the guide for 401A and was not changed itself.
- The fridge columns remain a DWG import (no family built for that SKU); the other PASS appliances in the Drive
  package (G5051SCVi dishwasher, H7280BP, KFMC3858FD, KWTUS7172F, T42IT100NP, PODMC301W) are not placed because the
  guide kitchen does not show them.

## Tooling left in place
`E:\pyRevit Extensions\KitchenTools.extension\startup.py` adds `GET /kitchen-tools/ping` and
`POST /kitchen-tools/exec` to the pyRevit routes server (localhost:48884). Exec only runs `.py` files under
`output\1527_wieland\kitchens\scripts`. Delete the folder and Reload pyRevit to remove it.
`scripts/tools/run_in_revit.py <script> [json]` posts a script; `tools/reload_pyrevit.ps1` reloads pyRevit by UI Automation.
