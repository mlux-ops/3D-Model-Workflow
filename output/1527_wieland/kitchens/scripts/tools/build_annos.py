"""Build scripts/sheet_annos.json (stage 2 annotation spec) from the probed geometry. CPython, no Revit.

All coordinates are model feet. Face references are looked up by element id, normal axis/sign and position.
Text width budget: 1/16 in Arial at 1:24 is about 0.085 ft per character on the model side.
Re-run safety: PREVIOUS lists the annotation ids this spec created on an earlier apply; they are deleted first.

STALE since 2026-10-25 (islands rebuilt as families): F101 / F401 point at deleted DirectShape ids and PREVIOUS
does not list the later applies (18210031-18210100, island dims 18219793-18219810). Island dims now come from
tools/build_island_dims.py; update PREVIOUS and the island maps before re-running this file.
"""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sheet_annos.json")

DIM = 205917      # '3/32" Arial - to 1/8" trans'
TXT = 205574      # '1/16" Arial'
HEX = 8005339     # Hexagon_Keynote_226
PREVIOUS = list(range(18209891, 18209961))   # dims, keynotes and texts of the 2026-10-25 second apply

# views
I101F, I101R, I101E = 12544859, 12545423, 18209618
I401F, I401R, I401E = 14347656, 14347752, 18209656
N101, S101, N401, E401, S401 = 12076863, 12076844, 12578037, 12558516, 12578019
X101F, X101R, Y101E = -549.735, -543.246, 185.0
X401F, X401R, Y401E = -549.945, -540.913, 179.7

# island parts
F101 = dict(fluted=18208553, waterfall=18208554, endpanel=18208555, panels=[18208556, 18208557, 18208558, 18208559, 18208560],
            toe=18208562, counter=18208563, drawers=18208564, sink=18208570, dw=18208581)
F401 = dict(fluted=18208697, waterfall=18208698, endpanel=18208699, panels=[18208700, 18208701, 18208702, 18208703, 18208704],
            toe=18208706, counter=18208707, drawers=18208708, dw=18208716, sink=18208718)

spec = {"crops": [], "hide_cats": [], "deletes": list(PREVIOUS), "moves": [], "dims": [], "keynotes": [], "texts": [],
        "delete_views": []}


def ref(elem, axis, sign, at, within=None):
    r = {"elem": elem, "axis": axis, "sign": sign, "at": at}
    if within:
        r["within"] = within
    return r


def dim(view, label, p1, p2, refs):
    spec["dims"].append({"view": view, "label": label, "type_id": DIM, "line": [p1, p2], "refs": refs})


def text(view, pos, s, leader=None, align="Left"):
    spec["texts"].append({"view": view, "pos": pos, "text": s, "type_id": TXT, "leader": leader, "align": align})


def keynote(view, pos, number):
    spec["keynotes"].append({"view": view, "symbol": HEX, "pos": pos, "number": number})


# ---------------- crops (view coords: u along RightDirection, v = elevation) ----------------
spec["crops"] += [
    {"view": I101F, "umin": -196.967, "umax": -183.967, "vmin": 6.2, "vmax": 12.0},
    {"view": I101R, "umin": 183.333, "umax": 197.533, "vmin": 6.2, "vmax": 12.0},
    {"view": I101E, "umin": -549.3, "umax": -542.3, "vmin": 6.3, "vmax": 11.6},
    {"view": I401F, "umin": -192.8, "umax": -178.4, "vmin": 38.2, "vmax": 44.0},
    {"view": I401R, "umin": 178.3, "umax": 192.3, "vmin": 38.2, "vmax": 44.0},
    {"view": I401E, "umin": -548.9, "umax": -542.3, "vmin": 38.3, "vmax": 43.6},
    {"view": N101, "umax": 200.2},
    {"view": N401, "umax": 208.5},
    {"view": S401, "vmin": 37.6},
    {"view": E401, "vmin": 38.2},
]
spec["hide_cats"] += [
    {"view": I401R, "cats": ["OST_Furniture"]},
    {"view": I401E, "cats": ["OST_Furniture"]},
    {"view": I101E, "cats": ["OST_Furniture"]},
    {"view": I101R, "cats": ["OST_Furniture"]},
]
spec["deletes"] += [15275869, 17993052]
spec["delete_views"] += [12578028]

