# -*- coding: utf-8 -*-
"""Read-only: report every KM 3054-1 family instance with its orientation vectors, host and bounding box, and
confirm no Miele hob SketchUp imports remain. Facing (local Y) points from the front edge to the rear, so for a
north-unit cooktop on the exterior wall it should be (-1, 0, 0) and for a south-unit one (1, 0, 0)."""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

rows = []
for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance):
    if "KM3054" not in family_name(e):
        continue
    d = describe(e)
    d["facing"] = [round(e.FacingOrientation.X, 2), round(e.FacingOrientation.Y, 2), round(e.FacingOrientation.Z, 2)]
    d["hand"] = [round(e.HandOrientation.X, 2), round(e.HandOrientation.Y, 2), round(e.HandOrientation.Z, 2)]
    d["host_family"] = family_name(e.Host) if e.Host else None
    unit = "B(north)" if d["centre"][0] < PLANE_X else "A(south)"
    expected = -1.0 if unit.startswith("B") else 1.0
    d["unit"] = unit
    d["front_faces_room"] = abs(d["facing"][0] - expected) < 0.05
    rows.append(d)
result["cooktops"] = rows
result["skp_imports_left"] = [i.Id.IntegerValue for i in DB.FilteredElementCollector(doc).OfClass(DB.ImportInstance)
                              if i.Category and "Hob" in i.Category.Name]
result["warnings"] = doc.GetWarnings().Count
