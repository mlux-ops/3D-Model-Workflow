# -*- coding: utf-8 -*-
"""Read-only: annotation symbols and text in views, plus text/dimension types. args: {"views": [ids]}"""
from Autodesk.Revit import DB


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


out = {}
for vid in args.get("views", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    items = []
    for e in DB.FilteredElementCollector(doc, v.Id).WhereElementIsNotElementType():
        cat = e.Category
        if cat is None:
            continue
        cn = cat.Name
        if cn not in ("Generic Annotations", "Text Notes", "Dimensions"):
            continue
        d = {"id": e.Id.IntegerValue, "cat": cn, "class": e.GetType().Name}
        try:
            d["family"] = e.Symbol.Family.Name
            d["type"] = name_of(e.Symbol)
            d["type_id"] = e.Symbol.Id.IntegerValue
        except Exception:
            d["type"] = name_of(doc.GetElement(e.GetTypeId()))
            d["type_id"] = e.GetTypeId().IntegerValue
        try:
            loc = e.Location
            if hasattr(loc, "Point"):
                d["loc"] = v3(loc.Point)
        except Exception:
            pass
        if isinstance(e, DB.TextNote):
            d["text"] = e.Text.strip()
            d["coord"] = v3(e.Coord)
            d["width"] = round(e.Width, 3)
            d["leaders"] = e.LeaderCount
            d["halign"] = str(e.HorizontalAlignment)
        if isinstance(e, DB.Dimension):
            try:
                c = e.Curve
                d["line"] = [v3(c.GetEndPoint(0)), v3(c.GetEndPoint(1))]
            except Exception:
                pass
            d["type"] = name_of(e.DimensionType)
            d["type_id"] = e.DimensionType.Id.IntegerValue
            d["value"] = e.ValueString if e.NumberOfSegments == 0 else [s.ValueString for s in e.Segments]
        if cn == "Generic Annotations":
            ps = {}
            for p in e.Parameters:
                try:
                    if p.HasValue and p.StorageType == DB.StorageType.String and p.AsString():
                        ps[p.Definition.Name] = p.AsString()
                except Exception:
                    pass
            d["string_params"] = ps
            bb = e.get_BoundingBox(v)
            d["bb"] = [v3(bb.Min), v3(bb.Max)] if bb else None
        items.append(d)
    out[str(vid)] = {"name": v.Name, "items": items}
result["views"] = out

tt = {}
for t in DB.FilteredElementCollector(doc).OfClass(DB.TextNoteType):
    tt[name_of(t)] = t.Id.IntegerValue
result["text_types"] = tt
dt = {}
for t in DB.FilteredElementCollector(doc).OfClass(DB.DimensionType):
    try:
        if t.StyleType == DB.DimensionStyleType.Linear:
            dt[name_of(t)] = t.Id.IntegerValue
    except Exception:
        pass
result["dim_types"] = dt
