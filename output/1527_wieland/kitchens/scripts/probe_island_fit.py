# -*- coding: utf-8 -*-
"""Read-only: where do the placed island families really sit, in the island's own (u, v, z) frame?
For each id: location point, bounding box and every solid's extent, all converted to inches from the island origin
(u along the run, v positive into the island from the front plane, z above the level).

args: {"origin": [x, y, z], "v_sign": 1, "ids": [18208036, 18208072, 18208034]}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

ox, oy, oz = [float(v) for v in args["origin"]]
VS = float(args.get("v_sign", 1))
IN = 1.0 / 12.0


def local(p):
    return (round((p.Y - oy) / IN, 2), round(VS * (p.X - ox) / IN, 2), round((p.Z - oz) / IN, 2))


def box_local(bb):
    a, b = local(bb.Min), local(bb.Max)
    return {"u": sorted([a[0], b[0]]), "v": sorted([a[1], b[1]]), "z": sorted([a[2], b[2]])}


opts = DB.Options()
opts.DetailLevel = DB.ViewDetailLevel.Fine
opts.IncludeNonVisibleObjects = False
out = {}
for i in args.get("ids", []):
    e = doc.GetElement(DB.ElementId(int(i)))
    if e is None:
        out[str(i)] = "missing"
        continue
    row = {"name": describe(e)}
    loc = e.Location
    if isinstance(loc, DB.LocationPoint):
        row["location"] = local(loc.Point)
        row["rotation_deg"] = round(loc.Rotation * 180.0 / 3.14159265, 1)
    elif isinstance(loc, DB.LocationCurve):
        row["curve"] = [local(loc.Curve.GetEndPoint(0)), local(loc.Curve.GetEndPoint(1))]
    bb = e.get_BoundingBox(None)
    if bb is not None:
        row["bbox"] = box_local(bb)
    try:
        row["facing"] = [round(e.FacingOrientation.X, 2), round(e.FacingOrientation.Y, 2), round(e.FacingOrientation.Z, 2)]
        row["hand"] = [round(e.HandOrientation.X, 2), round(e.HandOrientation.Y, 2), round(e.HandOrientation.Z, 2)]
    except Exception:
        pass
    solids = []
    for g in (e.get_Geometry(opts) or []):
        items = [g]
        if isinstance(g, DB.GeometryInstance):
            items = list(g.GetInstanceGeometry())
        for s in items:
            if isinstance(s, DB.Solid) and s.Volume > 1e-6:
                b = DB.BoundingBoxXYZ()
                xs, ys, zs = [], [], []
                for f in s.Faces:
                    m = f.Triangulate()
                    if m is None:
                        continue
                    for k in range(m.NumTriangles):
                        tr = m.get_Triangle(k)
                        for q in range(3):
                            p = tr.get_Vertex(q)
                            xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
                if xs:
                    lo, hi = local(DB.XYZ(min(xs), min(ys), min(zs))), local(DB.XYZ(max(xs), max(ys), max(zs)))
                    solids.append({"vol_in3": round(s.Volume / (IN ** 3), 1), "u": sorted([lo[0], hi[0]]), "v": sorted([lo[1], hi[1]]), "z": sorted([lo[2], hi[2]])})
    solids.sort(key=lambda r: -r["vol_in3"])
    row["solids"] = solids[:6]
    out[str(i)] = row
result["elements"] = out
