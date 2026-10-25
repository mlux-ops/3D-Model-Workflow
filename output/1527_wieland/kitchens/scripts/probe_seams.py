# -*- coding: utf-8 -*-
"""Read-only probe for the seam work:
 1. can the in-place cabinets be cut by instance voids (InstanceVoidCutUtils.CanBeCutWithVoid)?
 2. model lines inside a kitchen envelope (the door/drawer division lines drawn on cabinet faces)
 3. thin faces on a reference cabinet (existing 3/32 in gaps): faces narrower than 0.02 ft, grouped
 4. front faces of a fridge family instance (door / drawer panel rectangles)
args: {"kitchen": "401B", "cut_test_ids": [15414248, 15414256], "gap_ref_ids": [12288086, 16038629], "fridge_id": 15414257}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

x0, x1, y0, y1, z0, z1 = ENVELOPES[args.get("kitchen", "401B")]
opts = DB.Options()
opts.ComputeReferences = True
opts.DetailLevel = DB.ViewDetailLevel.Fine

# 1 void-cut support
cut = []
for i in args.get("cut_test_ids", []):
    e = doc.GetElement(DB.ElementId(int(i)))
    try:
        cut.append({"id": i, "family": family_name(e), "can_cut": DB.InstanceVoidCutUtils.CanBeCutWithVoid(e)})
    except Exception as ex:
        cut.append({"id": i, "error": str(ex)})
result["void_cut"] = cut

# 2 model lines in envelope
lines = []
for c in DB.FilteredElementCollector(doc).OfClass(DB.CurveElement):
    if not isinstance(c, DB.ModelCurve):
        continue
    crv = c.GeometryCurve
    try:
        a, b = crv.GetEndPoint(0), crv.GetEndPoint(1)
    except Exception:
        continue
    mx, my, mz = (a.X + b.X) / 2, (a.Y + b.Y) / 2, (a.Z + b.Z) / 2
    if x0 <= mx <= x1 and y0 <= my <= y1 and z0 <= mz <= z1 + 2:
        lines.append({"id": c.Id.IntegerValue, "a": [round(a.X, 3), round(a.Y, 3), round(a.Z, 3)], "b": [round(b.X, 3), round(b.Y, 3), round(b.Z, 3)],
                      "len": round(crv.Length, 3), "style": elem_name(c.LineStyle) if c.LineStyle else None,
                      "plane": None})
    if len(lines) > 400:
        break
result["model_lines"] = lines

# 3 thin faces = existing gaps
gaps = []
for i in args.get("gap_ref_ids", []):
    e = doc.GetElement(DB.ElementId(int(i)))
    thin = []
    for g in e.get_Geometry(opts):
        stack = [g]
        while stack:
            s = stack.pop()
            if isinstance(s, DB.GeometryInstance):
                stack.extend([gg for gg in s.GetInstanceGeometry()])
                continue
            if not isinstance(s, DB.Solid):
                continue
            for f in s.Faces:
                if not isinstance(f, DB.PlanarFace):
                    continue
                xs, ys, zs = [], [], []
                for loop in f.EdgeLoops:
                    for ed in loop:
                        for p in ed.Tessellate():
                            xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
                dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
                dims = sorted([dx, dy, dz])
                if 0.004 < dims[1] < 0.02 and dims[2] > 0.5:
                    n = f.FaceNormal
                    thin.append({"n": [round(n.X, 1), round(n.Y, 1), round(n.Z, 1)], "dx": round(dx, 4), "dy": round(dy, 4), "dz": round(dz, 4),
                                 "x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)], "z": [round(min(zs), 3), round(max(zs), 3)]})
    gaps.append({"id": i, "family": family_name(e), "thin_faces": thin[:60], "thin_count": len(thin)})
result["gaps"] = gaps

# 4 fridge front panels
fid = args.get("fridge_id")
if fid:
    e = doc.GetElement(DB.ElementId(int(fid)))
    bb = bbox(e)
    faces = []
    for g in e.get_Geometry(opts):
        stack = [g]
        while stack:
            s = stack.pop()
            if isinstance(s, DB.GeometryInstance):
                stack.extend([gg for gg in s.GetInstanceGeometry()])
                continue
            if not isinstance(s, DB.Solid):
                continue
            for f in s.Faces:
                if not isinstance(f, DB.PlanarFace) or f.Area < 0.3:
                    continue
                n = f.FaceNormal
                xs, ys, zs = [], [], []
                for loop in f.EdgeLoops:
                    for ed in loop:
                        for p in ed.Tessellate():
                            xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
                faces.append({"n": [round(n.X, 2), round(n.Y, 2), round(n.Z, 2)], "area": round(f.Area, 2),
                              "x": [round(min(xs), 3), round(max(xs), 3)], "y": [round(min(ys), 3), round(max(ys), 3)], "z": [round(min(zs), 3), round(max(zs), 3)]})
    faces.sort(key=lambda r: (-abs(r["n"][0]), r["x"][0], r["z"][0]))
    result["fridge"] = {"id": fid, "family": family_name(e), "bbox": [[round(bb.Min.X, 3), round(bb.Min.Y, 3), round(bb.Min.Z, 3)], [round(bb.Max.X, 3), round(bb.Max.Y, 3), round(bb.Max.Z, 3)]],
                        "faces": faces[:80], "host": e.Host.Id.IntegerValue if e.Host else None}
