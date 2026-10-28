# -*- coding: utf-8 -*-
"""Read-only: model elements visible in a view whose bbox intersects a world box, with category, family, material
ids of their geometry and per-element view overrides. args: {"view": 12544859, "box": [x0, x1, y0, y1, z0, z1]}"""
from Autodesk.Revit import DB

v = doc.GetElement(DB.ElementId(int(args["view"])))
b = args["box"]
ol = DB.Outline(DB.XYZ(b[0], b[2], b[4]), DB.XYZ(b[1], b[3], b[5]))
rows = []
for e in DB.FilteredElementCollector(doc, v.Id).WhereElementIsNotElementType().WherePasses(DB.BoundingBoxIntersectsFilter(ol)):
    if e.Category is None or e.Category.CategoryType != DB.CategoryType.Model:
        continue
    ogs = v.GetElementOverrides(e.Id)
    fam = ""
    try:
        fam = e.Symbol.Family.Name
    except Exception:
        pass
    bb = e.get_BoundingBox(None)
    rows.append({"id": e.Id.IntegerValue, "cat": e.Category.Name, "family": fam, "name": DB.Element.Name.GetValue(e),
                 "mats": [DB.Element.Name.GetValue(doc.GetElement(m)) for m in e.GetMaterialIds(False)],
                 "override_fill": ogs.SurfaceForegroundPatternId.IntegerValue, "override_cut": ogs.CutForegroundPatternId.IntegerValue,
                 "min": [round(bb.Min.X, 3), round(bb.Min.Y, 3), round(bb.Min.Z, 3)], "max": [round(bb.Max.X, 3), round(bb.Max.Y, 3), round(bb.Max.Z, 3)]})
result["rows"] = rows
result["view_far"] = [round(v.CropBox.Min.Z, 3), round(v.CropBox.Max.Z, 3)]
