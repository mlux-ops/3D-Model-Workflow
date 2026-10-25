# -*- coding: utf-8 -*-
"""Export an eye-level perspective of one island from a camera given in the island's own (u, v, z) frame, so the
same vantage can be reproduced on every island after a rebuild. The view is created, exported and deleted.

args: {"name": "101B_front_eye", "origin": [x, y, z], "v_sign": 1, "eye": [120, -70, 60], "target": [50, 12, 30],
       "out_dir": "<abs>", "pixels": 2000, "shaded": true, "view_id": 17955252, "box": [-24, -90, -1, 140, 70, 100]}
"view_id" is an existing perspective view to duplicate (default: the 101B island camera).
"box" is an optional section box in the same frame (u0, v0, z0, u1, v1, z1) to keep the rest of the floor out.
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

IN = 1.0 / 12.0
name = args["name"]
ox, oy, oz = [float(c) for c in args["origin"]]
VS = float(args.get("v_sign", 1))
out_dir = args["out_dir"]
pixels = int(args.get("pixels", 2000))


def W(u, v, z):
    return DB.XYZ(ox + VS * v * IN, oy + u * IN, oz + z * IN)


eye = W(*[float(c) for c in args["eye"]])
target = W(*[float(c) for c in args["target"]])
fwd = (target - eye).Normalize()
right = fwd.CrossProduct(DB.XYZ.BasisZ).Normalize()
up = right.CrossProduct(fwd).Normalize()  # camera up: perpendicular to forward, in the vertical plane

# a fresh View3D.CreatePerspective exports a thumbnail-sized frame (its crop is in view units, measured 2026-10-25),
# so the camera is a duplicate of a working perspective view with only its orientation replaced
src = doc.GetElement(DB.ElementId(int(args.get("view_id", 17955252))))
t = DB.Transaction(doc, "Island camera %s" % name)
t.Start()
try:
    vid = src.Duplicate(DB.ViewDuplicateOption.Duplicate)
    v = doc.GetElement(vid)
    v.Name = "CLAUDE_CHECK_CAM_%s" % name
    v.SetOrientation(DB.ViewOrientation3D(eye, up, fwd))
    v.ViewTemplateId = DB.ElementId.InvalidElementId
    v.DisplayStyle = DB.DisplayStyle.Realistic if args.get("shaded") == "realistic" else DB.DisplayStyle.ShadingWithEdges
    v.DetailLevel = DB.ViewDetailLevel.Fine
    if args.get("box"):
        u0, v0, z0, u1, v1, z1 = [float(c) for c in args["box"]]
        a, b = W(u0, v0, z0), W(u1, v1, z1)
        bb = DB.BoundingBoxXYZ()
        bb.Min = DB.XYZ(min(a.X, b.X), min(a.Y, b.Y), min(a.Z, b.Z))
        bb.Max = DB.XYZ(max(a.X, b.X), max(a.Y, b.Y), max(a.Z, b.Z))
        v.SetSectionBox(bb)
    elif v.IsSectionBoxActive:
        v.IsSectionBoxActive = False
    t.Commit()
except Exception:
    t.RollBack()
    raise

if not os.path.isdir(out_dir):
    os.makedirs(out_dir)
opts = DB.ImageExportOptions()
opts.ExportRange = DB.ExportRange.SetOfViews
opts.SetViewsAndSheets(ids_to_list([v.Id]))
opts.FilePath = os.path.join(out_dir, "CHECKCAM_%s" % name)
opts.HLRandWFViewsFileType = DB.ImageFileType.PNG
opts.ShadowViewsFileType = DB.ImageFileType.PNG
opts.ImageResolution = DB.ImageResolution.DPI_150
opts.ZoomType = DB.ZoomFitType.FitToPage
opts.PixelSize = pixels
opts.FitDirection = DB.FitDirectionType.Horizontal
doc.ExportImage(opts)

t2 = DB.Transaction(doc, "Remove island camera %s" % name)
t2.Start()
doc.Delete(v.Id)
t2.Commit()
result["exported_prefix"] = opts.FilePath