# ---------------- moves of the designer's existing annotation ----------------
spec["moves"] += [
    {"view": I101F, "id": 14392723, "to": [X101F, 193.28, 8.4]},        # A6 onto the dishwasher panel
    {"view": I401F, "id": 14392610, "to": [X401F, 185.88, 40.3]},       # A7 onto the dishwasher panel
    {"view": I401F, "id": 18089077, "to": [X401F, 189.0, 43.3]},        # P1 beside the faucet
    {"view": I401F, "id": 18089092, "to": [X401F, 190.4, 42.9]},        # P2 beside the dispenser
    {"view": I401F, "id": 17993051, "to": [X401F, 189.3, 40.5]},        # U-SHAPE DRAWER UNDER SINK -> sink base
    {"view": I401F, "id": 17993055, "to": [X401F, 189.2, 39.9]},        # PULL OUT TRASH -> sink base
    {"view": I401F, "id": 17993053, "to": [X401F, 183.9, 40.9]},        # DRAWER STACK -> drawer stack
    {"view": N401, "id": 17992825, "to": [-548.895, 191.6, 43.0]},      # A6 WINE COLUMN -> 2'-3" bay
]

# ---------------- island 101B, cooking side (right = -Y) ----------------
f = F101
dim(I101F, "101B island modules", [X101F, 185.5, 6.42], [X101F, 195.0, 6.42], [
    ref(f["fluted"], "y", -1, 185.949), ref(f["fluted"], "y", 1, 187.324), ref(f["drawers"], "y", 1, 189.529),
    ref(f["sink"], "y", 1, 192.279), ref(f["dw"], "y", 1, 194.275), ref(f["waterfall"], "y", 1, 194.533)])
dim(I101F, "101B island counter", [X101F, 185.5, 10.05], [X101F, 195.0, 10.05],
    [ref(f["counter"], "y", -1, 185.991), ref(f["counter"], "y", 1, 194.533)])
dim(I101F, "101B island heights", [X101F, 195.6, 6.0], [X101F, 195.6, 10.0], [
    ref(f["fluted"], "z", -1, 6.667), ref(f["toe"], "z", 1, 7.042), ref(f["counter"], "z", -1, 9.475), ref(f["counter"], "z", 1, 9.667)])
keynote(I101F, [X101F, 191.9, 10.9], "P1")
keynote(I101F, [X101F, 193.2, 10.9], "P2")
keynote(I101F, [X101F, 190.9, 8.9], "P4")
text(I101F, [X101F, 196.6, 11.5], "STONE COUNTER 2 3/8 IN W/\rWATERFALL END (BY OTHERS)", [X101F, 194.45, 9.57])
text(I101F, [X101F, 191.8, 11.75], "VENEER DOORS, CLIP TOP BLUMOTION\rHINGES, 3/32 IN REVEALS TYP.", [X101F, 190.2, 8.3])
text(I101F, [X101F, 189.4, 11.1], "VENEER DRAWER FRONTS\rBLUM LEGRABOX M + F, 500 MM", [X101F, 188.4, 8.3])
text(I101F, [X101F, 187.0, 10.5], "GOLA L GRIP BAND 1 1/4 IN (H1)\rCONTINUOUS UNDER COUNTER", [X101F, 188.0, 9.4])
text(I101F, [X101F, 191.8, 7.9], "P5 DISPOSAL + P6 FILTER\rIN SINK BASE")
text(I101F, [X101F, 185.7, 7.6], "BLACK TOE KICK\r4 1/2 IN, 3 IN RECESS", [X101F, 187.6, 6.85])

# ---------------- island 101B, seating side (right = +Y) ----------------
dim(I101R, "101B rear panels", [X101R, 185.5, 6.42], [X101R, 195.0, 6.42],
    [ref(f["fluted"], "y", -1, 185.949), ref(f["fluted"], "y", 1, 187.324)] +
    [ref(p, "y", 1, at) for p, at in zip(f["panels"], [188.709, 190.101, 191.494, 192.886, 194.279])] +
    [ref(f["waterfall"], "y", 1, 194.533)])
dim(I101R, "101B rear counter", [X101R, 185.5, 10.05], [X101R, 195.0, 10.05],
    [ref(f["counter"], "y", -1, 185.991), ref(f["counter"], "y", 1, 194.533)])
