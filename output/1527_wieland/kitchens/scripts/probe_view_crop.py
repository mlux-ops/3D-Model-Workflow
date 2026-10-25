# -*- coding: utf-8 -*-
"""Read-only: crop box, orientation and perspective flag of 3D views. args: {"view_ids": [17955252]}"""
from Autodesk.Revit import DB

out = {}
for vid in args.get("view_ids", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    cb = v.CropBox
    o = v.GetOrientation()
    out[str(vid)] = {"name": v.Name, "perspective": v.IsPerspective, "crop_active": v.CropBoxActive,
                     "crop_min": [round(cb.Min.X, 3), round(cb.Min.Y, 3), round(cb.Min.Z, 3)],
                     "crop_max": [round(cb.Max.X, 3), round(cb.Max.Y, 3), round(cb.Max.Z, 3)],
                     "eye": [round(o.EyePosition.X, 2), round(o.EyePosition.Y, 2), round(o.EyePosition.Z, 2)],
                     "fwd": [round(o.ForwardDirection.X, 3), round(o.ForwardDirection.Y, 3), round(o.ForwardDirection.Z, 3)],
                     "up": [round(o.UpDirection.X, 3), round(o.UpDirection.Y, 3), round(o.UpDirection.Z, 3)],
                     "far_clip_active": v.get_Parameter(DB.BuiltInParameter.VIEWER_BOUND_ACTIVE_FAR).AsInteger() if v.get_Parameter(DB.BuiltInParameter.VIEWER_BOUND_ACTIVE_FAR) else None}
result["views"] = out
