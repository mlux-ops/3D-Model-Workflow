# -*- coding: utf-8 -*-
"""Read-only: list the planar faces of given elements (normal, bbox, area, material, painted) so the
upper-cabinet face structure can be read. Small faces (fluting) are summarised by z-band instead of listed.

args: {"ids": [16038629], "min_area": 0.5, "normal_axis": "x"}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

ids = [int(i) for i in args.get("ids", [])]
min_area = float(args.get("min_area", 0.5))
axis = args.get("normal_axis", "x")


def mat_name(mid):
    if mid is None or mid == DB.ElementId.InvalidElementId:
        return "null"
    m = doc.GetElement(mid)
    return elem_name(m) if m else str(mid.IntegerValue)


opts = DB.Options()
opts.ComputeReferences = True
opts.DetailLevel = DB.ViewDetailLevel.Fine
out = []
for eid in ids:
    e = doc.GetElement(DB.ElementId(eid))
    geo = e.get_Geometry(opts)
    big = []
    small = {}
    stack = [g for g in geo]
    si = 0
    while stack:
        g = stack.pop()
        if isinstance(g, DB.GeometryInstance):
            stack.extend([gg for gg in g.GetInstanceGeometry()])
            continue
        if not isinstance(g, DB.Solid) or g.Volume < 1e-6:
            continue
        si += 1
        for f in g.Faces:
            if not isinstance(f, DB.PlanarFace):
                continue
            n = f.FaceNormal
            comp = {"x": n.X, "y": n.Y, "z": n.Z}[axis]
            if abs(comp) < 0.9:
                continue
            bb = f.GetBoundingBox()
            # face bbox is UV; get XYZ via edge points
            xs, ys, zs = [], [], []
            for loop in f.EdgeLoops:
                for ed in loop:
                    for p in ed.Tessellate():
                        xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
            rec = {"solid": si, "n": round(comp, 2), "x": [round(min(xs), 2), round(max(xs), 2)], "y": [round(min(ys), 2), round(max(ys), 2)],
                   "z": [round(min(zs), 2), round(max(zs), 2)], "area": round(f.Area, 2), "mat": mat_name(f.MaterialElementId),
                   "painted": None, "has_ref": f.Reference is not None}
            try:
                if doc.IsPainted(e.Id, f):
                    rec["painted"] = mat_name(doc.GetPaintedMaterial(e.Id, f))
            except Exception:
                pass
            if f.Area >= min_area:
                big.append(rec)
            else:
                key = (si, round(comp), round(min(zs), 1), round(max(zs), 1), rec["mat"])
                small[key] = small.get(key, 0) + 1
    big.sort(key=lambda r: (r["solid"], r["n"], r["z"][0], r["y"][0]))
    out.append({"id": eid, "family": family_name(e), "solids": si, "big_faces": big,
                "small_face_bands": [{"solid": k[0], "n": k[1], "z": [k[2], k[3]], "mat": k[4], "count": v} for k, v in sorted(small.items())]})
result["elements"] = out