dim(I101R, "101B rear heights", [X101R, 196.0, 6.0], [X101R, 196.0, 10.0],
    [ref(f["fluted"], "z", -1, 6.667), ref(f["counter"], "z", -1, 9.475), ref(f["counter"], "z", 1, 9.667)])
text(I101R, [X101R, 187.5, 11.3], "5 FULL-HEIGHT VENEER PANELS\rW/ 3/32 IN REVEALS", [X101R, 190.8, 8.2])
text(I101R, [X101R, 191.4, 11.75], "12 IN SEATING OVERHANG\rSEE ISLAND END ELEV.", [X101R, 192.5, 9.6])
text(I101R, [X101R, 194.3, 11.3], "STONE WATERFALL\rEND (BY OTHERS)", [X101R, 194.45, 8.5])
text(I101R, [X101R, 183.0, 10.6], "FLUTED VENEER\rEND BLOCK 16 IN", [X101R, 186.6, 8.5])

# ---------------- island 101B, fluted end (right = +X) ----------------
dim(I101E, "101B end depth", [-549.0, Y101E, 10.25], [-543.0, Y101E, 10.25],
    [ref(f["counter"], "x", -1, -547.981), ref(f["fluted"], "x", 1, -544.336), ref(f["counter"], "x", 1, -543.44)])
dim(I101E, "101B end counter", [-549.0, Y101E, 10.7], [-543.0, Y101E, 10.7],
    [ref(f["counter"], "x", -1, -547.981), ref(f["counter"], "x", 1, -543.44)])
dim(I101E, "101B end heights", [-548.9, Y101E, 6.0], [-548.9, Y101E, 10.0],
    [ref(f["fluted"], "z", -1, 6.667), ref(f["counter"], "z", -1, 9.475), ref(f["counter"], "z", 1, 9.667)])
text(I101E, [-549.1, Y101E, 11.45], "FLUTED VENEER END BLOCK, 1/2 IN RIBS\rAT 1 IN O.C., FLUTED ON 3 SIDES", [-546.2, Y101E, 8.5])
text(I101E, [-544.4, Y101E, 11.45], "12 IN SEATING\rOVERHANG", [-543.9, Y101E, 9.57])

# ---------------- island 401B, cooking side (right = -Y) ----------------
f = F401
dim(I401F, "401B island modules", [X401F, 180.2, 38.42], [X401F, 190.3, 38.42], [
    ref(f["fluted"], "y", -1, 180.597), ref(f["fluted"], "y", 1, 181.972), ref(f["drawers"], "y", 1, 184.882),
    ref(f["dw"], "y", 1, 186.878), ref(f["sink"], "y", 1, 189.632), ref(f["waterfall"], "y", 1, 189.887)])
dim(I401F, "401B island counter", [X401F, 180.2, 42.05], [X401F, 190.3, 42.05],
    [ref(f["counter"], "y", -1, 180.639), ref(f["counter"], "y", 1, 189.887)])
dim(I401F, "401B island heights", [X401F, 191.2, 38.0], [X401F, 191.2, 42.0], [
    ref(f["fluted"], "z", -1, 38.667), ref(f["toe"], "z", 1, 39.042), ref(f["counter"], "z", -1, 41.475), ref(f["counter"], "z", 1, 41.667)])
keynote(I401F, [X401F, 189.0, 41.0], "P4")
text(I401F, [X401F, 191.9, 43.75], "STONE COUNTER 2 3/8 IN W/\rWATERFALL END (BY OTHERS)", [X401F, 189.8, 41.6])
text(I401F, [X401F, 186.9, 43.6], "VENEER DOORS, CLIP TOP BLUMOTION\rHINGES, 3/32 IN REVEALS TYP.", [X401F, 187.5, 40.5])
text(I401F, [X401F, 184.6, 42.7], "VENEER DRAWER FRONTS\rBLUM LEGRABOX M + K + C, 500 MM", [X401F, 183.4, 40.0])
text(I401F, [X401F, 182.4, 42.2], "GOLA L GRIP BAND 1 1/4 IN (H1)\rCONTINUOUS UNDER COUNTER", [X401F, 183.0, 41.3])
text(I401F, [X401F, 181.9, 43.5], "FLUTED VENEER\rEND BLOCK 16 IN", [X401F, 181.3, 40.5])
text(I401F, [X401F, 189.2, 39.4], "P5 DISPOSAL + P6 FILTER\rIN SINK BASE")
text(I401F, [X401F, 180.5, 39.6], "BLACK TOE KICK\r4 1/2 IN, 3 IN RECESS", [X401F, 183.5, 38.85])

