# -*- coding: utf-8 -*-
"""Export views and/or sheets to PNG. Read-only (no transaction).

args: {"views": [[view_id, "file_prefix"], ...], "out_dir": "<absolute folder>", "pixels": 3000,
       "dpi": 150, "fit": "horizontal"|"vertical"}
Each entry is exported as <out_dir>/<file_prefix>*.png (Revit appends the view name).
"""
import os
from System.Collections.Generic import List
from Autodesk.Revit import DB

out_dir = args["out_dir"]
pixels = int(args.get("pixels", 3000))
dpi = int(args.get("dpi", 150))
fit = args.get("fit", "horizontal")
if not os.path.isdir(out_dir):
    os.makedirs(out_dir)

dpi_map = {72: DB.ImageResolution.DPI_72, 150: DB.ImageResolution.DPI_150, 300: DB.ImageResolution.DPI_300,
           600: DB.ImageResolution.DPI_600}
exported = []
for vid, prefix in args["views"]:
    v = doc.GetElement(DB.ElementId(int(vid)))
    if v is None:
        log.append("view %s not found" % vid)
        continue
    ids = List[DB.ElementId]()
    ids.Add(v.Id)
    opts = DB.ImageExportOptions()
    opts.ExportRange = DB.ExportRange.SetOfViews
    opts.SetViewsAndSheets(ids)
    opts.FilePath = os.path.join(out_dir, prefix)
    opts.HLRandWFViewsFileType = DB.ImageFileType.PNG
    opts.ShadowViewsFileType = DB.ImageFileType.PNG
    opts.ImageResolution = dpi_map.get(dpi, DB.ImageResolution.DPI_150)
    opts.ZoomType = DB.ZoomFitType.FitToPage
    opts.PixelSize = pixels
    opts.FitDirection = DB.FitDirectionType.Horizontal if fit == "horizontal" else DB.FitDirectionType.Vertical
    try:
        doc.ExportImage(opts)
        exported.append([int(vid), v.Name, opts.FilePath])
    except Exception as ex:
        log.append("export %s (%s) failed: %s" % (vid, v.Name, ex))
result["exported"] = exported
