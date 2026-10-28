# -*- coding: utf-8 -*-
"""Place the oven-column Gola L channels in both duplex units hosted on the cabinet front face, as the triplex
channels are (NewFamilyInstance(face reference, line, symbol)). Source: the two triplex 101B channels.
401B = source translated; 401A = translated then mirrored about the party wall. For each host two face references
are tried (symbol geometry, then instance geometry - the mirrored in-place family of 401A refuses the first) and
both line directions; the placement whose bbox and facing match the expected result is kept. Rolled back on dry
run or on any mismatch. Warnings are deleted by a failure preprocessor and the commit status is reported.

args: {"dry_run": true, "delete_ids": [], "source_ids": [17407506, 17408160], "translation": [0, -4.1325, 32.0],
       "mirror_x": -532.7004, "tol": 0.03,
       "hosts": {"401B": {"elem": 15414248, "axis": "x", "sign": 1, "at": -551.409, "within": {"y": [177.0, 181.5]}},
                 "401A": {"elem": 18183121, "axis": "x", "sign": -1, "at": -513.99, "within": {"y": [177.0, 181.5]}}}}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "sheet_lib.py"))

dry = bool(args.get("dry_run", True))
tr = args["translation"]
mx = float(args["mirror_x"])
tol = float(args.get("tol", 0.03))
hosts = args["hosts"]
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


def instance_face_ref(h):
    """Largest planar face from the element's instance geometry matching the host spec, or None."""
    el = doc.GetElement(DB.ElementId(int(h["elem"])))
    o = DB.Options()
    o.ComputeReferences = True
    best = None
    for g in el.get_Geometry(o):
        if not isinstance(g, DB.GeometryInstance):
            continue
        for s in g.GetInstanceGeometry():
            if not isinstance(s, DB.Solid):
                continue
            for f in s.Faces:
                if not isinstance(f, DB.PlanarFace) or f.Reference is None:
                    continue
                if abs(_comp(f.FaceNormal, h["axis"]) - h["sign"]) > 0.01:
                    continue
                if abs(_comp(f.Origin, h["axis"]) - h["at"]) > 0.03:
                    continue
                fmn, fmx = face_bbox(f)
                ok = True
                for ax, (lo, hi) in h.get("within", {}).items():
                    if _comp(fmx, ax) < lo or _comp(fmn, ax) > hi:
                        ok = False
                if ok and (best is None or f.Area > best.Area):
                    best = f
    return best.Reference if best is not None else None


def try_place(face_ref, kind, src, p0, p1, h, mn, mxp, off_val, tries):
    a = DB.XYZ(h["at"], p0.Y, p0.Z)
    b = DB.XYZ(h["at"], p1.Y, p1.Z)
    try:
        inst = doc.Create.NewFamilyInstance(face_ref, DB.Line.CreateBound(a, b), src.Symbol)
    except Exception as ex:
        tries.append({"ref": kind, "dir": v3(p1 - p0), "error": str(ex)[:160]})
        return None
    doc.Regenerate()
    p = inst.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
    if off_val is not None and p is not None and not p.IsReadOnly:
        p.Set(off_val)
        doc.Regenerate()
    ib = inst.get_BoundingBox(None)
    dz0 = mn.Z - ib.Min.Z
    if abs(dz0) > 1e-4:
        try:
            DB.ElementTransformUtils.MoveElement(doc, inst.Id, DB.XYZ(0.0, 0.0, dz0))
            doc.Regenerate()
            ib = inst.get_BoundingBox(None)
        except Exception as ex:
            tries.append({"ref": kind, "dir": v3(p1 - p0), "move_error": str(ex)[:120]})
    dx = max(abs(ib.Min.X - mn.X), abs(ib.Max.X - mxp.X))
    dz = max(abs(ib.Min.Z - mn.Z), abs(ib.Max.Z - mxp.Z))
    face_ok = inst.FacingOrientation.IsAlmostEqualTo(src.FacingOrientation)
    tries.append({"ref": kind, "dir": v3(p1 - p0), "got": [v3(ib.Min), v3(ib.Max)], "dx": round(dx, 3), "dz": round(dz, 3),
                  "facing": v3(inst.FacingOrientation), "want_facing": v3(src.FacingOrientation), "face_ok": face_ok,
                  "host": DB.Element.Name.GetValue(inst.Host) if inst.Host else None})
    if dx <= tol and dz <= tol and face_ok:
        return inst
    doc.Delete(inst.Id)
    return None


t = DB.Transaction(doc, "Duplex oven-column Gola channels (Claude 2026-10-25)")
t.Start()
fho = t.GetFailureHandlingOptions()
fho.SetFailuresPreprocessor(Pre())
fho.SetClearAfterRollback(True)
t.SetFailureHandlingOptions(fho)
report = []
try:
    for eid in args.get("delete_ids", []):
        e = doc.GetElement(DB.ElementId(int(eid)))
        if e is not None:
            doc.Delete(e.Id)
    for unit, mode in (("401B", "translate"), ("401A", "mirror")):
        h = hosts[unit]
        face_refs = []
        try:
            face_refs.append(("symbol", find_face_ref(doc, h["elem"], h["axis"], h["sign"], h["at"], 0.03, h.get("within"))))
        except Exception as ex:
            report.append({"unit": unit, "symbol_ref_error": str(ex)[:160]})
        try:
            r = instance_face_ref(h)
            if r is not None:
                face_refs.append(("instance", r))
        except Exception as ex:
            report.append({"unit": unit, "instance_ref_error": str(ex)[:160]})
        for sid in args["source_ids"]:
            src = doc.GetElement(DB.ElementId(int(sid)))
            bb = src.get_BoundingBox(None)
            crv = src.Location.Curve
            pts = [crv.GetEndPoint(0), crv.GetEndPoint(1)]
            mn = DB.XYZ(bb.Min.X + tr[0], bb.Min.Y + tr[1], bb.Min.Z + tr[2])
            mxp = DB.XYZ(bb.Max.X + tr[0], bb.Max.Y + tr[1], bb.Max.Z + tr[2])
            pts = [DB.XYZ(p.X + tr[0], p.Y + tr[1], p.Z + tr[2]) for p in pts]
            if mode == "mirror":
                mn, mxp = DB.XYZ(2 * mx - mxp.X, mn.Y, mn.Z), DB.XYZ(2 * mx - mn.X, mxp.Y, mxp.Z)
                pts = [DB.XYZ(2 * mx - p.X, p.Y, p.Z) for p in pts]
            off = src.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
            off_val = off.AsDouble() if off is not None and off.HasValue else None
            placed = None
            tries = []
            for kind, face_ref in face_refs:
                for p0, p1 in ((pts[0], pts[1]), (pts[1], pts[0])):
                    placed = try_place(face_ref, kind, src, p0, p1, h, mn, mxp, off_val, tries)
                    if placed is not None:
                        break
                if placed is not None:
                    break
            report.append({"unit": unit, "source": int(sid), "want": [v3(mn), v3(mxp)],
                           "placed": placed.Id.IntegerValue if placed else None, "tries": tries})
    result["report"] = report
    if dry or any(("source" in r and r["placed"] is None) for r in report):
        t.RollBack()
        result["status"] = "DRY RUN - rolled back" if dry else "ROLLED BACK - a channel did not match"
    else:
        st = t.Commit()
        result["status"] = "commit returned %s" % st
except Exception:
    t.RollBack()
    raise
result["failures"] = captured
