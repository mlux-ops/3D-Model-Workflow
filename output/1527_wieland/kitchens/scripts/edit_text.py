# -*- coding: utf-8 -*-
"""Replace the text of text notes in a view. args: {"view": id, "edits": [{"startswith": "2. ALL", "text": "..."}]}"""
from Autodesk.Revit import DB

v = doc.GetElement(DB.ElementId(int(args["view"])))
changed = []
t = DB.Transaction(doc, "Kitchen sheets text edit (Claude 2026-10-25)")
t.Start()
try:
    for tn in DB.FilteredElementCollector(doc, v.Id).OfClass(DB.TextNote):
        for ed in args["edits"]:
            if tn.Text.strip().startswith(ed["startswith"]):
                tn.Text = ed["text"]
                changed.append(tn.Id.IntegerValue)
    t.Commit()
except Exception:
    t.RollBack()
    raise
result["changed"] = changed
