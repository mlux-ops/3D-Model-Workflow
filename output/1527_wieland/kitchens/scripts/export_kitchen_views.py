# -*- coding: utf-8 -*-
"""Export check images of one kitchen: a temporary 3D view with a section box around the envelope, in two
orientations (isometric from the room side, and straight on to the exterior wall), shaded with edges.

args: {"kitchen": "101A", "out_dir": "<absolute folder>", "pixels": 2000, "keep_views": false}
The temporary views are created in one transaction, exported, then deleted in another. No save.
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

kitchen = args.get("kitchen", "101A")
out_dir = args.get("out_dir")
pixels = int(args.get("pixels", 2000))
keep = bool(args.get("keep_views", False))
x0, x1, y0, y1, z0, z1 = ENVELOPES[kitchen]
# tighten z to the storey: floor to 1 ft above the tall cabinets
z0 = z0 + 1.5
z1 = z0 + 11.0
north_unit = kitchen.endswith("B")

vft = None
for t in DB.FilteredElementCollector(doc).OfClass(DB.ViewFamilyType):
    if t.ViewFamily == DB.ViewFamily.ThreeDimensional:
        vft = t
        break
if vft is None:
    raise RuntimeError("no 3D ViewFamilyType")

cx, cy, cz = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0
# exterior (wet-bar) wall is at low x for unit B and high x for unit A
ext_sign = -1.0 if north_unit else 1.0
orients = {
    "iso": (DB.XYZ(cx - ext_sign * 12.0, cy - 14.0, cz + 10.0), DB.XYZ(ext_sign * 0.6, 0.7, -0.45)),
    "front": (DB.XYZ(cx - ext_sign * 9.0, cy, cz), DB.XYZ(ext_sign * 1.0, 0.0, 0.0)),
    "party_wall": (DB.XYZ(cx + ext_sign * 9.0, cy, cz), DB.XYZ(-ext_sign * 1.0, 0.0, 0.0)),
}

created = []
exported = []
t = DB.Transaction(doc, "Kitchen check views %s" % kitchen)
t.Start()
try:
    for name, (eye, fwd) in orients.items():
        v = DB.View3D.CreateIsometric(doc, vft.Id)
        v.Name = "CLAUDE_CHECK_%s_%s" % (kitchen, name)
        # the project's default 3D view type carries a view template that locks detail level; drop it
        v.ViewTemplateId = DB.ElementId.InvalidElementId
        fwd = fwd.Normalize()
        up = DB.XYZ.BasisZ.CrossProduct(fwd).CrossProduct(fwd).Negate().Normalize() if abs(fwd.Z) < 0.99 else DB.XYZ.BasisY
        v.SetOrientation(DB.ViewOrientation3D(eye, up, fwd))
        box = DB.BoundingBoxXYZ()
        box.Min = DB.XYZ(x0, y0, z0)
        box.Max = DB.XYZ(x1, y1, z1)
        v.SetSectionBox(box)
        v.DetailLevel = DB.ViewDetailLevel.Fine
        v.DisplayStyle = DB.DisplayStyle.ShadingWithEdges
        try:
            v.get_Parameter(DB.BuiltInParameter.VIEW_SHOW_HIDDEN_LINES).Set(0)
        except Exception:
            pass
        for bic in (DB.BuiltInCategory.OST_SectionBox, DB.BuiltInCategory.OST_Cameras, DB.BuiltInCategory.OST_Levels,
                    DB.BuiltInCategory.OST_Grids, DB.BuiltInCategory.OST_Elev, DB.BuiltInCategory.OST_Sections):
            try:
                cat = DB.Category.GetCategory(doc, bic)
                if cat is not None and v.CanCategoryBeHidden(cat.Id):
                    v.SetCategoryHidden(cat.Id, True)
            except Exception:
                pass
        created.append((name, v.Id))
    t.Commit()
except Exception:
    t.RollBack()
    raise

if out_dir:
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    for name, vid in created:
        opts = DB.ImageExportOptions()
        opts.ExportRange = DB.ExportRange.SetOfViews
        opts.SetViewsAndSheets(ids_to_list([vid]))
        opts.FilePath = os.path.join(out_dir, "CHECK_%s_%s" % (kitchen, name))
        opts.HLRandWFViewsFileType = DB.ImageFileType.PNG
        opts.ShadowViewsFileType = DB.ImageFileType.PNG
        opts.ImageResolution = DB.ImageResolution.DPI_150
        opts.ZoomType = DB.ZoomFitType.FitToPage
        opts.PixelSize = pixels
        opts.FitDirection = DB.FitDirectionType.Horizontal
        doc.ExportImage(opts)
        exported.append(opts.FilePath)

if not keep:
    t2 = DB.Transaction(doc, "Remove kitchen check views %s" % kitchen)
    t2.Start()
    for name, vid in created:
        try:
            doc.Delete(vid)
        except Exception as ex:
            log.append("could not delete view %s: %s" % (vid, ex))
    t2.Commit()

result["kitchen"] = kitchen
result["views"] = [(n, v.IntegerValue) for n, v in created]
result["exported_prefixes"] = exported
result["kept"] = keep
