"""Print a compact pairing table from a collect.py reply saved by run_in_revit.py (stdout capture)."""
import json
import sys

t = open(sys.argv[1], encoding="utf-8").read()
d = json.loads(t[t.find("{"):])
if not d.get("ok"):
    print(json.dumps(d, indent=1)[:4000])
    sys.exit(1)
r = d["result"]
print("plane_x", r["plane_x"], "level", r["level"], "areas", r.get("room_areas"), "src", r["source_count"], "tgt", r["target_count"])
byid = {e["id"]: e for e in r["source"] + r["target"]}


def tag(e):
    return "IP " if e["in_place"] else ("IMP" if e["import"] else "   ")


print("\n== SOURCE -> matched target")
for m in r["matches"]:
    s = byid[m["source"]]
    t_ = byid.get(m["target"]) if m["target"] else None
    tgt = ("%s %s" % (t_["id"], t_["family"][:38])) if t_ else "-"
    print("%s %-12s %-46s %s c=%s sz=%s grp=%s host=%s -> %s" % (
        s["id"], s["category"][:12], s["family"][:46], tag(s), s["centre"], s["size"], s["group"], s.get("host"), tgt))
print("\n== TARGET unmatched (old content)")
for t_ in r["target_unmatched"]:
    print("%s %-12s %-46s %s c=%s sz=%s grp=%s" % (
        t_["id"], t_["category"][:12], t_["family"][:46], tag(t_), t_["centre"], t_["size"], t_["group"]))
