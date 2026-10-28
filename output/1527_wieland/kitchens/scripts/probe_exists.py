# -*- coding: utf-8 -*-
"""Read-only: which of the given element ids exist, with class and (for dimensions) the segment values.
args: {"ids": [18219793, ...]}"""
from Autodesk.Revit import DB

rows = []
for i in args["ids"]:
    e = doc.GetElement(DB.ElementId(int(i)))
    if e is None:
        rows.append([i, None])
        continue
    row = [i, e.GetType().Name]
    if isinstance(e, DB.Dimension):
        row.append([s.ValueString for s in e.Segments] if e.NumberOfSegments > 0 else e.ValueString)
    rows.append(row)
result["rows"] = rows
result["missing"] = [r[0] for r in rows if r[1] is None]
