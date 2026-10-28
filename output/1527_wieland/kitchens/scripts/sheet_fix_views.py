# -*- coding: utf-8 -*-
"""Stage 1 of the ID1.0 / ID1.1 refinement: clean-up and view settings. One transaction, rolled back on dry run.

args: {"dry_run": true, "spec": {...}}   (spec = sheet_views.json, see there)
- delete stray elevation markers (ids >= min_marker_id) whose views are all CLAUDE_CHECK* or absent
- delete listed invisible elements
- per view: detail level, far clip, crop (view coords), title on sheet
- remove listed viewports from sheets (views are kept)
- create island end elevations (marker + view at the index whose ViewDirection matches), crop, place on sheet
- change viewport types / titles
"""
from Autodesk.Revit import DB

spec = args["spec"]
dry = bool(args.get("dry_run", True))
notes = []


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def set_far(view, dist):
    p = view.get_Parameter(DB.BuiltInParameter.VIEWER_BOUND_OFFSET_FAR)
    if p is None:
        return "no far clip param"
    pa = view.get_Parameter(DB.BuiltInParameter.VIEWER_BOUND_ACTIVE_FAR)
    if pa is not None and pa.AsInteger() == 0:
        pa.Set(1)
    p.Set(float(dist))
    return "far=%.2f" % dist


def set_crop(view, xmin, xmax, ymin, ymax):
    cb = view.CropBox
    mn = cb.Min
    mx = cb.Max
    cb.Min = DB.XYZ(xmin if xmin is not None else mn.X, ymin if ymin is not None else mn.Y, mn.Z)
    cb.Max = DB.XYZ(xmax if xmax is not None else mx.X, ymax if ymax is not None else mx.Y, mx.Z)
    view.CropBox = cb
    view.CropBoxActive = True
    view.CropBoxVisible = False
    return "crop=[%s,%s]" % (v3(cb.Min), v3(cb.Max))


