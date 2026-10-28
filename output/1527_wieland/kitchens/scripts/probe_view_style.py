# -*- coding: utf-8 -*-
"""Read-only: display style, detail level, template and filters of views, and the toe / front / carcass material
of given CLAUDE_Base_Cabinet instances. args: {"views": [12544859, 14347656], "cabinets": [18223940]}"""
from Autodesk.Revit import DB

out = {}
for vid in args.get("views", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    tpl = doc.GetElement(v.ViewTemplateId) if v.ViewTemplateId != DB.ElementId.InvalidElementId else None
    cw = DB.ElementId(DB.BuiltInCategory.OST_Casework)
    ogs = v.GetCategoryOverrides(cw)
    out[str(vid)] = {"name": v.Name, "display": str(v.DisplayStyle), "detail": str(v.DetailLevel),
                     "template": DB.Element.Name.GetValue(tpl) if tpl else None,
                     "filters": [DB.Element.Name.GetValue(doc.GetElement(f)) for f in v.GetFilters()],
                     "casework_override_fg_pattern": ogs.SurfaceForegroundPatternId.IntegerValue,
                     "casework_override_color": [ogs.SurfaceForegroundPatternColor.Red, ogs.SurfaceForegroundPatternColor.Green] if ogs.SurfaceForegroundPatternColor.IsValid else None}
cab = {}
for cid in args.get("cabinets", []):
    e = doc.GetElement(DB.ElementId(int(cid)))
    row = {}
    for n in ("Toe Material", "Front Material", "Carcass Material"):
        p = e.LookupParameter(n)
        m = doc.GetElement(p.AsElementId()) if p else None
        row[n] = DB.Element.Name.GetValue(m) if m else None
    cab[str(cid)] = row
mats = {}
for m in DB.FilteredElementCollector(doc).OfClass(DB.Material).ToElements():
    n = DB.Element.Name.GetValue(m)
    if n in ("Laminate, Black", "Stainless steel"):
        mats[n] = {"surface_fg_pattern": m.SurfaceForegroundPatternId.IntegerValue, "color": [m.Color.Red, m.Color.Green, m.Color.Blue]}
result.update({"views": out, "cabinets": cab, "materials": mats})
