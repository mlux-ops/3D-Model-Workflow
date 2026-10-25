# -*- coding: utf-8 -*-
"""Paint every face of the named DirectShapes with a material (fallback when SolidOptions material does not show).
args: {"ids": [..], "material": 17584005, "dry_run": false}"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

ids = [int(i) for i in args["ids"]]
mat = DB.ElementId(int(args.get("material", 17584005)))
dry_run = bool(args.get("dry_run", False))
opts = DB.Options()
opts.ComputeReferences = True
opts.DetailLevel = DB.ViewDetailLevel.Fine
out = []
t = DB.Transaction(doc, "Paint fluted bands")
t.Start()
for i in ids:
    e = doc.GetElement(DB.ElementId(i))
    n = 0
    err = None
    for g in e.get_Geometry(opts):
        if isinstance(g, DB.Solid):
            for f in g.Faces:
                try:
                    doc.Paint(e.Id, f, mat)
                    n += 1
                except Exception as ex:
                    err = str(ex)
    out.append({"id": i, "painted": n, "error": err})
if dry_run:
    t.RollBack()
else:
    t.Commit()
result["out"] = out
