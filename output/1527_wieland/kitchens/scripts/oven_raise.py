# -*- coding: utf-8 -*-
"""Place the duplex wall ovens at the triplex height: copy the triplex 101B oven pair by a translation into 401B,
mirror the copies into 401A about the party wall, then switch the ovens to the duplex schedule's black types.
Warnings raised at commit are deleted by a failure preprocessor (an unanswered warning dialog blocked Revit for
16-23 minutes twice and a Cancel rolled the first real run back); every failure is captured in result["failures"]
and the commit status is reported. Rolled back on dry run.

args: {"dry_run": true, "source_ids": [17349323, 16038717], "translation": [0, -4.1325, 32.0],
       "mirror_x": -532.7004, "retype": {"11805340_USA_H7180BP_EDST-CLST": 17237247, "11804470_USA_H7170BM_EDST-CLST": 15272504}}
"""
from Autodesk.Revit import DB
from System.Collections.Generic import List

dry = bool(args.get("dry_run", True))
src = [DB.ElementId(int(i)) for i in args["source_ids"]]
tr = args["translation"]
retype = args.get("retype", {})
captured = []


class Pre(DB.IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        for fm in fa.GetFailureMessages():
            captured.append({"severity": str(fm.GetSeverity()), "text": fm.GetDescriptionText(),
                             "ids": [i.IntegerValue for i in fm.GetFailingElementIds()],
                             "resolutions": fm.HasResolutions()})
            if fm.GetSeverity() == DB.FailureSeverity.Warning:
                fa.DeleteWarning(fm)
        return DB.FailureProcessingResult.Continue


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def name_of(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def describe(e):
    bb = e.get_BoundingBox(None)
    d = {"id": e.Id.IntegerValue, "family": "", "type": name_of(e), "min": v3(bb.Min) if bb else None, "max": v3(bb.Max) if bb else None}
    try:
        d["family"] = e.Symbol.Family.Name
        d["facing"] = v3(e.FacingOrientation)
    except Exception:
        pass
    try:
        d["host"] = name_of(e.Host) if e.Host else None
    except Exception:
        d["host"] = None
    for bip, key in ((DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM, "offset"), (DB.BuiltInParameter.INSTANCE_ELEVATION_PARAM, "elevation")):
        p = e.get_Parameter(bip)
        if p is not None and p.HasValue:
            d[key] = p.AsValueString()
    return d


t = DB.Transaction(doc, "Duplex wall ovens at triplex height (Claude 2026-10-25)")
t.Start()
fho = t.GetFailureHandlingOptions()
fho.SetFailuresPreprocessor(Pre())
fho.SetClearAfterRollback(True)
t.SetFailureHandlingOptions(fho)
try:
    ids = List[DB.ElementId]()
    for i in src:
        ids.Add(i)
    copied = DB.ElementTransformUtils.CopyElements(doc, ids, DB.XYZ(tr[0], tr[1], tr[2]))
    doc.Regenerate()
    b_ids = list(copied)
    retyped = []
    for cid in b_ids:
        e = doc.GetElement(cid)
        try:
            fam = e.Symbol.Family.Name
        except Exception:
            continue
        if fam in retype:
            try:
                e.ChangeTypeId(DB.ElementId(int(retype[fam])))
                retyped.append([cid.IntegerValue, fam, retype[fam]])
            except Exception as ex:
                retyped.append([cid.IntegerValue, fam, "FAILED: %s" % str(ex)[:120]])
    doc.Regenerate()
    unit_b = [describe(doc.GetElement(cid)) for cid in b_ids]
    ids2 = List[DB.ElementId]()
    for cid in b_ids:
        ids2.Add(cid)
    plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisX, DB.XYZ(float(args["mirror_x"]), 0, 0))
    mirrored = DB.ElementTransformUtils.MirrorElements(doc, ids2, plane, True)
    doc.Regenerate()
    a_ids = list(mirrored)
    unit_a = [describe(doc.GetElement(cid)) for cid in a_ids]
    result["401B"] = unit_b
    result["401A"] = unit_a
    result["retyped"] = retyped
    result["ids_401B"] = [c.IntegerValue for c in b_ids]
    result["ids_401A"] = [c.IntegerValue for c in a_ids]
    if dry:
        t.RollBack()
        result["status"] = "DRY RUN - rolled back"
    else:
        st = t.Commit()
        result["status"] = "commit returned %s" % st
        result["exists_after"] = [doc.GetElement(c) is not None for c in b_ids + a_ids]
except Exception:
    t.RollBack()
    raise
result["failures"] = captured
