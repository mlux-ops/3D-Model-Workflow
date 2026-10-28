# -*- coding: utf-8 -*-
"""Read-only: lines and text notes of drafting views, and viewport boxes of sheets.
args: {"views": [17992826], "sheets": [11456715, 14346479]}"""
from Autodesk.Revit import DB


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def v2(p):
    return [round(p.X, 4), round(p.Y, 4)]


out = {}
for vid in args.get("views", []):
    v = doc.GetElement(DB.ElementId(int(vid)))
    lines = []
    for e in DB.FilteredElementCollector(doc, v.Id).OfClass(DB.CurveElement):
        c = e.GeometryCurve
        lines.append({"id": e.Id.IntegerValue, "style": name_of(e.LineStyle), "p": [v2(c.GetEndPoint(0)), v2(c.GetEndPoint(1))]})
    texts = []
    for tn in DB.FilteredElementCollector(doc, v.Id).OfClass(DB.TextNote):
        texts.append({"id": tn.Id.IntegerValue, "coord": v2(tn.Coord), "text": tn.Text.strip()[:60], "type": name_of(tn.TextNoteType),
                      "width": round(tn.Width, 4), "align": str(tn.HorizontalAlignment)})
    out[str(vid)] = {"name": v.Name, "scale": v.Scale, "lines": lines, "texts": texts,
                     "line_styles": sorted(set(l["style"] for l in lines))}
result["views"] = out

boxes = {}
for sid in args.get("sheets", []):
    sh = doc.GetElement(DB.ElementId(int(sid)))
    lst = []
    for vpid in sh.GetAllViewports():
        vp = doc.GetElement(vpid)
        b = vp.GetBoxOutline()
        c = vp.GetBoxCenter()
        lst.append({"vp": vpid.IntegerValue, "view": vp.ViewId.IntegerValue, "name": name_of(doc.GetElement(vp.ViewId)),
                    "min": [round(b.MinimumPoint.X, 3), round(b.MinimumPoint.Y, 3)],
                    "max": [round(b.MaximumPoint.X, 3), round(b.MaximumPoint.Y, 3)],
                    "center": [round(c.X, 3), round(c.Y, 3)],
                    "detail": vp.get_Parameter(DB.BuiltInParameter.VIEWPORT_DETAIL_NUMBER).AsString()})
    for ssi in DB.FilteredElementCollector(doc, sh.Id).OfClass(DB.ScheduleSheetInstance):
        p = ssi.Point
        lst.append({"schedule": ssi.Id.IntegerValue, "name": name_of(doc.GetElement(ssi.ScheduleId)), "point": [round(p.X, 3), round(p.Y, 3)]})
    boxes[sh.SheetNumber] = lst
result["sheets"] = boxes

# line styles available for drafting
styles = {}
cat = doc.Settings.Categories.get_Item(DB.BuiltInCategory.OST_Lines)
for sub in cat.SubCategories:
    styles[sub.Name] = sub.Id.IntegerValue
result["line_style_ids"] = styles
