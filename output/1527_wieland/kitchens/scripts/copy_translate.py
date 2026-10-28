# -*- coding: utf-8 -*-
"""Copy elements by a translation (CopyElements keeps face hosts when a matching host exists at the target) and
report the copies' bbox, host and facing against the expected translated bbox. Warnings are deleted by a failure
preprocessor; the commit status is reported. Rolled back on dry run or when a copy misses its expected bbox.

args: {"dry_run": true, "groups": [{"label": "401B gola", "ids": [17407506, 17408160], "translation": [0, -4.1325, 32.0]},
                                   {"label": "401A gola", "ids": [18182690, 18182691], "translation": [0, -4.1325, 32.0]}],
       "tol": 0.03}
"""
from Autodesk.Revit import DB
from System.Collections.Generic import List

dry = bool(args.get("dry_run", True))
tol = float(args.get("tol", 0.03))
captured = []


class Pre(DB.IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        for fm in fa.GetFailureMessages():
            captured.append({"severity": str(fm.GetSeverity()), "text": fm.GetDescriptionText(),
                             "ids": [i.IntegerValue for i in fm.GetFailingElementIds()]})
            if fm.GetSeverity() == DB.FailureSeverity.Warning:
                fa.DeleteWarning(fm)
        return DB.FailureProcessingResult.Continue


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


t = DB.Transaction(doc, "Copy by translation (Claude 2026-10-25)")
t.Start()
fho = t.GetFailureHandlingOptions()
fho.SetFailuresPreprocessor(Pre())
fho.SetClearAfterRollback(True)
t.SetFailureHandlingOptions(fho)
report = []
all_ok = True
try:
    for g in args["groups"]:
        tr = g["translation"]
        ids = List[DB.ElementId]()
        srcs = []
        for i in g["ids"]:
            ids.Add(DB.ElementId(int(i)))
            srcs.append(doc.GetElement(DB.ElementId(int(i))))
        copied = list(DB.ElementTransformUtils.CopyElements(doc, ids, DB.XYZ(tr[0], tr[1], tr[2])))
        doc.Regenerate()
        retype = args.get("retype", {})
        for cid in copied:
            e = doc.GetElement(cid)
            try:
                fam = e.Symbol.Family.Name
            except Exception:
                continue
            if fam in retype:
                e.ChangeTypeId(DB.ElementId(int(retype[fam])))
        doc.Regenerate()
        rows = []
        # CopyElements does not return the copies in source order: match each copy to its nearest translated source
        for cid in copied:
            e = doc.GetElement(cid)
            cb = e.get_BoundingBox(None)
            best = None
            for cand in srcs:
                sb = cand.get_BoundingBox(None)
                wmin = DB.XYZ(sb.Min.X + tr[0], sb.Min.Y + tr[1], sb.Min.Z + tr[2])
                wmax = DB.XYZ(sb.Max.X + tr[0], sb.Max.Y + tr[1], sb.Max.Z + tr[2])
                dd = max(abs(cb.Min.X - wmin.X), abs(cb.Min.Y - wmin.Y), abs(cb.Min.Z - wmin.Z),
                         abs(cb.Max.X - wmax.X), abs(cb.Max.Y - wmax.Y), abs(cb.Max.Z - wmax.Z))
                if best is None or dd < best[0]:
                    best = (dd, cand, wmin, wmax)
            d, src, want_min, want_max = best
            ok = d <= tol
            all_ok = all_ok and ok
            row = {"source": src.Id.IntegerValue, "copy": cid.IntegerValue, "got": [v3(cb.Min), v3(cb.Max)],
                   "want": [v3(want_min), v3(want_max)], "max_dev": round(d, 3), "ok": ok}
            try:
                row["family"] = e.Symbol.Family.Name
                row["host"] = DB.Element.Name.GetValue(e.Host) if e.Host else None
                row["facing"] = v3(e.FacingOrientation)
                row["src_facing"] = v3(src.FacingOrientation)
            except Exception:
                pass
            rows.append(row)
        report.append({"label": g["label"], "rows": rows})
    result["report"] = report
    if dry or not all_ok:
        t.RollBack()
        result["status"] = "DRY RUN - rolled back" if dry else "ROLLED BACK - a copy missed its bbox"
    else:
        st = t.Commit()
        result["status"] = "commit returned %s" % st
except Exception:
    t.RollBack()
    raise
result["failures"] = captured
