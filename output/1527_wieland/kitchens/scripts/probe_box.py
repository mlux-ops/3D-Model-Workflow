# -*- coding: utf-8 -*-
"""Read-only: every element (any category, non-type) whose bbox intersects a box, with family/type/category/bbox.
args: {"boxes": {"401B oven bay": [x0, x1, y0, y1, z0, z1], ...}, "skip": ["Grout", "Facade", "SURROUNDING"]}"""
from Autodesk.Revit import DB


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


skip = args.get("skip", ["Grout", "Facade", "SURROUNDING"])
out = {}
for label, b in args["boxes"].items():
    ol = DB.Outline(DB.XYZ(b[0], b[2], b[4]), DB.XYZ(b[1], b[3], b[5]))
    rows = []
    for e in DB.FilteredElementCollector(doc).WhereElementIsNotElementType().WherePasses(DB.BoundingBoxIntersectsFilter(ol)):
        cat = e.Category
        if cat is None or cat.CategoryType != DB.CategoryType.Model:
            continue
        bb = e.get_BoundingBox(None)
        if bb is None:
            continue
        fam = ""
        try:
            fam = e.Symbol.Family.Name
        except Exception:
            pass
        nm = name_of(e)
        if any(s in fam or s in nm for s in skip):
            continue
        # skip whole-building elements
        if (bb.Max.X - bb.Min.X) > 30 or (bb.Max.Y - bb.Min.Y) > 30 or (bb.Max.Z - bb.Min.Z) > 30:
            continue
        d = {"id": e.Id.IntegerValue, "cat": cat.Name, "family": fam, "name": nm, "min": v3(bb.Min), "max": v3(bb.Max),
             "class": e.GetType().Name}
        try:
            d["type"] = name_of(e.Symbol)
        except Exception:
            pass
        try:
            d["level"] = doc.GetElement(e.LevelId).Name if e.LevelId != DB.ElementId.InvalidElementId else None
        except Exception:
            pass
        try:
            d["facing"] = v3(e.FacingOrientation)
        except Exception:
            pass
        rows.append(d)
    rows.sort(key=lambda r: (r["cat"], r["min"][2]))
    out[label] = rows
result["boxes"] = out
