# -*- coding: utf-8 -*-
"""Duplicate an existing 3D camera view, mirror its camera about the party-wall plane (x = PLANE_X), export it,
then delete the duplicate. Lets the south kitchens be checked from exactly the vantage used for the north ones.

args: {"view_id": 17955252, "name": "101A", "out_dir": "<abs>", "pixels": 2000, "mirror": true}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

src = doc.GetElement(DB.ElementId(int(args["view_id"])))
name = args.get("name", "copy")
out_dir = args["out_dir"]
pixels = int(args.get("pixels", 2000))
do_mirror = bool(args.get("mirror", True))
plane_x = float(args.get("plane_x", PLANE_X))


def mx(p):
    return DB.XYZ(2.0 * plane_x - p.X, p.Y, p.Z) if do_mirror else p


def mv(v):
    return DB.XYZ(-v.X, v.Y, v.Z) if do_mirror else v


t = DB.Transaction(doc, "Kitchen camera check %s" % name)
t.Start()
try:
    vid = src.Duplicate(DB.ViewDuplicateOption.Duplicate)
    v = doc.GetElement(vid)
    v.Name = "CLAUDE_CHECK_CAM_%s" % name
    is3d = isinstance(src, DB.View3D)
    if is3d:
        o = src.GetOrientation()
        v.SetOrientation(DB.ViewOrientation3D(mx(o.EyePosition), mv(o.UpDirection), mv(o.ForwardDirection)))
    elif do_mirror:
        raise ValueError("mirror is only supported for 3D views; pass mirror=false for elevations")
    if args.get("shaded"):
        v.ViewTemplateId = DB.ElementId.InvalidElementId
        v.DisplayStyle = DB.DisplayStyle.Realistic if args.get("shaded") == "realistic" else DB.DisplayStyle.ShadingWithEdges
        v.DetailLevel = DB.ViewDetailLevel.Fine
    if is3d and src.IsSectionBoxActive:
        bb = src.GetSectionBox()
        nb = DB.BoundingBoxXYZ()
        a, b = mx(bb.Min), mx(bb.Max)
        nb.Min = DB.XYZ(min(a.X, b.X), bb.Min.Y, bb.Min.Z)
        nb.Max = DB.XYZ(max(a.X, b.X), bb.Max.Y, bb.Max.Z)
        v.SetSectionBox(nb)
    t.Commit()
except Exception:
    t.RollBack()
    raise

if not os.path.isdir(out_dir):
    os.makedirs(out_dir)
opts = DB.ImageExportOptions()
opts.ExportRange = DB.ExportRange.SetOfViews
opts.SetViewsAndSheets(ids_to_list([vid]))
opts.FilePath = os.path.join(out_dir, "CHECKCAM_%s" % name)
opts.HLRandWFViewsFileType = DB.ImageFileType.PNG
opts.ShadowViewsFileType = DB.ImageFileType.PNG
opts.ImageResolution = DB.ImageResolution.DPI_150
opts.ZoomType = DB.ZoomFitType.FitToPage
opts.PixelSize = pixels
opts.FitDirection = DB.FitDirectionType.Horizontal
doc.ExportImage(opts)

t2 = DB.Transaction(doc, "Remove kitchen camera check %s" % name)
t2.Start()
doc.Delete(vid)
t2.Commit()
result["exported_prefix"] = opts.FilePath
result["source_view"] = elem_name(src)
if is3d:
    result["eye"] = [round(c, 2) for c in (mx(o.EyePosition).X, mx(o.EyePosition).Y, mx(o.EyePosition).Z)]
