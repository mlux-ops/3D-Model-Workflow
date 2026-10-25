# -*- coding: utf-8 -*-
"""Read-only, building-wide: every Casework element (in-place or loaded) that has solid geometry higher than
`upper_from` ft above its own level, with the materials of those upper solids and of the rest. Used to find
every upper cabinet in the model.

args: {"upper_from": 5.0}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

upper_from = float(args.get("upper_from", 5.0))
levels = sorted([(l.ProjectElevation, elem_name(l)) for l in DB.FilteredElementCollector(doc).OfClass(DB.Level)])


def level_for(z):
    best = None
    for elev, name in levels:
        if elev <= z + 0.5:
            best = (elev, name)
    return best or levels[0]


def mat_name(mid):
    if mid is None or mid == DB.ElementId.InvalidElementId:
        return "null"
    m = doc.GetElement(mid)
    return elem_name(m) if m else str(mid.IntegerValue)


opts = DB.Options()
opts.ComputeReferences = False
opts.DetailLevel = DB.ViewDetailLevel.Fine
rows = []
for e in DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Casework).WhereElementIsNotElementType():
    bb = bbox(e)
    if bb is None:
        continue
    elev, lname = level_for(bb.Min.Z)
    if bb.Max.Z - elev < upper_from:
        continue
    geo = e.get_Geometry(opts)
    if geo is None:
        continue
    upper = {}
    lower = {}
    n_up = 0
    stack = [g for g in geo]
    while stack:
        g = stack.pop()
        if isinstance(g, DB.GeometryInstance):
            stack.extend([gg for gg in g.GetInstanceGeometry()])
            continue
        if not isinstance(g, DB.Solid) or g.Volume < 0.02:
            continue
        sb = g.GetBoundingBox()
        mn, mx = sb.Transform.OfPoint(sb.Min), sb.Transform.OfPoint(sb.Max)
        zc = (mn.Z + mx.Z) / 2.0
        target = upper if zc - elev >= upper_from else lower
        if target is upper:
            n_up += 1
        for f in g.Faces:
            nm = mat_name(f.MaterialElementId)
            target[nm] = target.get(nm, 0) + 1
    if n_up == 0:
        continue
    c = centre(bb)
    unit = "B(north)" if c.X < PLANE_X else "A(south)"
    rows.append({"id": e.Id.IntegerValue, "family": family_name(e), "in_place": is_in_place(e), "level": lname,
                 "unit": unit, "centre": [round(c.X, 1), round(c.Y, 1), round(c.Z, 1)],
                 "top_above_level": round(bb.Max.Z - elev, 2), "upper_solids": n_up,
                 "upper_face_materials": upper, "lower_face_materials": lower})
rows.sort(key=lambda r: (r["level"], r["unit"], r["centre"][1]))
result["count"] = len(rows)
result["rows"] = rows
result["materials"] = {elem_name(m): m.Id.IntegerValue for m in DB.FilteredElementCollector(doc).OfClass(DB.Material)
                       if "Cabinet" in elem_name(m) or "Laminate" in elem_name(m) or "Veneer" in elem_name(m)}
