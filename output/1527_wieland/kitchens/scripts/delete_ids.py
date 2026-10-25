# -*- coding: utf-8 -*-
"""Delete the given element ids (one transaction). args: {"ids": [15414251], "dry_run": false}
Reports each id's description before deletion so the log shows what went."""
from Autodesk.Revit import DB

execfile(__import__("os").path.join(__import__("os").path.dirname(__file__), "kitchen_lib.py"))
rows = []
t = DB.Transaction(doc, "Delete leftovers")
t.Start()
for i in args.get("ids", []):
    e = doc.GetElement(DB.ElementId(int(i)))
    if e is None:
        rows.append((i, "missing"))
        continue
    rows.append((i, describe(e)))
    doc.Delete(e.Id)
if args.get("dry_run", True):
    t.RollBack()
else:
    t.Commit()
result.update({"deleted": rows, "dry_run": bool(args.get("dry_run", True))})
