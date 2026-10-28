# -*- coding: utf-8 -*-
"""Replace Claude-built DirectShape panels with CLAUDE_Panel family instances of the same box, so the user can
edit them (Overall Width / Depth / Height, Elevation from Level, Panel Material, shape handles).

args: {"dry_run": true, "family": "<abs CLAUDE_Panel.rfa>", "material": 17584005, "tol": 0.003,
       "groups": [{"prefix": "CLAUDE door panel - 401B", "front": [1, 0], "tag": "401B tall front"}],
       "host_test": "Kohler_K-77685-NA_R2025"}
host_test (optional): place that face-based family on the top face of the first new panel, report its host,
then delete it. Rolled back on dry run or when a panel misses its box.
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "fam_lib.py"))

dry = bool(args.get("dry_run", True))
tol = float(args.get("tol", 0.003))
fam = load_family(doc, args["family"])
sym = doc.GetElement(list(fam.GetFamilySymbolIds())[0])
mat = DB.ElementId(int(args["material"]))
captured = []


class Pre(DB.IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        for fm in fa.GetFailureMessages():
            captured.append({"severity": str(fm.GetSeverity()), "text": fm.GetDescriptionText()})
            if fm.GetSeverity() == DB.FailureSeverity.Warning:
                fa.DeleteWarning(fm)
        return DB.FailureProcessingResult.Continue


t = DB.Transaction(doc, "CLAUDE panels as families (Claude 2026-10-25)")
t.Start()
fho = t.GetFailureHandlingOptions()
fho.SetFailuresPreprocessor(Pre())
t.SetFailureHandlingOptions(fho)
rows = []
all_ok = True
first = None
try:
    dss = []
    for e in DB.FilteredElementCollector(doc).OfClass(DB.DirectShape).ToElements():
        dss.append((DB.Element.Name.GetValue(e) or "", e))
    for g in args["groups"]:
        for name, e in sorted(dss, key=lambda x: x[0]):
            if not name.startswith(g["prefix"]):
                continue
            bb = e.get_BoundingBox(None)
            bmin, bmax = (bb.Min.X, bb.Min.Y, bb.Min.Z), (bb.Max.X, bb.Max.Y, bb.Max.Z)
            label = "CLAUDE %s %s" % (g["tag"], name[len(g["prefix"]):].strip())
            inst = place_box(doc, sym, bmin, bmax, g["front"], {"Panel Material": mat})
            inst.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK).Set(label)
            inst.get_Parameter(DB.BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS).Set("replaces DirectShape %d" % e.Id.IntegerValue)
            d, got = bbox_dev(doc, inst, bmin, bmax)
            ok = d <= tol
            all_ok = all_ok and ok
            rows.append({"ds": e.Id.IntegerValue, "new": inst.Id.IntegerValue, "mark": label, "dev_ft": round(d, 5), "ok": ok,
                         "facing": [round(inst.FacingOrientation.X, 3), round(inst.FacingOrientation.Y, 3)]})
            if first is None:
                first = inst
            doc.Delete(e.Id)
    host = None
    if args.get("host_test") and first is not None:
        hs = None
        for f in DB.FilteredElementCollector(doc).OfClass(DB.Family).ToElements():
            if f.Name == args["host_test"]:
                hs = doc.GetElement(list(f.GetFamilySymbolIds())[0])
        opts = DB.Options()
        opts.ComputeReferences = True
        top = None
        for gobj in first.get_Geometry(opts):
            if isinstance(gobj, DB.GeometryInstance):
                tr = gobj.Transform
                for s in gobj.GetSymbolGeometry():
                    if isinstance(s, DB.Solid):
                        for f in s.Faces:
                            if isinstance(f, DB.PlanarFace) and tr.OfVector(f.FaceNormal).Z > 0.9:
                                top = (f.Reference, tr.OfPoint(f.Origin))
        if hs is not None and top is not None:
            if not hs.IsActive:
                hs.Activate()
            bb = first.get_BoundingBox(None)
            pt = DB.XYZ((bb.Min.X + bb.Max.X) / 2, (bb.Min.Y + bb.Max.Y) / 2, top[1].Z)
            try:
                hi = doc.Create.NewFamilyInstance(top[0], pt, DB.XYZ(0, 1, 0), hs)
                doc.Regenerate()
                host = {"placed": hi.Id.IntegerValue, "host": hi.Host.Id.IntegerValue if hi.Host else None,
                        "z": round(hi.get_BoundingBox(None).Min.Z, 4), "top_z": round(top[1].Z, 4)}
                doc.Delete(hi.Id)
            except Exception as ex:
                host = {"error": str(ex).split("\n")[0]}
        else:
            host = {"error": "test family or top face not found", "family": hs is not None, "top": top is not None}
    result["rows"] = rows
    result["host_test"] = host
    if dry or not all_ok:
        t.RollBack()
        result["status"] = "DRY RUN - rolled back" if dry else "ROLLED BACK - a panel missed its box"
    else:
        result["status"] = "commit returned %s" % t.Commit()
except Exception:
    if t.HasStarted() and not t.HasEnded():
        t.RollBack()
    raise
result["failures"] = captured
result["warnings"] = doc.GetWarnings().Count
