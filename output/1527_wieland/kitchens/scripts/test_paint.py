# -*- coding: utf-8 -*-
"""Dry-run experiment: which way of obtaining a face lets Document.Paint work on an in-place family face?
args: {"element": 15414248, "material": 205407}"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

e = doc.GetElement(DB.ElementId(int(args["element"])))
mat = DB.ElementId(int(args.get("material", 205407)))
opts = DB.Options()
opts.ComputeReferences = True
opts.DetailLevel = DB.ViewDetailLevel.Fine
tests = []
t = DB.Transaction(doc, "paint test")
t.Start()
geo = e.get_Geometry(opts)
for g in geo:
    if isinstance(g, DB.GeometryInstance):
        for label, coll in (("instance", g.GetInstanceGeometry()), ("symbol", g.GetSymbolGeometry())):
            for s in coll:
                if isinstance(s, DB.Solid) and s.Volume > 1:
                    f = None
                    for ff in s.Faces:
                        if ff.Area > 20:
                            f = ff
                            break
                    if f is None:
                        continue
                    rec = {"path": label, "area": round(f.Area, 1), "ref": f.Reference is not None}
                    if f.Reference is not None:
                        rec["ref_elem"] = f.Reference.ElementId.IntegerValue
                        rec["ref_str"] = f.Reference.ConvertToStableRepresentation(doc)
                    for who in ("inst", "refelem"):
                        eid = e.Id if who == "inst" else (f.Reference.ElementId if f.Reference is not None else e.Id)
                        try:
                            doc.Paint(eid, f, mat)
                            rec[who] = "OK painted=%s" % doc.IsPainted(eid, f)
                        except Exception as ex:
                            rec[who] = "ERR %s" % str(ex).split("\n")[0]
                    tests.append(rec)
                    break
    elif isinstance(g, DB.Solid) and g.Volume > 1:
        rec = {"path": "direct", "faces": g.Faces.Size}
        for ff in g.Faces:
            if ff.Area > 20:
                try:
                    doc.Paint(e.Id, ff, mat)
                    rec["inst"] = "OK painted=%s" % doc.IsPainted(e.Id, ff)
                except Exception as ex:
                    rec["inst"] = "ERR %s" % str(ex).split("\n")[0]
                rec["ref"] = ff.Reference is not None
                break
        tests.append(rec)
# also try via the family's own document? not possible for in-place. Try GetGeometryObjectFromReference round-trip
try:
    r = None
    for g in geo:
        if isinstance(g, DB.GeometryInstance):
            for s in g.GetInstanceGeometry():
                if isinstance(s, DB.Solid):
                    for ff in s.Faces:
                        if ff.Reference is not None and ff.Area > 20:
                            r = ff.Reference
                            break
                if r:
                    break
        if r:
            break
    if r is not None:
        f2 = e.GetGeometryObjectFromReference(r)
        try:
            doc.Paint(e.Id, f2, mat)
            tests.append({"path": "roundtrip", "inst": "OK painted=%s" % doc.IsPainted(e.Id, f2)})
        except Exception as ex:
            tests.append({"path": "roundtrip", "inst": "ERR %s" % str(ex).split("\n")[0], "type": type(f2).__name__})
except Exception as ex:
    tests.append({"path": "roundtrip", "error": str(ex)})
t.RollBack()
result["tests"] = tests
result["family"] = family_name(e)
result["symbol_family_inplace"] = e.Symbol.Family.IsInPlace
