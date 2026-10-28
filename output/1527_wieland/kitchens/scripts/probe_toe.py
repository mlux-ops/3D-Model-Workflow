# -*- coding: utf-8 -*-
"""Read-only: Toe Material of given cabinets, every placed element with a Toe Material parameter, the stainless
material candidates, and every text note mentioning TOE with its owner view. args: {"cabinets": [ids]}"""
from Autodesk.Revit import DB

cab = {}
for cid in args.get("cabinets", []):
    e = doc.GetElement(DB.ElementId(int(cid)))
    p = e.LookupParameter("Toe Material") if e else None
    m = doc.GetElement(p.AsElementId()) if p else None
    cab[str(cid)] = {"family": e.Symbol.Family.Name if e else None, "toe": DB.Element.Name.GetValue(m) if m else None,
                     "toe_id": p.AsElementId().IntegerValue if p else None}
others = []
for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance):
    p = e.LookupParameter("Toe Material")
    if p is not None and str(e.Id.IntegerValue) not in cab:
        m = doc.GetElement(p.AsElementId())
        others.append([e.Id.IntegerValue, e.Symbol.Family.Name, DB.Element.Name.GetValue(m) if m else None])
mats = []
for m in DB.FilteredElementCollector(doc).OfClass(DB.Material):
    n = DB.Element.Name.GetValue(m)
    if "stainless" in n.lower() or n.lower().startswith("steel"):
        mats.append([m.Id.IntegerValue, n])
notes = []
for tn in DB.FilteredElementCollector(doc).OfClass(DB.TextNote):
    if "TOE" in tn.Text.upper():
        v = doc.GetElement(tn.OwnerViewId)
        notes.append({"id": tn.Id.IntegerValue, "view": tn.OwnerViewId.IntegerValue, "view_name": v.Name if v else None,
                      "text": tn.Text})
result.update({"cabinets": cab, "others": others, "materials": mats, "notes": notes})
