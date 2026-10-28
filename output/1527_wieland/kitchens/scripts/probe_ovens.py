# -*- coding: utf-8 -*-
"""Read-only: every Miele oven / speed-oven instance in the four kitchens with bbox, level, host, offset,
plus the casework elements (DirectShape panels, voids, strips, in-place families) that overlap each oven bay.
args: {} """
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


ovens = []
for e in DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_SpecialityEquipment).WhereElementIsNotElementType():
    fam = ""
    try:
        fam = e.Symbol.Family.Name
    except Exception:
        continue
    if "H7" not in fam.replace(" ", "") and "H 7" not in fam:
        continue
    bb = e.get_BoundingBox(None)
    if bb is None:
        continue
    d = {"id": e.Id.IntegerValue, "family": fam, "type": name_of(e.Symbol), "min": v3(bb.Min), "max": v3(bb.Max)}
    try:
        d["level"] = doc.GetElement(e.LevelId).Name if e.LevelId != DB.ElementId.InvalidElementId else None
    except Exception:
        d["level"] = None
    try:
        d["host"] = name_of(e.Host) if e.Host else None
        d["host_id"] = e.Host.Id.IntegerValue if e.Host else None
    except Exception:
        d["host"] = None
    for bip, key in ((DB.BuiltInParameter.INSTANCE_ELEVATION_PARAM, "elevation"),
                     (DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM, "host_offset"),
                     (DB.BuiltInParameter.FAMILY_LEVEL_PARAM, "level_param")):
        p = e.get_Parameter(bip)
        if p is not None and p.HasValue:
            d[key] = p.AsValueString()
    try:
        loc = e.Location
        d["loc"] = v3(loc.Point) if hasattr(loc, "Point") else None
    except Exception:
        pass
    try:
        d["facing"] = v3(e.FacingOrientation)
        d["hand"] = v3(e.HandOrientation)
    except Exception:
        pass
    # which kitchen
    cx = (bb.Min.X + bb.Max.X) / 2.0
    cy = (bb.Min.Y + bb.Max.Y) / 2.0
    cz = (bb.Min.Z + bb.Max.Z) / 2.0
    d["kitchen"] = None
    for k, (x0, x1, y0, y1, z0, z1) in ENVELOPES.items():
        if x0 <= cx <= x1 and y0 <= cy <= y1 and z0 <= cz <= z1:
            d["kitchen"] = k
    # casework overlapping the oven bay footprint (x,y) within +-6 ft of z
    ol = DB.Outline(DB.XYZ(bb.Min.X - 0.3, bb.Min.Y - 0.3, bb.Min.Z - 6.0), DB.XYZ(bb.Max.X + 0.3, bb.Max.Y + 0.3, bb.Max.Z + 6.0))
    near = []
    for cat in (DB.BuiltInCategory.OST_Casework, DB.BuiltInCategory.OST_GenericModel):
        for c in DB.FilteredElementCollector(doc).OfCategory(cat).WhereElementIsNotElementType().WherePasses(DB.BoundingBoxIntersectsFilter(ol)):
            cb = c.get_BoundingBox(None)
            if cb is None:
                continue
            fn = ""
            try:
                fn = c.Symbol.Family.Name
            except Exception:
                pass
            if "Grout" in fn or "Facade" in fn:
                continue
            near.append({"id": c.Id.IntegerValue, "name": name_of(c), "family": fn, "min": v3(cb.Min), "max": v3(cb.Max)})
    d["near"] = near
    ovens.append(d)
ovens.sort(key=lambda o: (o["kitchen"] or "", o["min"][2]))
result["ovens"] = ovens
result["envelopes"] = {k: list(v) for k, v in ENVELOPES.items()}
