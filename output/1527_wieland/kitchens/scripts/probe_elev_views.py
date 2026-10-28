# -*- coding: utf-8 -*-
"""Read-only: crop transform and visible fit-out of elevation/section views. args: {"view_ids": [...]}

For each view: crop-box transform (origin and basis vectors in model space), crop min/max in view space,
far clip, the model-space box actually seen, and every Casework / Specialty Equipment / Plumbing Fixture /
Furniture / Generic Model element whose bounding box intersects that seen box, with its model bbox.
"""
from Autodesk.Revit import DB

CATS = [DB.BuiltInCategory.OST_Casework, DB.BuiltInCategory.OST_SpecialityEquipment,
        DB.BuiltInCategory.OST_PlumbingFixtures, DB.BuiltInCategory.OST_Furniture,
        DB.BuiltInCategory.OST_GenericModel, DB.BuiltInCategory.OST_LightingFixtures]


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def fam(e):
    try:
        return e.Symbol.Family.Name
    except Exception:
        return ""


out = {}
for vid in args["view_ids"]:
    v = doc.GetElement(DB.ElementId(int(vid)))
    cb = v.CropBox
    tf = cb.Transform
    far = v.get_Parameter(DB.BuiltInParameter.VIEWER_BOUND_OFFSET_FAR)
    far_v = far.AsDouble() if far else None
    # corners of the seen box in model space: view-space x in [min.x,max.x], y in [min.y,max.y], z in [-far, 0]
    zmin = -far_v if far_v else cb.Min.Z
    pts = []
    for x in (cb.Min.X, cb.Max.X):
        for y in (cb.Min.Y, cb.Max.Y):
            for z in (zmin, 0.0):
                pts.append(tf.OfPoint(DB.XYZ(x, y, z)))
    mn = DB.XYZ(min(p.X for p in pts), min(p.Y for p in pts), min(p.Z for p in pts))
    mx = DB.XYZ(max(p.X for p in pts), max(p.Y for p in pts), max(p.Z for p in pts))
    seen = []
    ol = DB.Outline(mn, mx)
    bbf = DB.BoundingBoxIntersectsFilter(ol)
    for bic in CATS:
        for e in DB.FilteredElementCollector(doc).OfCategory(bic).WhereElementIsNotElementType().WherePasses(bbf):
            bb = e.get_BoundingBox(None)
            if bb is None:
                continue
            seen.append({"id": e.Id.IntegerValue, "cat": e.Category.Name, "family": fam(e), "name": name_of(e),
                         "min": v3(bb.Min), "max": v3(bb.Max)})
    d = {"name": v.Name, "type": str(v.ViewType), "scale": v.Scale,
         "tf_origin": v3(tf.Origin), "basisX": v3(tf.BasisX), "basisY": v3(tf.BasisY), "basisZ": v3(tf.BasisZ),
         "crop_min": v3(cb.Min), "crop_max": v3(cb.Max), "far_clip": far_v,
         "seen_min": v3(mn), "seen_max": v3(mx), "seen_count": len(seen), "seen": seen}
    try:
        d["view_dir"] = v3(v.ViewDirection)
        d["origin"] = v3(v.Origin)
    except Exception:
        pass
    try:
        lvl = v.GenLevel
        d["gen_level"] = lvl.Name if lvl else None
    except Exception:
        pass
    out[str(vid)] = d
result["views"] = out
