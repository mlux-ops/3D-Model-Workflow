# -*- coding: utf-8 -*-
"""Read-only: fire horizontal rays from inside a kitchen toward a wall and report, per ray, the first element
hit, the hit x, the face material and any painted material. Tells what is actually rendered at each height.

args: {"origin_x": -545.0, "dir_x": -1, "y": 189.0, "zs": [12.5, 13.0, ...]}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

ox = float(args["origin_x"])
dx = float(args.get("dir_x", -1))
y = float(args["y"])
zs = [float(z) for z in args["zs"]]

view3d = None
for v in DB.FilteredElementCollector(doc).OfClass(DB.View3D):
    if not v.IsTemplate and not v.IsPerspective and not v.IsSectionBoxActive:
        view3d = v
        break
if view3d is None:
    for v in DB.FilteredElementCollector(doc).OfClass(DB.View3D):
        if not v.IsTemplate:
            view3d = v
            break


def mat_name(mid):
    if mid is None or mid == DB.ElementId.InvalidElementId:
        return "null"
    m = doc.GetElement(mid)
    return elem_name(m) if m else str(mid.IntegerValue)


ri = DB.ReferenceIntersector(view3d)
ri.FindReferencesInRevitLinks = False
ri.TargetType = DB.FindReferenceTarget.Face
rows = []
for z in zs:
    origin = DB.XYZ(ox, y, z)
    hits = ri.Find(origin, DB.XYZ(dx, 0, 0))
    best = None
    for h in hits:
        if best is None or h.Proximity < best.Proximity:
            best = h
    if best is None:
        rows.append({"z": z, "hit": None})
        continue
    ref = best.GetReference()
    e = doc.GetElement(ref.ElementId)
    face = None
    try:
        face = e.GetGeometryObjectFromReference(ref)
    except Exception:
        pass
    row = {"z": z, "element": ref.ElementId.IntegerValue, "family": family_name(e), "category": e.Category.Name if e.Category else None,
           "hit_x": round(ref.GlobalPoint.X, 3), "distance": round(best.Proximity, 3)}
    if isinstance(face, DB.Face):
        row["face_material"] = mat_name(face.MaterialElementId)
        try:
            row["painted"] = mat_name(doc.GetPaintedMaterial(e.Id, face)) if doc.IsPainted(e.Id, face) else None
        except Exception as ex:
            row["painted"] = "err %s" % ex
        row["face_area"] = round(face.Area, 2)
    rows.append(row)
result["view"] = elem_name(view3d)
result["rays"] = rows
