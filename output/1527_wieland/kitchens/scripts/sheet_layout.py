# -*- coding: utf-8 -*-
"""Stage 3b: sheet layout. args: {"dry_run": true, "spec": {...}}  (spec = sheet_layout.json)

spec: {"remove_viewports": [ids], "delete_views": [ids], "crops": [{"view", "vmin"...}],
       "titles": {"view_id": "title on sheet"},
       "sheets": {"sheet_id": [{"vp": id, "min": [x, y], "detail": "1"}, ...]}}
Each viewport is placed so that its box (GetBoxOutline, title excluded) has its lower-left corner at `min`.
Detail numbers are set in two passes (temporary unique values first) so no two viewports collide.
"""
from Autodesk.Revit import DB

spec = args["spec"]
dry = bool(args.get("dry_run", True))
errors = []
placed = {}

t = DB.Transaction(doc, "Kitchen sheets ID1.0/ID1.1 layout (Claude 2026-10-25)")
t.Start()
try:
    for vpid in spec.get("remove_viewports", []):
        vp = doc.GetElement(DB.ElementId(int(vpid)))
        if vp is not None:
            doc.Delete(vp.Id)
    for vid in spec.get("delete_views", []):
        v = doc.GetElement(DB.ElementId(int(vid)))
        if v is not None:
            doc.Delete(v.Id)
    for c in spec.get("crops", []):
        v = doc.GetElement(DB.ElementId(int(c["view"])))
        cb = v.CropBox
        mn, mx = cb.Min, cb.Max
        cb.Min = DB.XYZ(c.get("umin", mn.X), c.get("vmin", mn.Y), mn.Z)
        cb.Max = DB.XYZ(c.get("umax", mx.X), c.get("vmax", mx.Y), mx.Z)
        v.CropBox = cb
    for vid, title in spec.get("titles", {}).items():
        v = doc.GetElement(DB.ElementId(int(vid)))
        p = v.get_Parameter(DB.BuiltInParameter.VIEW_DESCRIPTION)
        if p is not None:
            p.Set(title)
    doc.Regenerate()
    for sid, items in spec.get("sheets", {}).items():
        # pass 1: temporary detail numbers
        for i, it in enumerate(items):
            vp = doc.GetElement(DB.ElementId(int(it["vp"])))
            if vp is None:
                errors.append("viewport %s missing" % it["vp"])
                continue
            p = vp.get_Parameter(DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER)
            if p is not None and not p.IsReadOnly:
                p.Set("Z%d" % (i + 1))
        for it in items:
            vp = doc.GetElement(DB.ElementId(int(it["vp"])))
            if vp is None:
                continue
            p = vp.get_Parameter(DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER)
            if p is not None and not p.IsReadOnly and it.get("detail"):
                p.Set(str(it["detail"]))
            b = vp.GetBoxOutline()
            w = b.MaximumPoint.X - b.MinimumPoint.X
            h = b.MaximumPoint.Y - b.MinimumPoint.Y
            target = DB.XYZ(it["min"][0] + w / 2.0, it["min"][1] + h / 2.0, 0)
            vp.SetBoxCenter(target)
        doc.Regenerate()
        sh = doc.GetElement(DB.ElementId(int(sid)))
        if spec.get("normalize_labels"):
            for vpid in sh.GetAllViewports():
                vp = doc.GetElement(vpid)
                try:
                    b = vp.GetBoxOutline()
                    lo = vp.GetLabelOutline()
                    want = DB.XYZ(b.MinimumPoint.X + 0.02, b.MinimumPoint.Y - 0.065, 0)
                    cur = DB.XYZ(lo.MinimumPoint.X, lo.MinimumPoint.Y, 0)
                    vp.LabelOffset = vp.LabelOffset + (want - cur)
                except Exception as ex:
                    errors.append("label %s: %s" % (vpid.IntegerValue, str(ex)[:80]))
            doc.Regenerate()
        out = []
        for vpid in sh.GetAllViewports():
            vp = doc.GetElement(vpid)
            b = vp.GetBoxOutline()
            lb = None
            try:
                lo = vp.GetLabelOutline()
                lb = [[round(lo.MinimumPoint.X, 3), round(lo.MinimumPoint.Y, 3)], [round(lo.MaximumPoint.X, 3), round(lo.MaximumPoint.Y, 3)]]
            except Exception:
                pass
            out.append({"vp": vpid.IntegerValue, "name": DB.Element.Name.GetValue(doc.GetElement(vp.ViewId)),
                        "detail": vp.get_Parameter(DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER).AsString(),
                        "box": [[round(b.MinimumPoint.X, 3), round(b.MinimumPoint.Y, 3)], [round(b.MaximumPoint.X, 3), round(b.MaximumPoint.Y, 3)]],
                        "label": lb})
        placed[sh.SheetNumber] = out
    if dry:
        t.RollBack()
        result["status"] = "DRY RUN - rolled back"
    else:
        t.Commit()
        result["status"] = "committed"
except Exception:
    t.RollBack()
    raise
result["placed"] = placed
result["errors"] = errors
