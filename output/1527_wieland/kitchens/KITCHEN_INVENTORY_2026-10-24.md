# 1527 N Wieland - kitchen inventory, 2026-10-24

> State **before** the 2026-10-25 edits. See `README.md` in this folder for what was changed afterwards
> (101A and 401A mirrored from 101B / 401B, KM 3054-1 family in all four kitchens).

Read live from the open cloud model `Autodesk Docs://25-006 1527 N Wieland St/25-006 1527 N Wieland.rvt`
through RevitMCP (read-only calls; nothing was modified, nothing synced). Model coordinates are
project feet. Angle to True North is 270 deg, so true north is model -X: **unit B (lower x) is the
north unit, unit A (higher x) is the south unit.**

## The four kitchens

| Room | Level | Unit | Centre (x, y) | Documented on sheet |
|---|---|---|---|---|
| 101B KITCHEN (id 15880157) | 1ST FLOOR (z 6.67) | **Triplex north** - the guide | (-545.6, 191.7) | ID1.0 TRIPLEX KITCHEN PLAN AND ELEVATIONS (plan 11456729, N 12076863, S 12076844, E 12076881, W 12076872, island 12544859 / 12545423) |
| 101A KITCHEN (id 15880154) | 1ST FLOOR | Triplex south | (-519.8, 191.7) | none |
| 401B KITCHEN (id 15925329) | 4TH FLOOR (z 38.67) | Duplex north | (-540.2, 190.2) | ID1.1 DUPLEX KITCHEN PLANS AND ELEVATIONS (plan 12548485, elevations 12558516 E, 12578019 S, 12578028 W, 12578037 N, island 14347656 / 14347752) |
| 401A KITCHEN (id 10765461) | 4TH FLOOR | Duplex south | (-527.3, 191.8) | none |

The unit-B kitchens mirror the unit-A kitchens about x = -532.7 (party wall).
Kitchen envelope used for the element search: x -556..-510, y 178..203.

## Triplex north (101B) - what is in the model

### Casework (all in-place families; centre = bounding-box centre, size = ft)
| Element | id | Centre | Size (x, y, z) | Reads as |
|---|---|---|---|---|
| Countertop101 | 12288086 | (-538.2, 190.5, 11.7) | 2.18 x 17.57 x 10.0 | Tall wall of cabinets on the party-wall side (ovens / fridge columns wall, the ID1.0 "N" elevation) |
| Countertop46 | 16038629 | (-552.5, 189.9, 11.4) | 2.13 x 16.39 x 10.08 | Tall wall on the exterior side (wet bar wall, the ID1.0 "S" elevation) |
| Countertop30 | 16038617 | (-552.5, 189.9, 9.6) | 2.13 x 8.56 x 0.06 | Wet-bar counter slab |
| Countertop7 | 18072362 | (-545.6, 190.2, 8.2) | 4.72 x 8.71 x 3.0 | Island |
| Countertop104 | 18058221 | (-545.6, 189.4, 8.2) | 4.60 x 8.71 x 3.14 | Island, second copy - overlaps Countertop7 (duplicate / superseded revision) |
| Casework 20 | 17370662 | (-551.3, 196.0, 10.6) | 0.17 x 2.33 x 4.68 | Panel / filler |
| Casework 21 | 17378818 | (-553.5, 189.9, 10.8) | 0.01 x 8.56 x 2.73 | Wet-bar backsplash / slab face |
| Countertop99 | 15802212 | (-552.7, 199.9, 9.4) | 1.5 x 2.99 x 0.12 | Powder-room vanity top (not kitchen) |
| Triplex Mudroom | 15807138 | (-538.7, 200.8, 13.0) | 3.74 x 2.36 x 5.85 | Mud/entry cabinet (not kitchen) |

