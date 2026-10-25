# -*- coding: utf-8 -*-
"""Read-only: inventory the kitchen fit-out of a source room and a target room, and pair them by mirror.

args: {"source": "101B", "target": "101A"}
result: source / target element lists, the mirror plane x, and for every source element the target
element that sits at its mirrored position with the same family (or None).
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

src_room = room_by_number(doc, args.get("source", "101B"))
tgt_room = room_by_number(doc, args.get("target", "101A"))
lvl = doc.GetElement(src_room.LevelId)
base_z = lvl.ProjectElevation
z_min = base_z - 2.0
z_max = base_z + 12.0  # one storey; the floor above starts ~10.7 ft up but its elements centre higher

plane_x = PLANE_X
result["plane_x"] = round(plane_x, 4)
result["level"] = elem_name(lvl)
result["base_z"] = base_z
result["room_areas"] = [src_room.Area, tgt_room.Area]

src = kitchen_elements_box(doc, ENVELOPES[args.get("source", "101B")])
tgt = kitchen_elements_box(doc, ENVELOPES[args.get("target", "101A")])
src_d = [describe(e) for e in src]
tgt_d = [describe(e) for e in tgt]

tol = float(args.get("tol", 0.6))
matches = []
used = set()
for s in src_d:
    best = None
    if s["centre"]:
        mx = mirror_x(s["centre"][0], plane_x)
        for t in tgt_d:
            if t["id"] in used or not t["centre"]:
                continue
            dx = abs(t["centre"][0] - mx)
            dy = abs(t["centre"][1] - s["centre"][1])
            dz = abs(t["centre"][2] - s["centre"][2])
            if dx < tol and dy < tol and dz < 1.5:
                score = dx + dy + dz + (0 if t["family"] == s["family"] else 0.5)
                if best is None or score < best[0]:
                    best = (score, t)
    if best:
        used.add(best[1]["id"])
        matches.append({"source": s["id"], "target": best[1]["id"], "same_family": best[1]["family"] == s["family"],
                        "source_family": s["family"], "target_family": best[1]["family"]})
    else:
        matches.append({"source": s["id"], "target": None, "source_family": s["family"]})

result["source_count"] = len(src_d)
result["target_count"] = len(tgt_d)
result["source"] = src_d
result["target"] = tgt_d
result["matches"] = matches
result["target_unmatched"] = [t for t in tgt_d if t["id"] not in used]
