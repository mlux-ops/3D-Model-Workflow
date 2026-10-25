# -*- coding: utf-8 -*-
"""Read-only: list loaded families whose name contains `contains`, with symbol ids and names."""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

needle = args.get("contains", "Gap")
rows = []
for f in DB.FilteredElementCollector(doc).OfClass(DB.Family):
    try:
        name = f.Name
    except Exception:
        name = "<invalid>"
    if needle in name:
        rows.append({"id": f.Id.IntegerValue, "name": name, "category": f.FamilyCategory.Name if f.FamilyCategory else None,
                     "symbols": [(s.IntegerValue, elem_name(doc.GetElement(s))) for s in f.GetFamilySymbolIds()],
                     "in_place": f.IsInPlace})
# also any FamilySymbol whose family name contains the needle
syms = []
for s in DB.FilteredElementCollector(doc).OfClass(DB.FamilySymbol):
    try:
        if needle in s.Family.Name or needle in s.FamilyName:
            syms.append((s.Id.IntegerValue, s.FamilyName, elem_name(s)))
    except Exception:
        pass
result["families"] = rows
result["symbols"] = syms
