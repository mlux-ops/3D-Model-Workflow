# -*- coding: utf-8 -*-
"""Read-only: (a) Line geometry objects carried by in-place families (their model lines = seam layout),
(b) horizontal / vertical edges on the front plane of a family instance (fridge panel divisions).
args: {"line_ids": [15414248, 15414256, 15414236, 18175505], "fridge_id": 15414257, "front_axis": "y", "front_sign": -1}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

opts = DB.Options()
opts.ComputeReferences = False
opts.DetailLevel = DB.ViewDetailLevel.Fine
opts.IncludeNonVisibleObjects = True


def walk(geo):
    # a plain list, not a generator: IronPython's exec of generator closures crashes with a Linq cast error
    out_items = []
    stack = [g for g in geo]
    while stack:
        g = stack.pop()
        if isinstance(g, DB.GeometryInstance):
            stack.extend([gg for gg in g.GetInstanceGeometry()])
        else:
            out_items.append(g)
    return out_items


out = {}
for i in args.get("line_ids", []):
    e = doc.GetElement(DB.ElementId(int(i)))
    lines = []
    for g in walk(e.get_Geometry(opts)):
        if isinstance(g, DB.Curve) and not isinstance(g, DB.Solid):
            try:
                a, b = g.GetEndPoint(0), g.GetEndPoint(1)
            except Exception:
                continue
            lines.append({"a": [round(a.X, 3), round(a.Y, 3), round(a.Z, 3)], "b": [round(b.X, 3), round(b.Y, 3), round(b.Z, 3)], "len": round(g.Length, 3),
                          "style": (elem_name(doc.GetElement(g.GraphicsStyleId)) if g.GraphicsStyleId != DB.ElementId.InvalidElementId else None)})
    lines.sort(key=lambda l: (l["a"][0], l["a"][1], l["a"][2]))
    out[str(i)] = {"family": family_name(e), "count": len(lines), "lines": lines[:300]}
result["family_lines"] = out

fid = args.get("fridge_id")
if fid:
    e = doc.GetElement(DB.ElementId(int(fid)))
    bb = bbox(e)
    axis = args.get("front_axis", "y")
    sign = float(args.get("front_sign", -1))
    front = (bb.Min.Y if sign < 0 else bb.Max.Y) if axis == "y" else (bb.Min.X if sign < 0 else bb.Max.X)
    edges = {}
    nsol = 0
    for g in walk(e.get_Geometry(opts)):
        if isinstance(g, DB.Solid) and g.Edges.Size > 0:
            nsol += 1
            for ed in g.Edges:
                try:
                    pts = ed.Tessellate()
                except Exception:
                    continue
                if len(pts) < 2:
                    continue
                a, b = pts[0], pts[-1]
                fa = a.Y if axis == "y" else a.X
                fb = b.Y if axis == "y" else b.X
                if abs(fa - front) > 0.06 or abs(fb - front) > 0.06:
                    continue
                L = a.DistanceTo(b)
                if L < 0.5:
                    continue
                if abs(a.Z - b.Z) < 0.01:
                    key = ("H", round(a.Z, 2))
                    span = sorted([round(a.X if axis == "y" else a.Y, 2), round(b.X if axis == "y" else b.Y, 2)])
                else:
                    u = a.X if axis == "y" else a.Y
                    key = ("V", round(u, 2))
                    span = sorted([round(a.Z, 2), round(b.Z, 2)])
                edges.setdefault(key, []).append(span)
    result["fridge"] = {"bbox": [[round(bb.Min.X, 3), round(bb.Min.Y, 3), round(bb.Min.Z, 3)], [round(bb.Max.X, 3), round(bb.Max.Y, 3), round(bb.Max.Z, 3)]],
                        "front": round(front, 3), "solids": nsol,
                        "edges": [{"kind": k[0], "at": k[1], "spans": v[:6]} for k, v in sorted(edges.items())]}
