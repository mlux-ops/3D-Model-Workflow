# -*- coding: utf-8 -*-
"""Read-only: filled regions, red dims, keynotes and texts in the oven bay of elevation views, plus loaded oven
family symbols. args: {"views": [12578037, 12076863], "y_range": [176.5, 182.0]}"""
from Autodesk.Revit import DB


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


y0, y1 = args.get("y_range", [176.5, 182.0])
out = {}
for vid in args["views"]:
    v = doc.GetElement(DB.ElementId(int(vid)))
    rows = []
    for e in DB.FilteredElementCollector(doc, v.Id).WhereElementIsNotElementType():
        cat = e.Category
        if cat is None:
            continue
        cn = cat.Name
        if cn not in ("Detail Items", "Dimensions", "Generic Annotations", "Text Notes", "Lines"):
            continue
        bb = e.get_BoundingBox(v)
        if bb is None:
            continue
        if bb.Max.Y < y0 or bb.Min.Y > y1:
            continue
        d = {"id": e.Id.IntegerValue, "cat": cn, "class": e.GetType().Name, "min": v3(bb.Min), "max": v3(bb.Max)}
        if isinstance(e, DB.FilledRegion):
            d["type"] = name_of(doc.GetElement(e.GetTypeId()))
            loops = []
            for loop in e.GetBoundaries():
                pts = []
                for c in loop:
                    pts.append(v3(c.GetEndPoint(0)))
                loops.append(pts)
            d["loops"] = loops
        elif isinstance(e, DB.Dimension):
            d["type"] = name_of(e.DimensionType)
            d["value"] = e.ValueString if e.NumberOfSegments == 0 else [s.ValueString for s in e.Segments]
            try:
                c = e.Curve
                d["origin"] = v3(c.Origin)
                d["dir"] = v3(c.Direction)
            except Exception:
                pass
        elif isinstance(e, DB.TextNote):
            d["text"] = e.Text.strip()[:40]
            d["coord"] = v3(e.Coord)
        elif cn == "Generic Annotations":
            p = e.LookupParameter("Keynote Number")
            d["keynote"] = p.AsString() if p else None
            d["loc"] = v3(e.Location.Point)
        elif cn == "Lines":
            try:
                c = e.GeometryCurve
                d["p"] = [v3(c.GetEndPoint(0)), v3(c.GetEndPoint(1))]
                d["style"] = name_of(e.LineStyle)
            except Exception:
                pass
        rows.append(d)
    rows.sort(key=lambda r: (r["cat"], r["min"][2]))
    out[str(vid)] = {"name": v.Name, "rows": rows}
result["views"] = out

syms = []
for fs in DB.FilteredElementCollector(doc).OfClass(DB.FamilySymbol):
    fn = fs.Family.Name
    if any(k in fn.upper() for k in ("H7", "H 7", "OVEN", "MIELE")):
        syms.append({"id": fs.Id.IntegerValue, "family": fn, "type": name_of(fs), "cat": fs.Category.Name if fs.Category else None,
                     "active": fs.IsActive})
result["oven_symbols"] = syms
