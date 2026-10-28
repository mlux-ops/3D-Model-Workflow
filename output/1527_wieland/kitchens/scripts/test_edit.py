# -*- coding: utf-8 -*-
"""Edit test, always rolled back: set instance parameters on placed CLAUDE family instances the way a user would
in the Properties palette and measure the visible solids before / after (inches).
args: {"edits": [{"id": 18217904, "set": {"Overall Width": 26.0, "Front 1 Height": 9.0}}, ...]}  lengths in inches
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "fam_lib.py"))


def solids_in(inst):
    rows = []
    for g in inst.get_Geometry(DB.Options()):
        if isinstance(g, DB.GeometryInstance):
            for s in g.GetInstanceGeometry():
                if isinstance(s, DB.Solid) and s.Volume > 0:
                    lo, hi = [1e9] * 3, [-1e9] * 3
                    for e in s.Edges:
                        for p in e.Tessellate():
                            for k, c in enumerate((p.X, p.Y, p.Z)):
                                lo[k] = min(lo[k], c)
                                hi[k] = max(hi[k], c)
                    rows.append([round(c * 12.0, 2) for c in lo + hi])
    return sorted(rows)


t = DB.Transaction(doc, "Edit test (rolled back)")
t.Start()
out = []
try:
    for ed in args["edits"]:
        inst = doc.GetElement(DB.ElementId(int(ed["id"])))
        before = solid_bbox(inst)
        sb = solids_in(inst)
        applied = {}
        for k, v in ed["set"].items():
            p = inst.LookupParameter(k)
            if isinstance(v, bool):
                applied[k] = p.Set(1 if v else 0)
            else:
                applied[k] = p.Set(v / 12.0)
        doc.Regenerate()
        after = solid_bbox(inst)
        sa = solids_in(inst)
        out.append({"id": ed["id"], "mark": inst.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK).AsString(), "set": ed["set"],
                    "applied": applied, "extent_in_before": [round(b * 12.0, 2) for b in before],
                    "extent_in_after": [round(a * 12.0, 2) for a in after], "solids_before": sb, "solids_after": sa,
                    "warnings_after": doc.GetWarnings().Count})
finally:
    t.RollBack()
result["edits"] = out
result["status"] = "rolled back"
