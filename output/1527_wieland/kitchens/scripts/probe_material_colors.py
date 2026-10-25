# -*- coding: utf-8 -*-
"""Read-only: shading colour, render-appearance usage and appearance asset of named materials.
args: {"names": ["Cabinet Wood Veneer", ...]}"""
import os
from Autodesk.Revit import DB
from Autodesk.Revit.DB import Visual

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

names = set(args.get("names", []))
rows = []
for m in DB.FilteredElementCollector(doc).OfClass(DB.Material):
    n = elem_name(m)
    if n not in names:
        continue
    row = {"name": n, "id": m.Id.IntegerValue, "color": [m.Color.Red, m.Color.Green, m.Color.Blue],
           "use_render_appearance": m.UseRenderAppearanceForShading, "appearance_asset": None, "diffuse_bitmap": None, "diffuse_color": None}
    try:
        aa = doc.GetElement(m.AppearanceAssetId)
        if aa is not None:
            row["appearance_asset"] = elem_name(aa)
            asset = aa.GetRenderingAsset()
            row["schema"] = asset.Name
            for key in ("generic_diffuse", "unifiedbitmap_Bitmap"):
                p = asset.FindByName(key)
                if p is None:
                    continue
                try:
                    if isinstance(p, Visual.AssetPropertyDoubleArray4d):
                        v = p.GetValueAsDoubles()
                        row["diffuse_color"] = [round(x, 3) for x in v]
                    if p.NumberOfConnectedProperties > 0:
                        sub = p.GetConnectedProperty(0)
                        bp = sub.FindByName("unifiedbitmap_Bitmap")
                        if bp is not None:
                            row["diffuse_bitmap"] = bp.Value
                except Exception as ex:
                    row["asset_err"] = str(ex)
    except Exception as ex:
        row["asset_err"] = str(ex)
    rows.append(row)
result["materials"] = rows
