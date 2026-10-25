# -*- coding: utf-8 -*-
"""Find out which mechanism actually raises a given family instance, by trying each one and measuring the bbox.
args: {"id": 18208374, "target_z_in": 5.25, "origin_z": 6.6667, "mode": "bottom" | "top", "commit": false}
Tries, in order: INSTANCE_ELEVATION_PARAM, INSTANCE_FREE_HOST_OFFSET_PARAM, "Offset from Host"/"Elevation from Level"
by name, then ElementTransformUtils.MoveElement. Reports the bbox after each attempt; keeps the first that works.
"""
from Autodesk.Revit import DB

IN = 1.0 / 12.0
eid = DB.ElementId(int(args["id"]))
oz = float(args["origin_z"])
target = oz + float(args["target_z_in"]) * IN
mode = args.get("mode", "bottom")
commit = bool(args.get("commit", False))


def measure():
    doc.Regenerate()
    bb = doc.GetElement(eid).get_BoundingBox(None)
    return (round((bb.Min.Z - oz) / IN, 2), round((bb.Max.Z - oz) / IN, 2))


def current():
    bb = doc.GetElement(eid).get_BoundingBox(None)
    return bb.Min.Z if mode == "bottom" else bb.Max.Z


tried = []
t = DB.Transaction(doc, "probe lift")
t.Start()
e = doc.GetElement(eid)
ok = False
params = [("INSTANCE_ELEVATION_PARAM", e.get_Parameter(DB.BuiltInParameter.INSTANCE_ELEVATION_PARAM)),
          ("INSTANCE_FREE_HOST_OFFSET_PARAM", e.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)),
          ("Offset from Host", e.LookupParameter("Offset from Host")), ("Elevation from Level", e.LookupParameter("Elevation from Level")),
          ("Offset", e.LookupParameter("Offset"))]
for name, p in params:
    if p is None or p.IsReadOnly:
        tried.append((name, "absent" if p is None else "read-only"))
        continue
    before = p.AsDouble()
    delta = target - current()
    p.Set(before + delta)
    m = measure()
    tried.append((name, "set %.3f -> bbox z %s" % (before + delta, m)))
    if abs(current() - target) < 0.002:
        ok = name
        break
    p.Set(before)
    doc.Regenerate()
if not ok:
    delta = target - current()
    DB.ElementTransformUtils.MoveElement(doc, eid, DB.XYZ(0, 0, delta))
    m = measure()
    tried.append(("MoveElement", "dz %.3f -> bbox z %s" % (delta, m)))
    if abs(current() - target) < 0.002:
        ok = "MoveElement"
if ok and commit:
    t.Commit()
else:
    t.RollBack()
result.update({"worked": ok, "tried": tried, "committed": bool(ok and commit)})
