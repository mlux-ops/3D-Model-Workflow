# -*- coding: utf-8 -*-
"""Commit-then-measure variant of probe_lift: apply one change in its own transaction, commit, then read the bbox
in a second pass so a stale in-transaction bounding box cannot mislead.
args: {"id": 18208379, "origin_z": 6.6667, "action": "param" | "move", "value_ft": -0.3833}
"""
from Autodesk.Revit import DB

IN = 1.0 / 12.0
eid = DB.ElementId(int(args["id"]))
oz = float(args["origin_z"])


def zrange():
    bb = doc.GetElement(eid).get_BoundingBox(None)
    return (round((bb.Min.Z - oz) / IN, 2), round((bb.Max.Z - oz) / IN, 2))


before = zrange()
t = DB.Transaction(doc, "probe lift 2")
t.Start()
e = doc.GetElement(eid)
if args["action"] == "param":
    p = e.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
    old = p.AsDouble()
    p.Set(float(args["value_ft"]))
    detail = "offset %.4f -> %.4f" % (old, p.AsDouble())
else:
    DB.ElementTransformUtils.MoveElement(doc, eid, DB.XYZ(0, 0, float(args["value_ft"])))
    detail = "moved dz %.4f" % float(args["value_ft"])
t.Commit()
after = zrange()
result.update({"before": before, "after": after, "detail": detail})