### Appliances and imports
| Item | id | Position | Notes |
|---|---|---|---|
| Miele H 7180 BP oven (11805340_USA_H7180BP_EDST-CLST) | 17349323 | (-551.5, 184.3) at 2'-3 1/4" | Specialty Equipment, Miele RFA |
| Miele H 7170 BM speed oven (11804470_USA_H7170BM_EDST-CLST) | 16038717 | (-551.5, 184.3) at 11'-4 1/4" above level host | Specialty Equipment, Miele RFA; stacked above H7180BP |
| Miele KM 3054-1 cooktop | 15295894 | (-552.4, 189.9, 9.6) | **SketchUp import** `Miele+Hob+KM+3054-1.skp (2)`, not a family |
| Fridge / freezer columns (`22688053USA_3D.dwg`) | 16506358..16506366 (9 instances) | 1ST FLOOR, no location reported | **DWG import**, not a family |
| Wine column Miele KWT 6722 iS | - | - | Not in 101B (it is in 101A at (-526.2, 194.4)) |

### Plumbing
| Item | id | Position |
|---|---|---|
| Kohler Undertone K-3184 sink (island) | 12725459 | (-538.2, 189.9) |
| Hansgrohe Talis N bar faucet 72868001 (our R2025 family) | 17451539 | (-537.5, 189.9) |
| Roca ROMA 700 single-bowl sink (wet bar wall) | 18058230 | (-547.0, 189.9) |
| Hansgrohe Talis Select M54 72861USA | 18058325 | (-546.0, 190.0) |
| Hansgrohe Talis Select M54 72861USA | 18072441 | (-545.9, 189.9) **duplicate of 18058325** |

ID1.0 "S" elevation labels the wet bar: Hansgrohe Talis N 72868801 stainless optic, Blanco Precis 21" sink,
bev. cooler, vacuum outlet. The modelled sink there is a Roca ROMA 700, not the Blanco Precis.

