# -*- coding: utf-8 -*-
"""Read-only: view-owned detail elements (filled regions, detail lines, detail components) of a view, with bbox,
type and creator info. args: {"view": 12544859}"""
from Autodesk.Revit import DB

vid = DB.ElementId(int(args["view"]))
rows = []
for e in DB.FilteredElementCollector(doc, vid).WhereElementIsNotElementType().ToElements():
    if e.OwnerViewId != vid:
        continue
    cat = e.Category.Name if e.Category else ""
    if e.GetType().Name in ("TextNote", "AnnotationSymbol") or "Dimension" in e.GetType().Name:
        continue
    bb = e.get_BoundingBox(doc.GetElement(vid))
    info = DB.WorksharingUtils.GetWorksharingTooltipInfo(doc, e.Id) if doc.IsWorkshared else None
    rows.append({"id": e.Id.IntegerValue, "class": e.GetType().Name, "cat": cat,
                 "type": DB.Element.Name.GetValue(doc.GetElement(e.GetTypeId())) if e.GetTypeId() != DB.ElementId.InvalidElementId else "",
                 "min": [round(bb.Min.X, 3), round(bb.Min.Y, 3), round(bb.Min.Z, 3)] if bb else None,
                 "max": [round(bb.Max.X, 3), round(bb.Max.Y, 3), round(bb.Max.Z, 3)] if bb else None,
                 "creator": info.Creator if info else None, "last_changed_by": info.LastChangedBy if info else None})
result["rows"] = rows
