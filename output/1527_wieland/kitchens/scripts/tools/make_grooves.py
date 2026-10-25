"""Turn the in-place families' model lines (probe_lines_edges.py output) into groove definitions for cut_gaps.py.

Usage: python -I make_grooves.py <probe_log> <out_json> <plane_map_json>
plane_map_json: {"<element id>": [{"axis": "x", "at": -551.409, "n": [1,0,0]}, ...]} - which front planes of each
element get reveals and their outward normals. Lines on other planes and hidden-line styles are skipped.
"""
import json
import sys

log_path, out_path, plane_map = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
t = open(log_path, encoding="utf-8").read()
d = json.loads(t[t.find("{"):])
fams = d["result"]["family_lines"]
grooves = []
skipped = []
for eid, v in fams.items():
    planes = plane_map.get(eid, [])
    for l in v["lines"]:
        if l.get("style") and "Hidden" in l["style"]:
            skipped.append((eid, "hidden", l))
            continue
        a, b = l["a"], l["b"]
        hit = None
        for p in planes:
            k = 0 if p["axis"] == "x" else 1
            if abs(a[k] - p["at"]) < 0.01 and abs(b[k] - p["at"]) < 0.01:
                hit = p
                break
        if hit is None:
            skipped.append((eid, "off-plane", l))
            continue
        grooves.append({"element": int(eid), "a": a, "b": b, "n": hit["n"],
                        "tag": "%s %s %s->%s" % (v["family"], l.get("style"), a, b)})
json.dump({"grooves": grooves}, open(out_path, "w"), indent=1)
print("grooves", len(grooves), "skipped", len(skipped))
for s in skipped:
    print("  skip", s[0], s[1], s[2]["a"], s[2]["b"], s[2].get("style"))