### Hardware (Richelieu Gola, our families)
| Family | ids | Position |
|---|---|---|
| Gola L channel horizontal | 17262249 (8'-6 3/4"), 17325200 (6'-6 1/2"), 17407506, 17408160 (3'-5 3/4"), 18058440, 18058442 | wet-bar wall x -551.4, party wall x -539.0, island x -547.9 |
| Gola C channel horizontal | 17263560 (8'-6 3/4"), 17323082, 17323155, 17448658 (2'-3 1/4") | wet-bar wall, party wall |
| Gola vertical double grip | 17245117, 17299845, 18086236 (8'-9") | party wall x -539.3 |

### Furniture
3 x Ethnicraft Osso bar stools (18058318, 18058327, 18058328) at the island, x -543.5.

### Lighting (1ST FLOOR, z 15.9 = ceiling)
6 x Recessed_Can_Light_18377 in a 2 x 3 grid: x -541.3 / -549.6, y 184.7 / 190.2 / 195.7
(17164549..17164554). A Kuzco Motif MP75127-BK pendant (16640386) sits at (-532.7, 181.4) on the party wall line.

### Envelope
Walls 10812435 (exterior, x -553.9), 10534455 (party wall, x -536.5), 12708175 (interior 4 1/4"), 15802223 /
15802225 (powder room). Floor 10534437 Wood Joist 16" - Wood Finish. GWB ceiling in the N elevation view.
Window 18083886 T-2 two Panel Assembly 12'-4" x 9'-2" on the south (rear) wall; cast-stone grout voids
16663262..16663800 on that wall.

## Triplex south (101A) - what differs from 101B

| Topic | 101B north (guide) | 101A south (current) |
|---|---|---|
| Tall wall, party side | Countertop101 | Countertop38 (15950373) at x -527.2 - same size |
| Tall wall, exterior side | Countertop46 + Countertop30 slab | Countertop51 (15950498) + Countertop11 (15950349) - same sizes |
| Island | Countertop7 (+ duplicate 104) 4.72 x 8.71 x 3.0 | Countertop12 (15950361) 4.72 x 8.71 x 3.14 |
| Fillers / backsplash | Casework 20, Casework 21 | none |
| Gola channels | 13 instances | **none** |
| Ovens | Miele H7180BP + H7170BM | 2 x Miele H7270BM OBSW (15950666 at 11'-3 3/4", 16506606 at 9'-8 3/4") |
| Cooktop | KM 3054-1 SKP import | none found |
| Fridge columns | 22688053USA_3D.dwg import | none found |
| Wine column | none | Miele KWT 6722 iS (15950693) at (-526.2, 194.4) |
| Island sink / faucet | Kohler Undertone + Hansgrohe Talis N | Kohler Undertone (15950487) + Brizo Odin bar 61075LF-BLLHP matte black (15950601) |
| Wall sink / faucet | Roca ROMA 700 + Hansgrohe Talis Select M54 | Roca ROMA 700 (15950512) + Brizo Odin semi-pro 63375LF-SSLHP (15950742) + Brizo Odin HLK177 wood lever handle (15950743, Specialty Equipment) |
| Bar stools | 3 x Ethnicraft Osso | none |
| Cans | 6 | 6 (17183595..17183600, mirrored) |

## Duplex north (401B)

Casework: Countertop81 (15414236, island 4.0 x 9.25 x 3.02), Countertop92 (15414248, tall wall 2.17 x 17.69 x 9.14 at x -552.5),
Countertop95 (15414256, 11.9 x 2.1 x 9.68 run along y 195), Codex_Duplex_Island_DrawerStack_Measured_04 (18175505) and
Codex_Duplex_Island_DrawerPocket_01 (18175504) at (-547.5, 180.6), "fluted cast stone" (16572842).
Appliances: Miele KM 3054-1 SKP import (15484744) at (-552.5, 186.4); Thermador T48IT100NP_TradeCAD fridge (15414257, Furniture) at (-550.2, 194.2).
Plumbing: Kohler Undertone K-3184 (15414648) + Talis N (15414727) at (-543.2, 195); Kohler Decree K-R39831 (15414251) + Talis N (15415355) + Talis Select M54 (15415173) at (-545.3, 186.4).
Gola: 5 instances (18155775, 18155777, 18175507, 18175510, 18175512). 4 x Kinnarps Embrace stools.

## Duplex south (401A)

Casework: Countertop103 (14402108, island), Countertop107 (14402120, tall wall x -512.9), Countertop118 (14402130), Countertop57 (12070555), Countertop121 (16020099), Casework 3 (16794223).
Appliances: Thermador PCG486WD rangetop (14402180, Specialty Equipment) at (-513.1, 186.4); Thermador T48IT100NP_TradeCAD fridge (14402131) at (-515.2, 194.2).
Plumbing: Kohler Undertone (14402332) + Brizo Odin bar 61075LF-PCLHP chrome (14402334) at (-522.3, 195); Kohler Decree (14402125) + Brizo Odin articulating 63221LF (14402122) + Brizo Odin bar (14402353) + Brizo HLK175-BL lever (14402123) at (-520, 186.4).
Gola: none. 4 x Kinnarps Embrace stools.

## Evidence exported tonight (`evidence/`)

TRIPLEX - KITCHEN PLAN, N, S, E, W and ISLAND elevations (sheet ID1.0), DUPLEX - KITCHEN - PLAN (sheet ID1.1), and the
shaded 3D camera "Interior Room Reference - 1st Floor Kitchen" (17955252). The 3D view shows what the north triplex
kitchen reads as: stacked Miele ovens with Gola grips, fluted upper panel over the wet bar, panelled fridge columns,
waterfall island with the pull-down faucet, two pendants over the island, three bar stools, and large-format floor tile.

## Model-wide notes

- No kitchen schedule views exist as schedules: "ID1.0 - TRIPLEX KITCHEN APPLIANCE + PLUMBING SCHEDULE" (17992826) and the ID1.1 one (17992833) are not ScheduleView elements (list_schedules returns none).
- The 2026-10-02 PASS family package on Drive (`F:\My Drive\Folders\3D Model Workflow\3D Models\1527_Wieland_Revit_2025_PASS_Families_2026-10-02`) contains Miele G5051SCVi, H7270BM, H7280BP, KFMC3858FD, KWT6722iS, KWTUS7172F, Thermador PCG486WD, PODMC301W, T42IT100NP, Summit SDHWC98PNR, GE laundry, and Hansgrohe/Brizo plumbing - none of these are loaded in the model yet except the Talis N bar faucet family and the Gola channels.
- The KM 3054-1 cooktop RFA accepted on 2026-10-22 (`output/miele_km3054_1/Miele_KM3054-1_Gas_Cooktop_R2025.rfa`) could replace the two SKP imports.
