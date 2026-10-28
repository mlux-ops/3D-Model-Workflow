# -*- coding: utf-8 -*-
"""Pilot: build CLAUDE_Panel (Casework), a flat panel with instance Width / Depth (thickness) / Height and a
material, flex it, save it, close it. args: {"out": "<abs .rfa>"}"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "fam_lib.py"))

app = uiapp.Application
F = Fam(app)
report = {"stage": "start"}
t = DB.Transaction(F.doc, "Panel")
try:
    t.Start()
    F.setup(24.0, 0.75, 30.0)
    F.material("Panel Material")
    F.text("Description", "CLAUDE flat panel - door / drawer front, end or rear panel, filler, toe")
    F.doc.Regenerate()
    F.box("Left", "Right", "Front", "Back", 0.0, "Overall Height", mat="Panel Material", label="panel")
    report["stage"] = "geometry"
    report["flex"] = {}
    for tag, vals in (("default", {"Overall Width": 24.0, "Overall Depth": 0.75, "Overall Height": 30.0}), ("min", {"Overall Width": 2.0, "Overall Depth": 0.25, "Overall Height": 1.0}),
                      ("max", {"Overall Width": 96.0, "Overall Depth": 3.0, "Overall Height": 108.0}), ("back", {"Overall Width": 24.0, "Overall Depth": 0.75, "Overall Height": 30.0})):
        report["flex"][tag] = F.flex(vals)
    report["warnings"] = [w.GetDescriptionText() for w in F.doc.GetWarnings()]
    t.Commit()
    F.save(args["out"])
    report["stage"] = "saved"
except Exception as ex:
    import traceback
    report["error"] = traceback.format_exc()
finally:
    if t.HasStarted() and not t.HasEnded():
        t.RollBack()
    F.doc.Close(False)
result.update(report)
