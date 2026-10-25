# -*- coding: utf-8 -*-
"""Read-only: text notes (and keynote/tag text) in the given views. args: {"view_ids": [17992826, 17992833]}"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

out = {}
for vid in args.get("view_ids", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    rows = []
    for tn in DB.FilteredElementCollector(doc, v.Id).OfClass(DB.TextNote):
        p = tn.Coord
        rows.append({"x": round(p.X, 2), "y": round(p.Y, 2), "text": tn.Text})
    rows.sort(key=lambda r: (-r["y"], r["x"]))
    # schedule-like tables may be drafting view with lines only; also grab generic annotations' text params
    for e in DB.FilteredElementCollector(doc, v.Id).OfCategory(DB.BuiltInCategory.OST_GenericAnnotation):
        for pn in ("Text", "Label", "Note"):
            prm = e.LookupParameter(pn)
            if prm and prm.AsString():
                rows.append({"x": None, "y": None, "text": "[%s] %s" % (pn, prm.AsString())})
    out[str(vid)] = {"name": elem_name(v), "type": str(v.ViewType), "count": len(rows), "rows": rows}
result["views"] = out
