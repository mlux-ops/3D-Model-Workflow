"""Run build_island_fam.py for one island from islands.json, deleting the DirectShape island group named in the
last island_<unit>_apply.txt (its hosted fixtures go with it; the dishwasher and Gola stay).

Usage: python -I run_island_fam.py <101B|101A|401B|401A> [--apply] [--relayout]
--relayout: rebuild an island that is already families: delete everything the last island_fam_<unit>_apply.txt
            placed plus the dishwasher and the Gola channels, place a new dishwasher, then re-place the Gola
            channels for the new drawer gaps (add_gola.py); their ids are written back into the apply log.
Writes logs/island_fam_<unit>_<dry|apply>.txt (full reply).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, ".."))
LOGS = os.path.normpath(os.path.join(HERE, "..", "..", "logs"))
FAM_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "families", "claude_casework")).replace("\\", "/")
key = sys.argv[1]
apply = "--apply" in sys.argv
spec = json.load(open(os.path.join(SCRIPTS, "islands.json"), encoding="utf-8"))
a = dict(spec["islands"][key])
a["families"] = spec["families"]
a["fam_dir"] = FAM_DIR
a["dry_run"] = not apply
relayout = "--relayout" in sys.argv
t = open(os.path.join(LOGS, "island_%s_apply.txt" % key), encoding="utf-8").read()
prev = json.loads(t[t.find("{"):])["result"]
# the face-hosted fixtures survive their DirectShape host's deletion (measured: "identical instances" warnings
# against the re-placed ones), so they are deleted explicitly; the dishwasher stays
a["delete_ids"] = [prev["group"]] + [i for k, i in prev["placed"] if k != "dishwasher"]
if relayout:
    fam_log = os.path.join(LOGS, "island_fam_%s_apply.txt" % key)
    fr = json.load(open(fam_log, encoding="utf-8"))["result"]
    ids = [i for _, i in fr["placed"]]
    ids += [i for _, i in fr.get("gola", prev.get("gola", []))]
    if not any(k == "dishwasher" for k, _ in fr["placed"]):
        ids += [i for k, i in prev["placed"] if k == "dishwasher"]
    a["delete_ids"] = ids
    a["place_dishwasher"] = True
rc = subprocess.call([sys.executable, "-I", os.path.join(HERE, "run_here.py"), "build_island_fam.py", json.dumps(a)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
last = open(os.path.join(LOGS, "exec_log.jsonl"), encoding="utf-8").read().splitlines()[-1]
r = json.loads(last)
r = r.get("reply", r)
open(os.path.join(LOGS, "island_fam_%s_%s.txt" % (key, "apply" if apply else "dry")), "w", encoding="utf-8").write(json.dumps(r, indent=1))
print("ok", r.get("ok"))
if r.get("traceback"):
    print(r["traceback"][-2500:])
res = r.get("result", {})
for k in ("status", "commit", "removed_count", "checked", "checks", "counter_volume", "fixtures", "layout", "run", "drawer_gaps", "notes", "failures", "warnings"):
    print(" ", k, res.get(k))

if relayout and apply and r.get("ok") and res.get("status") == "assimilated":
    g = {"dry_run": False, "origin": a["origin"], "v_sign": a["v_sign"], "length": a["length"], "run": res["run"],
         "body_h": a["body_h"], "grip": 1.25, "level_z": a["origin"][2],
         "l_channels": [{"u0": u0, "u1": u1, "z": z} for (u0, u1, z) in res.get("drawer_gaps", [])],
         "family_L": spec["families"]["gola_L"], "family_C": spec["families"]["gola_C"]}
    subprocess.call([sys.executable, "-I", os.path.join(HERE, "run_here.py"), "add_gola.py", json.dumps(g)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    gl = json.loads(open(os.path.join(LOGS, "exec_log.jsonl"), encoding="utf-8").read().splitlines()[-1])
    gl = gl.get("reply", gl)
    print("gola ok", gl.get("ok"), gl.get("result"), (gl.get("traceback") or "")[-600:])
    if gl.get("ok"):
        r["result"]["gola"] = gl["result"]["placed"]
        open(os.path.join(LOGS, "island_fam_%s_apply.txt" % key), "w", encoding="utf-8").write(json.dumps(r, indent=1))
