# -*- coding: utf-8 -*-
"""Read-only: detail lines (view-specific) in the given elevation views, with endpoints in model coordinates,
plus each view's origin / direction, and the front faces of a family instance (fridge) above a small area.
args: {"view_ids": [12578037, ...], "fridge_id": 15414257, "min_area": 0.05}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

views = {}
for vid in args.get("view_ids", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    rows = []
    col = DB.FilteredElementCollector(doc, v.Id).OfClass(DB.CurveElement)
    for c in col:
        if not isinstance(c, DB.DetailCurve):
            continue
        crv = c.GeometryCurve
        try:
            a, b = crv.GetEndPoint(0), crv.GetEndPoint(1)
        except Exception:
            continue
        rows.append({"id": c.Id.IntegerValue, "a": [round(a.X, 3), round(a.Y, 3), round(a.Z, 3)], "b": [round(b.X, 3), round(b.Y, 3), round(b.Z, 3)],
                     "len": round(crv.Length, 3), "style": elem_name(c.LineStyle) if c.LineStyle else None, "type": type(crv).__name__})
    views[str(vid)] = {"name": elem_name(v), "origin": [round(v.Origin.X, 3), round(v.Origin.Y, 3), round(v.Origin.Z, 3)],
                       "dir": [round(v.ViewDirection.X, 2), round(v.ViewDirection.Y, 2), round(v.ViewDirection.Z, 2)],
                       "right": [round(v.RightDirection.X, 2), round(v.RightDirection.Y, 2), round(v.RightDirection.Z, 2)],
                       "count": len(rows), "lines": rows}
result["views"] = views

fid = args.get("fridge_id")
if fid:
    opts = DB.Options()
    opts.ComputeReferences = False
    opts.DetailLevel = DB.ViewDetailLevel.Fine
    min_area = float(args.get("min_area", 0.05))
    e = doc.GetElement(DB.ElementId(int(fid)))
    faces = []
    nsolid = 0
    for g in e.get_Geometry(opts):
        stack = [g]
        while stack:
            s = stack.pop()
            if isinstance(s, DB.GeometryInstance):
                stack.extend([gg for gg in s.GetInstanceGeometry()])
                continue
            if not isinstance(s, DB.Solid):
                continue
            nsolid += 1
            for f in s.Faces:
                if f.Area < min_area:
                    continue
                try:
                    n = f.ComputeNormal(DB.UV(0.5, 0.5))
                except Exception:
                    continue
                xs, ys, zs = [], [], []
                for loop in f.EdgeLoops:
                    for ed in loop:
                        for p in ed.Tessellate():
                            xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
                faces.append({"n": [round(n.X, 2), round(n.Y, 2), round(n.Z, 2)], "area": round(f.Area, 3), "planar": isinstance(f, DB.PlanarFace),
                              "x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)], "z": [round(min(zs), 3), round(max(zs), 3)]})
    faces.sort(key=lambda r: (r["y"][0], r["z"][0], r["x"][0]))
    result["fridge"] = {"solids": nsolid, "faces": faces}
