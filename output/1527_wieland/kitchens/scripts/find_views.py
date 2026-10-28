# -*- coding: utf-8 -*-
"""Read-only: views whose name contains any of the given substrings. args: {"contains": ["Interior Room Reference", "CLAUDE_CHECK_CAM_401A"]}"""
from Autodesk.Revit import DB

subs = args.get("contains", [])
rows = []
for v in DB.FilteredElementCollector(doc).OfClass(DB.View):
    if v.IsTemplate:
        continue
    if any(s.lower() in v.Name.lower() for s in subs):
        rows.append({"id": v.Id.IntegerValue, "name": v.Name, "type": str(v.ViewType)})
result["views"] = sorted(rows, key=lambda r: r["name"])
