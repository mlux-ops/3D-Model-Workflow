# -*- coding: utf-8 -*-
"""Set the Toe Material of CLAUDE_Base_Cabinet instances to a named material and read it back.
args: {"cabinets": [ids], "material": "Stainless steel", "apply": false}"""
from Autodesk.Revit import DB

name = args.get("material", "Stainless steel")
mat = [m for m in DB.FilteredElementCollector(doc).OfClass(DB.Material) if DB.Element.Name.GetValue(m) == name]
if len(mat) != 1:
    raise Exception("expected one material named %r, found %d" % (name, len(mat)))
mat = mat[0]
rows = {}
t = DB.Transaction(doc, "Triplex island toe kicks stainless (Claude 2026-10-26)")
t.Start()
try:
    for cid in args["cabinets"]:
        e = doc.GetElement(DB.ElementId(int(cid)))
        if e is None or e.Symbol.Family.Name != "CLAUDE_Base_Cabinet":
            raise Exception("%s is not a CLAUDE_Base_Cabinet" % cid)
        p = e.LookupParameter("Toe Material")
        before = DB.Element.Name.GetValue(doc.GetElement(p.AsElementId())) if doc.GetElement(p.AsElementId()) else None
        p.Set(mat.Id)
        rows[str(cid)] = {"before": before}
    doc.Regenerate()
    for cid in args["cabinets"]:
        e = doc.GetElement(DB.ElementId(int(cid)))
        rows[str(cid)]["after"] = DB.Element.Name.GetValue(doc.GetElement(e.LookupParameter("Toe Material").AsElementId()))
    if args.get("apply"):
        t.Commit()
    else:
        t.RollBack()
except Exception:
    t.RollBack()
    raise
result.update({"material_id": mat.Id.IntegerValue, "rows": rows, "applied": bool(args.get("apply"))})
