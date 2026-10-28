# -*- coding: utf-8 -*-
"""Stage 3a: cabinet legend drafting views (one per sheet), styled like the existing appliance schedule views.

args: {"dry_run": true, "spec": {...}}  (spec = sheet_legend.json)
spec: {"like_view": 17992826, "text_type": 205574, "legends": [{"name", "title", "sheet_id", "sheet_pos", "cols": [[header, width_ft], ...],
       "rows": [[cell, ...], ...], "notes": ["..."], "vp_type": "Title w Line", "replace_existing": true}]}
Cells wrap inside their column; a row's height follows its tallest cell.
"""
import math
from Autodesk.Revit import DB

spec = args["spec"]
dry = bool(args.get("dry_run", True))
log_out = []

like = doc.GetElement(DB.ElementId(int(spec["like_view"])))
vft_id = like.GetTypeId()
line_style_id = None
for e in DB.FilteredElementCollector(doc, like.Id).OfClass(DB.CurveElement):
    line_style_id = e.LineStyle.Id
    break
text_type_id = DB.ElementId(int(spec["text_type"]))
CHAR_W = float(spec.get("char_w", 0.105))   # model ft per character at 1:24 (0.105 for 1/16 in Arial, 0.08 for 3/64 in)
LINE_H = float(spec.get("line_h", 0.42))
PAD = float(spec.get("pad", 0.12))

vp_types = {}
for vt in DB.FilteredElementCollector(doc).OfClass(DB.ElementType):
    if vt.FamilyName == "Viewport":
        vp_types[DB.Element.Name.GetValue(vt)] = vt.Id


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def wrap(text, width_ft):
    n = max(8, int((width_ft - 0.2) / CHAR_W))
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def add_line(view, p1, p2):
    ln = DB.Line.CreateBound(DB.XYZ(p1[0], p1[1], 0), DB.XYZ(p2[0], p2[1], 0))
    dc = doc.Create.NewDetailCurve(view, ln)
    if line_style_id is not None:
        dc.LineStyle = doc.GetElement(line_style_id)
    return dc


def add_text(view, x, y, text):
    opts = DB.TextNoteOptions(text_type_id)
    opts.HorizontalAlignment = DB.HorizontalTextAlignment.Left
    return DB.TextNote.Create(doc, view.Id, DB.XYZ(x, y, 0), text, opts)


t = DB.Transaction(doc, "Kitchen sheets cabinet legends (Claude 2026-10-25)")
t.Start()
try:
    created = []
    for lg in spec["legends"]:
        # remove an earlier copy of the same name
        for v in list(DB.FilteredElementCollector(doc).OfClass(DB.ViewDrafting).ToElements()):
            if v.Name == lg["name"] and lg.get("replace_existing", True):
                doc.Delete(v.Id)
        view = DB.ViewDrafting.Create(doc, vft_id)
        view.Name = lg["name"]
        view.Scale = 24
        p = view.get_Parameter(DB.BuiltInParameter.VIEW_DESCRIPTION)
        if p is not None:
            p.Set(lg.get("title", ""))
        cols = lg["cols"]
        xs = [0.0]
        for h, w in cols:
            xs.append(xs[-1] + w)
        total_w = xs[-1]
        # title line above the table
        add_text(view, 0.0, 0.35, lg["heading"])
        y = 0.0
        rows = [[h for h, w in cols]] + lg["rows"]
        row_tops = [0.0]
        for row in rows:
            wrapped = [wrap(str(c), cols[i][1]) for i, c in enumerate(row)]
            n = max(len(wl) for wl in wrapped)
            h = LINE_H * n + PAD
            for i, wl in enumerate(wrapped):
                add_text(view, xs[i] + 0.1, y - 0.12, "\r".join(wl))
            y -= h
            row_tops.append(y)
        # notes block spanning the table width
        for note in lg.get("notes", []):
            wl = wrap(note, total_w)
            add_text(view, 0.1, y - 0.12, "\r".join(wl))
            y -= LINE_H * len(wl) + PAD
            row_tops.append(y)
        y_bottom = y
        # grid: verticals over the table rows only, horizontals for every row and the notes
        table_bottom = row_tops[len(rows)]
        for x in xs:
            add_line(view, (x, 0.0), (x, table_bottom))
        for yy in row_tops[:len(rows) + 1]:
            add_line(view, (0.0, yy), (total_w, yy))
        add_line(view, (0.0, y_bottom), (total_w, y_bottom))
        add_line(view, (0.0, table_bottom), (0.0, y_bottom))
        add_line(view, (total_w, table_bottom), (total_w, y_bottom))
        vp = None
        if lg.get("sheet_id"):
            sh = doc.GetElement(DB.ElementId(int(lg["sheet_id"])))
            # drop an existing viewport of an earlier legend copy is handled by the view deletion above
            vp = DB.Viewport.Create(doc, sh.Id, view.Id, DB.XYZ(lg["sheet_pos"][0], lg["sheet_pos"][1], 0))
            if lg.get("vp_type") in vp_types:
                vp.ChangeTypeId(vp_types[lg["vp_type"]])
        doc.Regenerate()
        box = vp.GetBoxOutline() if vp else None
        created.append({"name": lg["name"], "view_id": view.Id.IntegerValue, "viewport_id": vp.Id.IntegerValue if vp else None,
                        "width_ft": round(total_w, 2), "height_ft": round(-y_bottom, 2),
                        "box": [[round(box.MinimumPoint.X, 3), round(box.MinimumPoint.Y, 3)], [round(box.MaximumPoint.X, 3), round(box.MaximumPoint.Y, 3)]] if box else None})
    result["created"] = created
    if dry:
        t.RollBack()
        result["status"] = "DRY RUN - rolled back"
    else:
        t.Commit()
        result["status"] = "committed"
except Exception:
    t.RollBack()
    raise
result["log"] = log_out
