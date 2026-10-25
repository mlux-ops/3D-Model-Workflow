# -*- coding: utf-8 -*-
"""Read-only deep dump of one element: family/type, parameters with values, nested family instances, and every
solid with its bbox, volume, material and graphics style. args: {"id": 18175505}"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

e = doc.GetElement(DB.ElementId(int(args["id"])))
d = describe(e)


def params(el):
    out = {}
    for p in el.Parameters:
        try:
            n = p.Definition.Name
            if p.StorageType == DB.StorageType.Double:
                v = p.AsValueString() or p.AsDouble()
            elif p.StorageType == DB.StorageType.Integer:
                v = p.AsInteger()
            elif p.StorageType == DB.StorageType.String:
                v = p.AsString()
            else:
                v = p.AsValueString()
            if v not in (None, ""):
                out[n] = v
        except Exception:
            pass
    return out


d["instance_params"] = params(e)
try:
    d["type_params"] = params(doc.GetElement(e.GetTypeId()))
except Exception:
    pass
try:
    subs = e.GetSubComponentIds()
    d["sub_components"] = [{"id": s.IntegerValue, "family": family_name(doc.GetElement(s)), "type": type_name(doc.GetElement(s))} for s in subs]
except Exception:
    d["sub_components"] = None
try:
    d["family_path_hint"] = e.Symbol.Family.get_Parameter(DB.BuiltInParameter.ALL_MODEL_DESCRIPTION).AsString()
except Exception:
    pass


def mat_name(mid):
    if mid is None or mid == DB.ElementId.InvalidElementId:
        return "null"
    m = doc.GetElement(mid)
    return elem_name(m) if m else str(mid.IntegerValue)


opts = DB.Options()
opts.ComputeReferences = False
opts.DetailLevel = DB.ViewDetailLevel.Fine
solids = []
stack = []
for g in e.get_Geometry(opts):
    if isinstance(g, DB.GeometryInstance):
        stack.extend([gg for gg in g.GetInstanceGeometry()])
    else:
        stack.append(g)
while stack:
    g = stack.pop()
    if isinstance(g, DB.GeometryInstance):
        stack.extend([gg for gg in g.GetInstanceGeometry()])
        continue
    if not isinstance(g, DB.Solid) or g.Volume < 1e-7:
        continue
    bb = g.GetBoundingBox()
    mn, mx = bb.Transform.OfPoint(bb.Min), bb.Transform.OfPoint(bb.Max)
    mats = {}
    for f in g.Faces:
        n = mat_name(f.MaterialElementId)
        mats[n] = mats.get(n, 0) + 1
    try:
        gs = doc.GetElement(g.GraphicsStyleId)
        style = elem_name(gs) if gs else None
    except Exception:
        style = None
    solids.append({"size_in": [round((mx.X - mn.X) * 12, 2), round((mx.Y - mn.Y) * 12, 2), round((mx.Z - mn.Z) * 12, 2)],
                   "min": [round(mn.X, 3), round(mn.Y, 3), round(mn.Z, 3)], "vol_in3": round(g.Volume * 1728, 1), "faces": g.Faces.Size,
                   "mats": mats, "style": style})
solids.sort(key=lambda s: (s["min"][2], s["min"][0], s["min"][1]))
d["solids"] = solids
result["element"] = d
