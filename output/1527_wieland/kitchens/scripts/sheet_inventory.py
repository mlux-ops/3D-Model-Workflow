# -*- coding: utf-8 -*-
"""Read-only inventory of sheets by number. args: {"sheets": ["ID1.0", "ID1.1"]}

For each sheet: title block, viewports (view id, name, type, scale, detail level, template, crop, box on sheet,
title), schedules placed, sheet-level annotations. For each placed view: annotation counts and the text of
text notes, dimension strings, tags, keynotes; model categories visible; crop box extents.
"""
from Autodesk.Revit import DB

wanted = args.get("sheets", ["ID1.0", "ID1.1"])


def pval(e, bip):
    try:
        p = e.get_Parameter(bip)
        if p is None:
            return None
        if p.StorageType == DB.StorageType.String:
            return p.AsString()
        if p.StorageType == DB.StorageType.Integer:
            return p.AsInteger()
        if p.StorageType == DB.StorageType.Double:
            return round(p.AsDouble(), 4)
        if p.StorageType == DB.StorageType.ElementId:
            return p.AsElementId().IntegerValue
    except Exception:
        return None


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def bb3(bb):
    if bb is None:
        return None
    return [[round(bb.Min.X, 3), round(bb.Min.Y, 3), round(bb.Min.Z, 3)],
            [round(bb.Max.X, 3), round(bb.Max.Y, 3), round(bb.Max.Z, 3)]]


def annos_in_view(view):
    out = {"counts": {}, "text": [], "dims": [], "tags": [], "keynotes": [], "other": []}
    col = DB.FilteredElementCollector(doc, view.Id).WhereElementIsNotElementType()
    for e in col:
        cat = e.Category
        if cat is None:
            continue
        ct = cat.CategoryType
        cname = cat.Name
        if ct != DB.CategoryType.Annotation and not isinstance(e, (DB.TextNote, DB.Dimension, DB.IndependentTag)):
            continue
        out["counts"][cname] = out["counts"].get(cname, 0) + 1
        try:
            if isinstance(e, DB.TextNote):
                bb = e.get_BoundingBox(view)
                out["text"].append({"id": e.Id.IntegerValue, "text": e.Text.strip()[:200],
                                    "type": name_of(doc.GetElement(e.GetTypeId())), "bb": bb3(bb)})
            elif isinstance(e, DB.Dimension):
                segs = []
                try:
                    if e.NumberOfSegments > 0:
                        for s in e.Segments:
                            segs.append(s.ValueString)
                    else:
                        segs.append(e.ValueString)
                except Exception:
                    pass
                out["dims"].append({"id": e.Id.IntegerValue, "type": name_of(e.DimensionType), "segments": segs,
                                    "style": str(e.DimensionShape)})
            elif isinstance(e, DB.IndependentTag):
                try:
                    txt = e.TagText
                except Exception:
                    txt = None
                out["tags"].append({"id": e.Id.IntegerValue, "cat": cname, "text": txt,
                                    "type": name_of(doc.GetElement(e.GetTypeId()))})
            elif cname.lower().startswith("keynote"):
                out["keynotes"].append({"id": e.Id.IntegerValue, "cat": cname})
            else:
                if len(out["other"]) < 40:
                    out["other"].append({"id": e.Id.IntegerValue, "cat": cname, "name": name_of(e)})
        except Exception as ex:
            out["other"].append({"id": e.Id.IntegerValue, "err": str(ex)[:100]})
    return out


def model_cats(view):
    counts = {}
    for e in DB.FilteredElementCollector(doc, view.Id).WhereElementIsNotElementType():
        cat = e.Category
        if cat is None or cat.CategoryType != DB.CategoryType.Model:
            continue
        counts[cat.Name] = counts.get(cat.Name, 0) + 1
    return counts


sheets = {}
for sh in DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet):
    if sh.SheetNumber in wanted:
        sheets[sh.SheetNumber] = sh

out = {}
for num, sh in sheets.items():
    info = {"id": sh.Id.IntegerValue, "name": sh.Name, "viewports": [], "schedules": [], "sheet_annos": None}
    tb = [e for e in DB.FilteredElementCollector(doc, sh.Id).OfCategory(DB.BuiltInCategory.OST_TitleBlocks)]
    info["titleblocks"] = [{"id": t.Id.IntegerValue, "type": name_of(doc.GetElement(t.GetTypeId())),
                            "bb": bb3(t.get_BoundingBox(sh))} for t in tb]
    info["outline"] = [[round(sh.Outline.Min.U, 3), round(sh.Outline.Min.V, 3)],
                       [round(sh.Outline.Max.U, 3), round(sh.Outline.Max.V, 3)]]
    for vpid in sh.GetAllViewports():
        vp = doc.GetElement(vpid)
        v = doc.GetElement(vp.ViewId)
        box = vp.GetBoxOutline()
        d = {"viewport_id": vpid.IntegerValue, "view_id": v.Id.IntegerValue, "name": v.Name,
             "view_type": str(v.ViewType), "scale": v.Scale, "detail": str(v.DetailLevel),
             "display": str(v.DisplayStyle),
             "template": name_of(doc.GetElement(v.ViewTemplateId)) if v.ViewTemplateId.IntegerValue > 0 else None,
             "template_id": v.ViewTemplateId.IntegerValue,
             "crop_active": v.CropBoxActive, "crop_visible": v.CropBoxVisible, "crop": bb3(v.CropBox),
             "box_on_sheet": [[round(box.MinimumPoint.X, 3), round(box.MinimumPoint.Y, 3)],
                              [round(box.MaximumPoint.X, 3), round(box.MaximumPoint.Y, 3)]],
             "detail_number": pval(vp, DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER),
             "title_on_sheet": pval(v, DB.BuiltInParameter.VIEW_DESCRIPTION),
             "vp_type": name_of(doc.GetElement(vp.GetTypeId())),
             "annos": annos_in_view(v), "model_cats": model_cats(v)}
        try:
            d["far_clip"] = pval(v, DB.BuiltInParameter.VIEWER_BOUND_OFFSET_FAR)
            d["far_clip_active"] = pval(v, DB.BuiltInParameter.VIEWER_BOUND_ACTIVE_FAR)
        except Exception:
            pass
        try:
            d["view_dir"] = [round(v.ViewDirection.X, 3), round(v.ViewDirection.Y, 3), round(v.ViewDirection.Z, 3)]
            d["origin"] = [round(v.Origin.X, 3), round(v.Origin.Y, 3), round(v.Origin.Z, 3)]
            d["right"] = [round(v.RightDirection.X, 3), round(v.RightDirection.Y, 3), round(v.RightDirection.Z, 3)]
        except Exception:
            pass
        try:
            d["phase"] = pval(v, DB.BuiltInParameter.VIEW_PHASE)
            d["disc"] = pval(v, DB.BuiltInParameter.VIEW_DISCIPLINE)
        except Exception:
            pass
        info["viewports"].append(d)
    for ssi in DB.FilteredElementCollector(doc, sh.Id).OfClass(DB.ScheduleSheetInstance):
        sv = doc.GetElement(ssi.ScheduleId)
        info["schedules"].append({"id": ssi.Id.IntegerValue, "schedule": name_of(sv),
                                  "schedule_id": sv.Id.IntegerValue})
    info["sheet_annos"] = annos_in_view(sh)
    out[num] = info

result["sheets"] = out
result["found"] = sorted(sheets.keys())