# ---------------- island 401B, seating side (right = +Y) ----------------
dim(I401R, "401B rear panels", [X401R, 180.2, 38.42], [X401R, 190.3, 38.42],
    [ref(f["fluted"], "y", -1, 180.597), ref(f["fluted"], "y", 1, 181.972)] +
    [ref(p, "y", 1, at) for p, at in zip(f["panels"], [183.498, 185.032, 186.565, 188.099, 189.632])] +
    [ref(f["waterfall"], "y", 1, 189.887)])
dim(I401R, "401B rear counter", [X401R, 180.2, 42.05], [X401R, 190.3, 42.05],
    [ref(f["counter"], "y", -1, 180.639), ref(f["counter"], "y", 1, 189.887)])
dim(I401R, "401B rear heights", [X401R, 191.5, 38.0], [X401R, 191.5, 42.0],
    [ref(f["fluted"], "z", -1, 38.667), ref(f["counter"], "z", -1, 41.475), ref(f["counter"], "z", 1, 41.667)])
text(I401R, [X401R, 182.3, 43.3], "5 FULL-HEIGHT VENEER PANELS\rW/ 3/32 IN REVEALS", [X401R, 185.8, 40.3])
text(I401R, [X401R, 185.9, 43.7], "12 IN SEATING OVERHANG\rSEE ISLAND END ELEV.", [X401R, 187.0, 41.57])
text(I401R, [X401R, 189.8, 42.6], "STONE WATERFALL\rEND (BY OTHERS)", [X401R, 189.8, 40.5])
text(I401R, [X401R, 178.5, 42.6], "FLUTED VENEER\rEND BLOCK 16 IN", [X401R, 181.3, 40.3])

# ---------------- island 401B, fluted end (right = +X) ----------------
dim(I401E, "401B end depth", [-548.6, Y401E, 42.25], [-543.0, Y401E, 42.25],
    [ref(f["counter"], "x", -1, -547.596), ref(f["fluted"], "x", 1, -544.409), ref(f["counter"], "x", 1, -543.513)])
dim(I401E, "401B end counter", [-548.6, Y401E, 42.7], [-543.0, Y401E, 42.7],
    [ref(f["counter"], "x", -1, -547.596), ref(f["counter"], "x", 1, -543.513)])
dim(I401E, "401B end heights", [-548.5, Y401E, 38.0], [-548.5, Y401E, 42.0],
    [ref(f["fluted"], "z", -1, 38.667), ref(f["counter"], "z", -1, 41.475), ref(f["counter"], "z", 1, 41.667)])
text(I401E, [-548.7, Y401E, 43.45], "FLUTED VENEER END BLOCK, 1/2 IN RIBS\rAT 1 IN O.C., FLUTED ON 3 SIDES", [-546.0, Y401E, 40.5])
text(I401E, [-544.4, Y401E, 43.45], "12 IN SEATING\rOVERHANG", [-544.0, Y401E, 41.57])

# ---------------- triplex N wall (right = +Y) ----------------
X = -549.7
dim(N101, "101B N heights", [X, 199.3, 6.5], [X, 199.3, 12.5], [
    {"level": "1ST FLOOR"}, ref(16038617, "z", 1, 9.667), ref(16038629, "z", -1, 12.11, {"x": [-553.6, -552.0], "y": [185.5, 194.2]})])
text(N101, [X, 186.4, 11.9], "LAMINATE, LINEN, GLOSSY - BASE CABINET\rFRONTS, 3/32 IN REVEALS TYP.", [X, 187.2, 8.6])
text(N101, [X, 186.4, 11.1], "CABINET LIGHT WOOD - UPPER LIFT-UP\rDOORS (BLUM AVENTOS HF)", [X, 188.0, 12.6])
text(N101, [X, 186.4, 10.35], "VENEER TALL CABINETS, OVEN\rCOLUMN + FRIDGE PANELS", [X, 185.2, 11.2])
text(N101, [X, 191.2, 11.9], "FLUTED CABINET WOOD VENEER BAND\r1/2 IN RIBS AT 1 IN O.C.", [X, 191.5, 15.0])
text(N101, [X, 191.2, 11.1], "STONE COUNTERTOP + BACKSPLASH\rSEE FINISH SCHEDULE", [X, 192.5, 9.63])

