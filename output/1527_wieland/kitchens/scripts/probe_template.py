# -*- coding: utf-8 -*-
"""Read-only: open a family template as a new family document, list its parameters, reference planes, views,
dimensions and model elements, then close it unsaved. args: {"template": "<abs .rft>"}"""
from Autodesk.Revit import DB

app = uiapp.Application
fd = app.NewFamilyDocument(args["template"])
try:
    fm = fd.FamilyManager
    params = [{"name": p.Definition.Name, "instance": p.IsInstance, "formula": p.Formula} for p in fm.Parameters]
    planes = []
    for rp in DB.FilteredElementCollector(fd).OfClass(DB.ReferencePlane).ToElements():
        planes.append({"id": rp.Id.IntegerValue, "name": rp.Name, "bubble": [round(c, 4) for c in (rp.BubbleEnd.X, rp.BubbleEnd.Y, rp.BubbleEnd.Z)],
                       "free": [round(c, 4) for c in (rp.FreeEnd.X, rp.FreeEnd.Y, rp.FreeEnd.Z)], "normal": [round(c, 3) for c in (rp.Normal.X, rp.Normal.Y, rp.Normal.Z)]})
    views = [{"id": v.Id.IntegerValue, "name": v.Name, "type": str(v.ViewType)} for v in DB.FilteredElementCollector(fd).OfClass(DB.View).ToElements() if not v.IsTemplate]
    dims = []
    for d in DB.FilteredElementCollector(fd).OfClass(DB.Dimension).ToElements():
        lab = None
        try:
            lab = d.FamilyLabel.Definition.Name if d.FamilyLabel else None
        except Exception:
            pass
        dims.append({"id": d.Id.IntegerValue, "label": lab, "value": d.Value, "view": d.OwnerViewId.IntegerValue})
    other = {}
    for e in DB.FilteredElementCollector(fd).WhereElementIsNotElementType().ToElements():
        k = e.GetType().Name
        other[k] = other.get(k, 0) + 1
    result.update({"category": fd.OwnerFamily.FamilyCategory.Name, "params": params, "planes": planes, "views": views, "dims": dims,
                   "types": [t.Name for t in fm.Types], "elements": other,
                   "work_plane_based": fd.OwnerFamily.get_Parameter(DB.BuiltInParameter.FAMILY_WORK_PLANE_BASED).AsInteger()})
finally:
    fd.Close(False)
