"""Split the tall-cabinet veneer door panels at the cabinet seam lines, leaving a 3/32 in gap between pieces.

Usage: python -I split_panels.py <grooves_json> <out_ops_json> <regions_json>
regions_json: [{"name": "401B tall left", "plane": "x", "at": -551.409, "normal": 1, "panel_at": -551.41,
                "u": [177.03, 181.42], "z": [39.0, 47.8], "material": 17584005, "delete": 18186801}]
Seam lines on the region's plane (from grooves_json) split the region rectangle wherever a line spans a cell
fully; each resulting cell becomes one "panel" op for apply_scheme.py, shrunk by half the gap on internal edges.
"""
import json
import sys

GAP = 0.09375 / 12.0
TOL = 0.05

grooves = json.load(open(sys.argv[1], encoding="utf-8"))["grooves"]
regions = json.loads(sys.argv[3])
ops = []
summary = []
for R in regions:
    k = 0 if R["plane"] == "x" else 1   # index of the constant coordinate
    ku = 1 - k                          # index of the in-plane horizontal coordinate
    u0, u1 = R["u"]
    z0, z1 = R["z"]
    lines = []
    for g in grooves:
        a, b = g["a"], g["b"]
        if abs(a[k] - R["at"]) > 0.01 or abs(b[k] - R["at"]) > 0.01:
            continue
        if abs(a[ku] - b[ku]) < 1e-3:      # vertical seam
            lines.append(("V", a[ku], sorted([a[2], b[2]])))
        elif abs(a[2] - b[2]) < 1e-3:      # horizontal seam
            lines.append(("H", a[2], sorted([a[ku], b[ku]])))
    # only lines that touch the region
    lines = [l for l in lines if (l[0] == "V" and u0 - TOL < l[1] < u1 + TOL) or (l[0] == "H" and z0 - TOL < l[1] < z1 + TOL)]
    cells = [[u0, u1, z0, z1]]
    changed = True
    while changed:
        changed = False
        for kind, at, span in lines:
            new_cells = []
            for c in cells:
                cu0, cu1, cz0, cz1 = c
                if kind == "V" and cu0 + 0.02 < at < cu1 - 0.02 and span[0] <= cz0 + TOL and span[1] >= cz1 - TOL:
                    new_cells += [[cu0, at, cz0, cz1], [at, cu1, cz0, cz1]]
                    changed = True
                elif kind == "H" and cz0 + 0.02 < at < cz1 - 0.02 and span[0] <= cu0 + TOL and span[1] >= cu1 - TOL:
                    new_cells += [[cu0, cu1, cz0, at], [cu0, cu1, at, cz1]]
                    changed = True
                else:
                    new_cells.append(c)
            cells = new_cells
    for i, (cu0, cu1, cz0, cz1) in enumerate(cells):
        su0 = cu0 + (GAP / 2 if cu0 > u0 + 1e-6 else 0.0)
        su1 = cu1 - (GAP / 2 if cu1 < u1 - 1e-6 else 0.0)
        sz0 = cz0 + (GAP / 2 if cz0 > z0 + 1e-6 else 0.0)
        sz1 = cz1 - (GAP / 2 if cz1 < z1 - 1e-6 else 0.0)
        ops.append({"op": "panel", "name": "%s cell %d" % (R["name"], i + 1), "plane": R["plane"], "at": R["panel_at"],
                    "normal": R["normal"], "u": [round(su0, 4), round(su1, 4)], "z": [round(sz0, 4), round(sz1, 4)],
                    "material": R["material"]})
    if R.get("delete"):
        ops.append({"op": "delete", "ids": [R["delete"]]})
    summary.append((R["name"], len(lines), len(cells), [(round(c[0], 2), round(c[1], 2), round(c[2], 2), round(c[3], 2)) for c in cells]))
json.dump({"dry_run": True, "ops": ops}, open(sys.argv[2], "w"), indent=1)
for s in summary:
    print(s[0], "lines", s[1], "cells", s[2])
    for c in s[3]:
        print("   ", c)
