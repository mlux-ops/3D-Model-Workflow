# -*- coding: utf-8 -*-
"""Read-only: for every casework / generic-model element in a kitchen envelope, list its solids with material,
painted faces, and z range, so the upper-cabinet material layout can be compared between kitchens.

args: {"kitchen": "101B", "z_above_level": 4.5}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

kitchen = args.get("kitchen", "101B")
x0, x1, y0, y1, z0, z1 = ENVELOPES[kitchen]
base_z = z0 + 1.97  # level elevation (envelope z0 is level - 1.97 ft)
min_z = base_z + float(args.get("z_above_level", 4.5))


def mat_name(mid):
    if mid is None or mid == DB.ElementId.InvalidElementId:
        return None
    m = doc.GetElement(mid)
    return elem_name(m) if m else str(mid.IntegerValue)


opts = DB.Options()
opts.ComputeReferences = True
opts.DetailLevel = DB.ViewDetailLevel.Fine
rows = []
cats = [DB.BuiltInCategory.OST_Casework, DB.BuiltInCategory.OST_GenericModel, DB.BuiltInCategory.OST_Walls]
for cat in cats:
    for e in DB.FilteredElementCollector(doc).OfCategory(cat).WhereElementIsNotElementType():
        bb = bbox(e)
        if bb is None:
            continue
        c = centre(bb)
        if not (x0 <= c.X <= x1 and y0 <= c.Y <= y1 and z0 <= c.Z <= z1 + 2):
            continue
        if bb.Max.Z < min_z:
            continue
        fam = family_name(e)
        if any(s in fam for s in SKIP_FAMILY_SUBSTRINGS):
            continue
        row = {"id": e.Id.IntegerValue, "category": e.Category.Name, "family": fam, "in_place": is_in_place(e),
               "bbox": [[round(bb.Min.X, 2), round(bb.Min.Y, 2), round(bb.Min.Z, 2)], [round(bb.Max.X, 2), round(bb.Max.Y, 2), round(bb.Max.Z, 2)]],
               "solids": []}
        try:
            row["type_materials"] = []
            for mid in e.GetMaterialIds(False):
                row["type_materials"].append(mat_name(mid))
            row["painted_materials"] = [mat_name(mid) for mid in e.GetMaterialIds(True)]
        except Exception as ex:
            row["mat_error"] = str(ex)
        geo = e.get_Geometry(opts)
        if geo is not None:
            stack = [g for g in geo]
            while stack:
                g = stack.pop()
                if isinstance(g, DB.GeometryInstance):
                    stack.extend([gg for gg in g.GetInstanceGeometry()])
                    continue
                if not isinstance(g, DB.Solid) or g.Volume < 1e-6:
                    continue
                sb = g.GetBoundingBox()
                # solid bbox is in instance coordinates for GeometryInstance children; use transform
                mn, mx = sb.Transform.OfPoint(sb.Min), sb.Transform.OfPoint(sb.Max)
                faces = {}
                painted = {}
                for f in g.Faces:
                    nm = mat_name(f.MaterialElementId)
                    faces[nm] = faces.get(nm, 0) + 1
                    try:
                        if f.Reference is not None and doc.IsPainted(e.Id, f):
                            pm = mat_name(doc.GetPaintedMaterial(e.Id, f))
                            painted[pm] = painted.get(pm, 0) + 1
                    except Exception:
                        pass
                sub = None
                try:
                    gs = doc.GetElement(g.GraphicsStyleId)
                    sub = elem_name(gs) if gs else None
                except Exception:
                    pass
                row["solids"].append({"z": [round(min(mn.Z, mx.Z), 2), round(max(mn.Z, mx.Z), 2)],
                                      "x": [round(min(mn.X, mx.X), 2), round(max(mn.X, mx.X), 2)],
                                      "y": [round(min(mn.Y, mx.Y), 2), round(max(mn.Y, mx.Y), 2)],
                                      "vol": round(g.Volume, 2), "face_materials": faces, "painted": painted, "style": sub})
        rows.append(row)
result["kitchen"] = kitchen
result["min_z"] = min_z
result["elements"] = rows
