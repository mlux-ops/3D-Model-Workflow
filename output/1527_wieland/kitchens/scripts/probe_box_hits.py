# -*- coding: utf-8 -*-
"""Read-only: which elements have a bounding box inside/intersecting a box given in the island frame?
args: {"origin": [x,y,z], "v_sign": -1, "boxes": {"sink bowl": [u0, v0, z0, u1, v1, z1], ...}}"""
from Autodesk.Revit import DB

execfile(__import__("os").path.join(__import__("os").path.dirname(__file__), "kitchen_lib.py"))
IN = 1.0 / 12.0
ox, oy, oz = [float(c) for c in args["origin"]]
VS = float(args.get("v_sign", 1))


def W(u, v, z):
    return DB.XYZ(ox + VS * v * IN, oy + u * IN, oz + z * IN)


out = {}
for name, (u0, v0, z0, u1, v1, z1) in args["boxes"].items():
    a, b = W(u0, v0, z0), W(u1, v1, z1)
    lo = DB.XYZ(min(a.X, b.X), min(a.Y, b.Y), min(a.Z, b.Z))
    hi = DB.XYZ(max(a.X, b.X), max(a.Y, b.Y), max(a.Z, b.Z))
    f = DB.BoundingBoxIntersectsFilter(DB.Outline(lo, hi))
    rows = []
    for e in DB.FilteredElementCollector(doc).WherePasses(f).WhereElementIsNotElementType():
        bb = e.get_BoundingBox(None)
        if bb is None:
            continue
        rows.append({"id": e.Id.IntegerValue, "name": elem_name(e), "family": family_name(e), "cat": e.Category.Name if e.Category else None,
                     "u": [round((bb.Min.Y - oy) / IN, 1), round((bb.Max.Y - oy) / IN, 1)],
                     "v": sorted([round(VS * (bb.Min.X - ox) / IN, 1), round(VS * (bb.Max.X - ox) / IN, 1)]),
                     "z": [round((bb.Min.Z - oz) / IN, 1), round((bb.Max.Z - oz) / IN, 1)]})
    out[name] = rows
result["hits"] = out
