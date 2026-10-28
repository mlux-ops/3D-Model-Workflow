"""Build scripts/sheet_annos_island_fam.json: the 18 island dimension strings of sheets ID1.0 / ID1.1 again, now
referencing the family instances that replaced the island DirectShapes (deleting a host deleted its dims).
Same lines and face positions as tools/build_annos.py (modules strings: the 2026-10-26 sink-on-cooktop layouts) (bottom strings 0.27 ft lower, as sheet_annos_fix.json moved them); element ids from logs/island_fam_<unit>_apply.txt.
CPython, no Revit. Usage: python -I build_island_dims.py [101B] [401B]   (default both). Apply with: python -I run_spec.py sheet_annotate.py ../sheet_annos_island_fam.json <0|1>
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sheet_annos_island_fam.json")
LOGS = os.path.join(HERE, "..", "..", "logs")
DIM = 205917      # '3/32" Arial - to 1/8" trans'
I101F, I101R, I101E = 12544859, 12545423, 18209618
I401F, I401R, I401E = 14347656, 14347752, 18209656
X101F, X101R, Y101E = -549.735, -543.246, 185.0
X401F, X401R, Y401E = -549.945, -540.913, 179.7


def parts(unit):
    r = json.load(open(os.path.join(LOGS, "island_fam_%s_apply.txt" % unit), encoding="utf-8"))["result"]
    p = dict(r["placed"])
    f = {"fluted": p["fluted end block"], "endpanel": p["end panel at waterfall"], "counter": p["countertop"],
         "panels": [p["rear panel %d" % i] for i in range(1, 6)]}
    for k, v in p.items():
        if k.startswith("cabinet drawers"):
            f["drawers"] = v
        elif k.startswith("cabinet sink"):
            f["sink"] = v
        elif k.startswith("cabinet dishwasher"):
            f["dw"] = v
        elif k.startswith("cabinet pullout"):
            f["pullout"] = v
    f["waterfall"] = f["counter"]      # the waterfall leg is part of the counter family, flush with the slab end
    f["toe"] = f["drawers"]            # each cabinet carries its own toe kick
    return f


spec = {"crops": [], "hide_cats": [], "deletes": [], "moves": [], "dims": [], "keynotes": [], "texts": [], "delete_views": []}


def ref(elem, axis, sign, at):
    return {"elem": elem, "axis": axis, "sign": sign, "at": at}


def dim(view, label, p1, p2, refs):
    spec["dims"].append({"view": view, "label": label, "type_id": DIM, "line": [p1, p2], "refs": refs})


import sys
UNITS = sys.argv[1:] or ["101B", "401B"]
if "101B" in UNITS:
    f = parts("101B")
    dim(I101F, "101B island modules", [X101F, 185.5, 6.15], [X101F, 195.0, 6.15], [
        ref(f["fluted"], "y", -1, 185.949), ref(f["fluted"], "y", 1, 187.324), ref(f["pullout"], "y", 1, 188.490),
        ref(f["sink"], "y", 1, 191.240), ref(f["dw"], "y", 1, 193.240), ref(f["drawers"], "y", 1, 194.279),
        ref(f["waterfall"], "y", 1, 194.533)])
    dim(I101F, "101B island counter", [X101F, 185.5, 10.05], [X101F, 195.0, 10.05],
        [ref(f["counter"], "y", -1, 185.991), ref(f["counter"], "y", 1, 194.533)])
    dim(I101F, "101B island heights", [X101F, 195.6, 6.0], [X101F, 195.6, 10.0], [
        ref(f["fluted"], "z", -1, 6.667), ref(f["toe"], "z", 1, 7.042), ref(f["counter"], "z", -1, 9.475), ref(f["counter"], "z", 1, 9.667)])
    dim(I101R, "101B rear panels", [X101R, 185.5, 6.15], [X101R, 195.0, 6.15],
        [ref(f["fluted"], "y", -1, 185.949), ref(f["fluted"], "y", 1, 187.324)] +
        [ref(p, "y", 1, at) for p, at in zip(f["panels"], [188.709, 190.101, 191.494, 192.886, 194.279])] +
        [ref(f["waterfall"], "y", 1, 194.533)])
    dim(I101R, "101B rear counter", [X101R, 185.5, 10.05], [X101R, 195.0, 10.05],
        [ref(f["counter"], "y", -1, 185.991), ref(f["counter"], "y", 1, 194.533)])
    dim(I101R, "101B rear heights", [X101R, 196.0, 6.0], [X101R, 196.0, 10.0],
        [ref(f["fluted"], "z", -1, 6.667), ref(f["counter"], "z", -1, 9.475), ref(f["counter"], "z", 1, 9.667)])
    dim(I101E, "101B end depth", [-549.0, Y101E, 10.25], [-543.0, Y101E, 10.25],
        [ref(f["counter"], "x", -1, -547.981), ref(f["fluted"], "x", 1, -544.336), ref(f["counter"], "x", 1, -543.44)])
    dim(I101E, "101B end counter", [-549.0, Y101E, 10.7], [-543.0, Y101E, 10.7],
        [ref(f["counter"], "x", -1, -547.981), ref(f["counter"], "x", 1, -543.44)])
    dim(I101E, "101B end heights", [-548.9, Y101E, 6.0], [-548.9, Y101E, 10.0],
        [ref(f["fluted"], "z", -1, 6.667), ref(f["counter"], "z", -1, 9.475), ref(f["counter"], "z", 1, 9.667)])

if "401B" in UNITS:
    f = parts("401B")
    dim(I401F, "401B island modules", [X401F, 180.2, 38.15], [X401F, 190.3, 38.15], [
        ref(f["fluted"], "y", -1, 180.597), ref(f["fluted"], "y", 1, 181.972), ref(f["pullout"], "y", 1, 183.057),
        ref(f["dw"], "y", 1, 185.057), ref(f["sink"], "y", 1, 187.807), ref(f["drawers"], "y", 1, 189.632),
        ref(f["waterfall"], "y", 1, 189.887)])
    dim(I401F, "401B island counter", [X401F, 180.2, 42.05], [X401F, 190.3, 42.05],
        [ref(f["counter"], "y", -1, 180.639), ref(f["counter"], "y", 1, 189.887)])
    dim(I401F, "401B island heights", [X401F, 191.2, 38.0], [X401F, 191.2, 42.0], [
        ref(f["fluted"], "z", -1, 38.667), ref(f["toe"], "z", 1, 39.042), ref(f["counter"], "z", -1, 41.475), ref(f["counter"], "z", 1, 41.667)])
    dim(I401R, "401B rear panels", [X401R, 180.2, 38.15], [X401R, 190.3, 38.15],
        [ref(f["fluted"], "y", -1, 180.597), ref(f["fluted"], "y", 1, 181.972)] +
        [ref(p, "y", 1, at) for p, at in zip(f["panels"], [183.498, 185.032, 186.565, 188.099, 189.632])] +
        [ref(f["waterfall"], "y", 1, 189.887)])
    dim(I401R, "401B rear counter", [X401R, 180.2, 42.05], [X401R, 190.3, 42.05],
        [ref(f["counter"], "y", -1, 180.639), ref(f["counter"], "y", 1, 189.887)])
    dim(I401R, "401B rear heights", [X401R, 191.5, 38.0], [X401R, 191.5, 42.0],
        [ref(f["fluted"], "z", -1, 38.667), ref(f["counter"], "z", -1, 41.475), ref(f["counter"], "z", 1, 41.667)])
    dim(I401E, "401B end depth", [-548.6, Y401E, 42.25], [-543.0, Y401E, 42.25],
        [ref(f["counter"], "x", -1, -547.596), ref(f["fluted"], "x", 1, -544.409), ref(f["counter"], "x", 1, -543.513)])
    dim(I401E, "401B end counter", [-548.6, Y401E, 42.7], [-543.0, Y401E, 42.7],
        [ref(f["counter"], "x", -1, -547.596), ref(f["counter"], "x", 1, -543.513)])
    dim(I401E, "401B end heights", [-548.5, Y401E, 38.0], [-548.5, Y401E, 42.0],
        [ref(f["fluted"], "z", -1, 38.667), ref(f["counter"], "z", -1, 41.475), ref(f["counter"], "z", 1, 41.667)])

json.dump(spec, open(OUT, "w", encoding="utf-8"), indent=1)
print("wrote", os.path.normpath(OUT), len(spec["dims"]), "dims")
