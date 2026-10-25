"""Run build_island.py (and add_gola.py) for one island from islands.json.

Usage: python -I run_island.py <101B|101A|401B|401A> [--apply] [--rebuild] [--gola]
--rebuild: delete the island built by the previous --apply run (its group and placed fixtures, read from the
           last island_<key>_apply.txt) instead of the original in-place pieces, then build again.
--gola:    after the build, place the Richelieu Gola L channels (front top edge and between drawer fronts).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, ".."))
LOGS = os.path.normpath(os.path.join(HERE, "..", "..", "logs"))
key = sys.argv[1]
apply = "--apply" in sys.argv
gola_only = "--gola-only" in sys.argv
rebuild = "--rebuild" in sys.argv
gola = "--gola" in sys.argv
spec = json.load(open(os.path.join(SCRIPTS, "islands.json"), encoding="utf-8"))
a = dict(spec["islands"][key])
a["families"] = spec["families"]
a["load_dir"] = spec["load_dir"]
a["dry_run"] = not apply


def run(script, payload, logname):
    out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_in_revit.py"), os.path.join(SCRIPTS, script), json.dumps(payload)],
                         capture_output=True, text=True, encoding="utf-8")
    text = out.stdout
    open(os.path.join(LOGS, logname), "w", encoding="utf-8").write(text + out.stderr)
    try:
        return json.loads(text[text.find("{"):])
    except ValueError:
        print(text[:3000], out.stderr[:1000])
        return {"ok": False}


if rebuild:
    prev = os.path.join(LOGS, "island_%s_apply.txt" % key)
    t = open(prev, encoding="utf-8").read()
    d = json.loads(t[t.find("{"):])["result"]
    ids = [d["group"]] + [i for _, i in d["placed"]] + [i for _, i in d.get("gola", [])]
    a["delete_ids"] = ids
    print("rebuild: deleting previous island elements", ids)

if gola_only:
    prev = os.path.join(LOGS, "island_%s_apply.txt" % key)
    t = open(prev, encoding="utf-8").read()
    d = json.loads(t[t.find("{"):])
    apply = True
else:
    d = run("build_island.py", a, "island_%s_%s.txt" % (key, "apply" if apply else "dry"))
print("ok", d.get("ok"))
if d.get("traceback"):
    print(d["traceback"][-2500:])
r = d.get("result", {})
for k in ("dry_run", "parts", "faces_painted", "removed", "placed", "group", "layout", "warnings"):
    print(" ", k, r.get(k))
for n in r.get("notes", []):
    print("  note:", n)
if not d.get("ok"):
    sys.exit(1)

if gola and apply:
    # drawer-front dividers: an L channel at each gap between drawer fronts
    GAP, TOE_H = 0.09375, 4.5
    # build_island reports each grip-high gap between drawer fronts as (u0, u1, z of the gap bottom)
    lch = [{"u0": u0, "u1": u1, "z": z} for (u0, u1, z) in r.get("drawer_gaps", [])]
    run_u0, run_u1 = r["run"]
    g = {"dry_run": False, "origin": a["origin"], "v_sign": a["v_sign"], "length": a["length"], "run": [run_u0, run_u1],
         "body_h": a["body_h"], "grip": 1.25, "level_z": a["origin"][2], "group_id": r.get("group"), "l_channels": lch,
         "family_L": spec["families"]["gola_L"], "family_C": spec["families"]["gola_C"]}
    dg = run("add_gola.py", g, "island_%s_gola.txt" % key)
    print("gola ok", dg.get("ok"), dg.get("result"), (dg.get("traceback") or "")[-600:])
    # record the gola ids beside the apply log so a later --rebuild removes them too
    if dg.get("ok"):
        d["result"]["gola"] = dg["result"]["placed"]
        open(os.path.join(LOGS, "island_%s_apply.txt" % key), "w", encoding="utf-8").write(json.dumps(d))
