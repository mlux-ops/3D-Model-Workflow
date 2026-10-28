# -*- coding: utf-8 -*-
"""Read-only: schedules whose category is Casework (or multi-category), with the sheets they are placed on."""
from Autodesk.Revit import DB

on_sheet = {}
for ssi in DB.FilteredElementCollector(doc).OfClass(DB.ScheduleSheetInstance).ToElements():
    sh = doc.GetElement(ssi.OwnerViewId)
    on_sheet.setdefault(ssi.ScheduleId.IntegerValue, []).append(sh.SheetNumber if isinstance(sh, DB.ViewSheet) else str(ssi.OwnerViewId.IntegerValue))
rows = []
cw = DB.ElementId(DB.BuiltInCategory.OST_Casework).IntegerValue
for vs in DB.FilteredElementCollector(doc).OfClass(DB.ViewSchedule).ToElements():
    if vs.IsTemplate:
        continue
    cat = vs.Definition.CategoryId.IntegerValue
    if cat in (cw, -1):
        rows.append({"id": vs.Id.IntegerValue, "name": DB.Element.Name.GetValue(vs), "category": "Casework" if cat == cw else "multi/none",
                     "sheets": on_sheet.get(vs.Id.IntegerValue, [])})
result["rows"] = rows
