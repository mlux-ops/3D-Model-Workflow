# -*- coding: utf-8 -*-
"""Read-only: report every ImportInstance (DWG/SKP) with its category, level, transform origin and
bounding box (model bbox, then the active-view bbox as a fallback), plus which kitchen envelope it sits in.
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

rows = []
for e in DB.FilteredElementCollector(doc).OfClass(DB.ImportInstance):
    row = {"id": e.Id.IntegerValue, "category": e.Category.Name if e.Category else "", "linked": e.IsLinked}
    try:
        lvl = doc.GetElement(e.LevelId)
        row["level"] = elem_name(lvl) if lvl else None
    except Exception:
        row["level"] = None
    try:
        o = e.GetTotalTransform().Origin
        row["origin"] = [round(o.X, 3), round(o.Y, 3), round(o.Z, 3)]
    except Exception as ex:
        row["origin"] = str(ex)
    bb = bbox(e)
    if bb is None:
        bb = bbox(e, uidoc.ActiveView)
        row["bbox_source"] = "active_view" if bb else None
    else:
        row["bbox_source"] = "model"
    if bb:
        c = centre(bb)
        row["centre"] = [round(c.X, 3), round(c.Y, 3), round(c.Z, 3)]
        row["size"] = [round(bb.Max.X - bb.Min.X, 3), round(bb.Max.Y - bb.Min.Y, 3), round(bb.Max.Z - bb.Min.Z, 3)]
    try:
        gopt = DB.Options()
        geo = e.get_Geometry(gopt)
        n = 0
        gbb = None
        for g in geo:
            n += 1
            try:
                b = g.GetBoundingBox() if hasattr(g, "GetBoundingBox") else None
            except Exception:
                b = None
            if b is not None:
                if gbb is None:
                    gbb = [b.Min.X, b.Min.Y, b.Min.Z, b.Max.X, b.Max.Y, b.Max.Z]
                else:
                    gbb = [min(gbb[0], b.Min.X), min(gbb[1], b.Min.Y), min(gbb[2], b.Min.Z),
                           max(gbb[3], b.Max.X), max(gbb[4], b.Max.Y), max(gbb[5], b.Max.Z)]
        row["geom_objects"] = n
        row["geom_bbox"] = [round(v, 3) for v in gbb] if gbb else None
    except Exception as ex:
        row["geom_error"] = str(ex)
    pt = row.get("centre") or (row["origin"] if isinstance(row["origin"], list) else None)
    row["envelope"] = None
    if pt:
        for name, (x0, x1, y0, y1, z0, z1) in ENVELOPES.items():
            if x0 <= pt[0] <= x1 and y0 <= pt[1] <= y1 and z0 <= pt[2] <= z1:
                row["envelope"] = name
    rows.append(row)
result["imports"] = rows
result["count"] = len(rows)