t = DB.Transaction(doc, "Kitchen sheets ID1.0/ID1.1 views (Claude 2026-10-25)")
t.Start()
try:
    # 1. stray elevation markers
    deleted_markers = []
    min_id = int(spec.get("min_marker_id", 18186000))
    markers = list(DB.FilteredElementCollector(doc).OfClass(DB.ElevationMarker).ToElements())
    for m in markers:
        if m.Id.IntegerValue < min_id:
            continue
        views = []
        for i in range(4):
            try:
                if not m.IsAvailableIndex(i):
                    vid = m.GetViewId(i)
                    v = doc.GetElement(vid)
                    views.append(name_of(v) if v else "?")
            except Exception:
                pass
        if all(n.startswith("CLAUDE_CHECK") for n in views):
            deleted_markers.append([m.Id.IntegerValue, views])
            doc.Delete(m.Id)
    notes.append("deleted %d stray markers" % len(deleted_markers))
    result["deleted_markers"] = deleted_markers

    # 2. invisible elements
    gone = []
    for eid in spec.get("delete_elements", []):
        e = doc.GetElement(DB.ElementId(int(eid)))
        if e is not None:
            gone.append([int(eid), name_of(e)])
            doc.Delete(e.Id)
    result["deleted_elements"] = gone

    # 3. view settings
    vlog = {}
    for vs in spec.get("views", []):
        v = doc.GetElement(DB.ElementId(int(vs["id"])))
        msgs = []
        if "detail" in vs:
            try:
                v.DetailLevel = getattr(DB.ViewDetailLevel, vs["detail"])
                msgs.append("detail=" + vs["detail"])
            except Exception as ex:
                msgs.append("detail failed: %s" % ex)
        if "far" in vs:
            msgs.append(set_far(v, vs["far"]))
        if "crop" in vs:
            c = vs["crop"]
            msgs.append(set_crop(v, c.get("xmin"), c.get("xmax"), c.get("ymin"), c.get("ymax")))
        if "title" in vs:
            p = v.get_Parameter(DB.BuiltInParameter.VIEW_DESCRIPTION)
            p.Set(vs["title"])
            msgs.append("title set")
        if "name" in vs:
            v.Name = vs["name"]
            msgs.append("renamed")
        if vs.get("scale"):
            v.Scale = int(vs["scale"])
        vlog[str(vs["id"])] = msgs
    result["views"] = vlog

    # 4. remove viewports
    removed = []
    for vpid in spec.get("remove_viewports", []):
        vp = doc.GetElement(DB.ElementId(int(vpid)))
        if vp is not None:
            removed.append([int(vpid), name_of(doc.GetElement(vp.ViewId))])
            doc.Delete(vp.Id)
    result["removed_viewports"] = removed

    # 5. viewport type / title changes
    vp_types = {}
    for vt in DB.FilteredElementCollector(doc).OfClass(DB.ElementType):
        if vt.FamilyName == "Viewport":
            vp_types[name_of(vt)] = vt.Id
    result["viewport_types"] = sorted(vp_types.keys())
    for ch in spec.get("viewport_changes", []):
        vp = doc.GetElement(DB.ElementId(int(ch["id"])))
        if ch.get("type") in vp_types:
            vp.ChangeTypeId(vp_types[ch["type"]])

    # 6. new island end elevations
    created = []
    for ne in spec.get("new_elevations", []):
        vft_id = DB.ElementId(int(ne["view_type_id"]))
        plan = doc.GetElement(DB.ElementId(int(ne["plan_view_id"])))
        loc = DB.XYZ(ne["marker"][0], ne["marker"][1], ne["marker"][2])
        marker = DB.ElevationMarker.CreateElevationMarker(doc, vft_id, loc, int(ne.get("scale", 24)))
        want = DB.XYZ(ne["view_dir"][0], ne["view_dir"][1], ne["view_dir"][2])
        keep = None
        for i in range(4):
            v = marker.CreateElevation(doc, plan.Id, i)
            if v.ViewDirection.IsAlmostEqualTo(want):
                keep = v
            else:
                doc.Delete(v.Id)
        if keep is None:
            raise RuntimeError("no elevation index matches view_dir %s" % ne["view_dir"])
        doc.Regenerate()
        keep.Name = ne["name"]
        keep.Scale = int(ne.get("scale", 24))
        keep.DetailLevel = DB.ViewDetailLevel.Fine
        keep.DisplayStyle = DB.DisplayStyle.HLR
        p = keep.get_Parameter(DB.BuiltInParameter.VIEW_DESCRIPTION)
        if p is not None and ne.get("title"):
            p.Set(ne["title"])
        msgs = [set_far(keep, ne["far"])]
        c = ne["crop"]
        # crop given in model terms: along (right dir) and z. convert using the crop transform
        cb = keep.CropBox
        tf = cb.Transform
        inv = tf.Inverse
        pa = inv.OfPoint(DB.XYZ(c["p1"][0], c["p1"][1], c["z"][0]))
        pb = inv.OfPoint(DB.XYZ(c["p2"][0], c["p2"][1], c["z"][1]))
        xmin, xmax = min(pa.X, pb.X), max(pa.X, pb.X)
        ymin, ymax = min(pa.Y, pb.Y), max(pa.Y, pb.Y)
        msgs.append(set_crop(keep, xmin, xmax, ymin, ymax))
        for bic in ne.get("hide_cats", []):
            try:
                cat = DB.Category.GetCategory(doc, getattr(DB.BuiltInCategory, bic))
                if cat is not None and keep.CanCategoryBeHidden(cat.Id):
                    keep.SetCategoryHidden(cat.Id, True)
            except Exception as ex:
                msgs.append("hide %s failed: %s" % (bic, ex))
        vp = None
        if ne.get("sheet_id"):
            sh = doc.GetElement(DB.ElementId(int(ne["sheet_id"])))
            pt = DB.XYZ(ne["sheet_pos"][0], ne["sheet_pos"][1], 0)
            vp = DB.Viewport.Create(doc, sh.Id, keep.Id, pt)
            if ne.get("vp_type") in vp_types:
                vp.ChangeTypeId(vp_types[ne["vp_type"]])
        created.append({"name": ne["name"], "view_id": keep.Id.IntegerValue, "marker_id": marker.Id.IntegerValue,
                        "viewport_id": vp.Id.IntegerValue if vp else None,
                        "view_dir": v3(keep.ViewDirection), "tf_origin": v3(keep.CropBox.Transform.Origin),
                        "msgs": msgs})
    result["created"] = created

    doc.Regenerate()
    # report viewport boxes after the changes
    boxes = {}
    for sid in spec.get("report_sheets", []):
        sh = doc.GetElement(DB.ElementId(int(sid)))
        lst = []
        for vpid in sh.GetAllViewports():
            vp = doc.GetElement(vpid)
            b = vp.GetBoxOutline()
            lst.append([vpid.IntegerValue, name_of(doc.GetElement(vp.ViewId)),
                        [round(b.MinimumPoint.X, 3), round(b.MinimumPoint.Y, 3)],
                        [round(b.MaximumPoint.X, 3), round(b.MaximumPoint.Y, 3)]])
        boxes[sh.SheetNumber] = lst
    result["viewport_boxes"] = boxes
    if dry:
        t.RollBack()
        notes.append("DRY RUN - rolled back")
    else:
        t.Commit()
        notes.append("committed")
except Exception:
    t.RollBack()
    raise
result["notes"] = notes