# ---------------- triplex S wall (wet bar, right = -Y) ----------------
X = -539.924
text(S101, [X, 190.2, 12.3], "VENEER TALL CABINETS +\rFLUTED BAND, 1/2 IN RIBS\rAT 1 IN O.C.", [X, 189.0, 14.9])
text(S101, [X, 190.2, 10.95], "LAMINATE, LINEN, GLOSSY\rBASE FRONTS, 3/32 IN REVEALS", [X, 189.0, 8.4])
text(S101, [X, 190.2, 10.45], "STONE COUNTERTOP -\rSEE FINISH SCHEDULE", [X, 188.0, 9.63])

# ---------------- duplex N wall (right = +Y) ----------------
X = -548.895
dim(N401, "401B N heights", [X, 196.8, 38.5], [X, 196.8, 48.0], [
    {"level": "4TH FLOOR"}, ref(15414248, "z", 1, 41.67, {"y": [181.4, 191.5]}),
    ref(15414248, "z", -1, 44.17, {"x": [-553.6, -552.0]}), ref(18186748, "z", -1, 45.65), ref(15414248, "z", 1, 47.8)])
text(N401, [X, 182.0, 43.9], "LAMINATE, LINEN, GLOSSY - BASE\rFRONTS, 3/32 IN REVEALS TYP.", [X, 183.5, 40.6])
text(N401, [X, 182.0, 43.3], "CABINET WOOD VENEER - TALL,\rOVEN + WINE COLUMN PANELS", [X, 178.6, 45.0])
text(N401, [X, 186.9, 43.9], "CABINET LIGHT WOOD - UPPER\rLIFT-UP DOORS (AVENTOS HF)", [X, 187.5, 44.9])
text(N401, [X, 186.9, 43.3], "FLUTED VENEER BAND\r1/2 IN RIBS AT 1 IN O.C.", [X, 188.0, 46.7])
text(N401, [X, 190.6, 43.9], "STONE COUNTERTOP +\rBACKSPLASH, SEE FINISH SCHED.", [X, 191.0, 41.65])

# ---------------- duplex E wall (right = +X) ----------------
Y = 192.208
dim(E401, "401B E heights", [-541.2, Y, 38.5], [-541.2, Y, 44.5], [
    {"floor_at": [-543.0, 195.0, 38.667]}, ref(15414256, "z", 1, 42.0, {"x": [-544.5, -541.8]}), ref(15414256, "z", -1, 44.13, {"x": [-544.5, -542.1]})])
text(E401, [-551.2, Y, 40.3], "CABINET WOOD VENEER - ALL FRONTS\rTHIS WALL, 3/32 IN REVEALS TYP.", [-550.0, Y, 45.0])
text(E401, [-540.6, Y, 43.5], "WET BAR COUNTER - STONE,\rSEE FINISH SCHEDULE", [-542.3, Y, 42.05])

# ---------------- duplex S wall (party wall built-in, right = -Y) ----------------
X = -541.208
dim(S401, "401B S bench width", [X, 177.8, 38.2], [X, 187.6, 38.2], [ref(16020099, "y", -1, 179.876), ref(16020099, "y", 1, 184.143)])
dim(S401, "401B S shelf width", [X, 177.8, 37.9], [X, 187.6, 37.9], [ref(16020070, "y", -1, 178.376), ref(16020070, "y", 1, 187.219)])
dim(S401, "401B S bench height", [X, 177.6, 38.5], [X, 177.6, 41.0], [{"floor_at": [-537.0, 182.0, 38.667]}, ref(16020099, "z", 1, 40.25)])
dim(S401, "401B S shelf heights", [X, 177.2, 38.5], [X, 177.2, 41.0], [{"floor_at": [-537.0, 182.0, 38.667]}, ref(16020088, "z", 1, 39.491), ref(16020070, "z", 1, 40.661)])
text(S401, [X, 186.8, 42.4], "PARTY WALL BUILT-IN (BENCH + SHELVES)\rCONFIRM SCOPE WITH CABINET VENDOR")

with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(spec, fh, indent=1)
print("wrote", os.path.normpath(OUT), "dims", len(spec["dims"]), "texts", len(spec["texts"]), "keynotes", len(spec["keynotes"]),
      "deletes", len(spec["deletes"]))
