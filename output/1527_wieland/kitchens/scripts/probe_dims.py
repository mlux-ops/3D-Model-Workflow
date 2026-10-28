# -*- coding: utf-8 -*-
"""Read-only: owner view, curve, references and visibility of dimensions by id. args: {"ids": [...], "view": id}"""
from Autodesk.Revit import DB


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


out = []
v = doc.GetElement(DB.ElementId(int(args["view"]))) if args.get("view") else None
for eid in args["ids"]:
    e = doc.GetElement(DB.ElementId(int(eid)))
    d = {"id": eid}
    if e is None:
        d["missing"] = True
        out.append(d)
        continue
    d["owner_view"] = e.OwnerViewId.IntegerValue
    try:
        c = e.Curve
        d["curve"] = [v3(c.GetEndPoint(0)), v3(c.GetEndPoint(1))] if c.IsBound else "unbound origin %s" % v3(c.Origin)
    except Exception as ex:
        d["curve_err"] = str(ex)[:120]
    try:
        d["origin"] = v3(e.Origin)
    except Exception as ex:
        d["origin_err"] = str(ex)[:80]
    try:
        d["refs"] = [[r.ElementId.IntegerValue, str(r.ElementReferenceType)] for r in e.References]
    except Exception as ex:
        d["refs_err"] = str(ex)[:80]
    if v is not None:
        d["hidden_in_view"] = e.IsHidden(v)
        bb = e.get_BoundingBox(v)
        d["bb_in_view"] = [v3(bb.Min), v3(bb.Max)] if bb else None
    d["value"] = e.ValueString if e.NumberOfSegments == 0 else [s.ValueString for s in e.Segments]
    out.append(d)
result["dims"] = out
if v is not None:
    cb = v.CropBox
    result["view_crop"] = [v3(cb.Min), v3(cb.Max), v3(cb.Transform.Origin)]
