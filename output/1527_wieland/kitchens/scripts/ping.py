# Smoke test for the kitchen-tools exec route. Read-only.
from Autodesk.Revit import DB

log.append("doc title: %s" % doc.Title)
log.append("workshared: %s, modifiable: %s" % (doc.IsWorkshared, doc.IsModifiable))
result["active_view"] = uidoc.ActiveView.Name
result["rooms_named_kitchen"] = [
    (r.Id.IntegerValue, r.get_Parameter(DB.BuiltInParameter.ROOM_NUMBER).AsString())
    for r in DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Rooms).WhereElementIsNotElementType()
    if r.get_Parameter(DB.BuiltInParameter.ROOM_NAME).AsString() == "KITCHEN"
]
