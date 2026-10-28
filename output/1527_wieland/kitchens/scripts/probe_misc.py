# -*- coding: utf-8 -*-
"""Read-only probes. args: {"view_elem": [[view_id, elem_id], ...], "elems": [ids], "markers_in": view_id}

view_elem: is the element collected in that view (visible) and why not (category hidden? filter?).
elems: name/family/type/material/bbox and the main parameters of each element.
markers_in: elevation markers in a plan view with their sheet/detail text.
"""
from Autodesk.Revit import DB


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


out = {}
ve = []
for vid, eid in args.get("view_elem", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    e = doc.GetElement(DB.ElementId(int(eid)))
    ids = [x.Id.IntegerValue for x in DB.FilteredElementCollector(doc, v.Id).WhereElementIsNotElementType()]
    cat = e.Category
    d = {"view": v.Name, "elem": name_of(e), "in_view_collector": int(eid) in ids,
         "cat": cat.Name if cat else None,
         "cat_hidden": v.GetCategoryHidden(cat.Id) if cat else None,
         "hidden_in_view": e.IsHidden(v),
         "workset": e.WorksetId.IntegerValue,
         "phase_created": e.get_Parameter(DB.BuiltInParameter.PHASE_CREATED).AsValueString() if e.get_Parameter(DB.BuiltInParameter.PHASE_CREATED) else None,
         "view_phase": v.get_Parameter(DB.BuiltInParameter.VIEW_PHASE).AsValueString(),
         "bb_in_view": None}
    bb = e.get_BoundingBox(v)
    if bb:
        d["bb_in_view"] = [v3(bb.Min), v3(bb.Max)]
    try:
        d["design_option"] = name_of(e.DesignOption) if e.DesignOption else None
    except Exception:
        pass
    ve.append(d)
out["view_elem"] = ve

els = []
for eid in args.get("elems", []):
    e = doc.GetElement(DB.ElementId(int(eid)))
    if e is None:
        els.append({"id": eid, "missing": True})
        continue
    bb = e.get_BoundingBox(None)
    d = {"id": eid, "name": name_of(e), "cat": e.Category.Name if e.Category else None,
         "bb": [v3(bb.Min), v3(bb.Max)] if bb else None, "params": {}}
    try:
        d["family"] = e.Symbol.Family.Name
        d["type"] = name_of(e.Symbol)
    except Exception:
        pass
    for p in e.Parameters:
        try:
            if p.HasValue:
                d["params"][p.Definition.Name] = p.AsValueString() or p.AsString()
        except Exception:
            pass
    mats = []
    try:
        for mid in e.GetMaterialIds(False):
            mats.append(name_of(doc.GetElement(mid)))
    except Exception:
        pass
    d["materials"] = mats
    els.append(d)
out["elems"] = els

if args.get("markers_in"):
    v = doc.GetElement(DB.ElementId(int(args["markers_in"])))
    mk = []
    for e in DB.FilteredElementCollector(doc, v.Id).OfCategory(DB.BuiltInCategory.OST_Elev).WhereElementIsNotElementType():
        d = {"id": e.Id.IntegerValue, "class": e.GetType().Name, "name": name_of(e), "type": name_of(doc.GetElement(e.GetTypeId()))}
        try:
            d["params"] = {}
            for p in e.Parameters:
                if p.HasValue:
                    d["params"][p.Definition.Name] = p.AsValueString() or p.AsString()
        except Exception:
            pass
        bb = e.get_BoundingBox(v)
        d["bb"] = [v3(bb.Min), v3(bb.Max)] if bb else None
        mk.append(d)
    out["markers"] = mk
result.update(out)
