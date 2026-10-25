# -*- coding: utf-8 -*-
"""Model 3/32 in seam reveals on the in-place cabinets, then optionally delete elements (the fridge models).

Three passes inside one TransactionGroup:
  1. a CLAUDE_Gap_Void_V / _H void instance per seam, registered as an instance void cut on the cabinet
     (only rotations about Z; a failures preprocessor records and deletes the voids Revit cannot cut with);
  2. the seams that failed are retried with the face normal flipped (recessed openings such as the fridge bay);
  3. seams that still fail get a DirectShape reveal strip instead: 3/32 in wide, 1/16 in proud of the face,
     painted the dark reveal material, so they read the same in renders.

args: {"dry_run": true, "family": "CLAUDE_Gap_Void", "strip_material": 17585478,
       "grooves": [{"element": 15414248, "a": [x,y,z], "b": [x,y,z], "n": [nx,ny,nz], "tag": "..."}],
       "delete_ids": [15414257]}
"""
import os
import math
from Autodesk.Revit import DB
from Autodesk.Revit.DB import Structure
from System.Collections.Generic import List

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

dry_run = bool(args.get("dry_run", True))
base = args.get("family", "CLAUDE_Gap_Void")
grooves = args.get("grooves", [])
delete_ids = [int(i) for i in args.get("delete_ids", [])]
strip_mat = DB.ElementId(int(args.get("strip_material", 17585478)))
WIDTH = 0.09375 / 12.0
PROUD = 0.0625 / 12.0

symbols = {}
for f in DB.FilteredElementCollector(doc).OfClass(DB.Family):
    for kind in ("V", "H"):
        if f.Name == "%s_%s_R2025" % (base, kind):
            symbols[kind] = doc.GetElement(list(f.GetFamilySymbolIds())[0])
if len(symbols) < 2:
    raise RuntimeError("void families not loaded: %s" % list(symbols.keys()))


def V(a):
    return DB.XYZ(float(a[0]), float(a[1]), float(a[2]))


def angle_about_z(from_vec, to_vec):
    return math.atan2(from_vec.X * to_vec.Y - from_vec.Y * to_vec.X, from_vec.X * to_vec.X + from_vec.Y * to_vec.Y)


captured = []


class Pre(DB.IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        to_delete = List[DB.ElementId]()
        for fm in fa.GetFailureMessages():
            ids = [i.IntegerValue for i in fm.GetFailingElementIds()]
            extra = [i.IntegerValue for i in fm.GetAdditionalElementIds()]
            captured.append({"severity": str(fm.GetSeverity()), "text": fm.GetDescriptionText(), "ids": ids, "extra": extra})
            if fm.GetSeverity() == DB.FailureSeverity.Error:
                for i in fm.GetFailingElementIds():
                    e = doc.GetElement(i)
                    if e is not None and family_name(e).startswith(base):
                        to_delete.Add(i)
            elif fm.GetSeverity() == DB.FailureSeverity.Warning:
                fa.DeleteWarning(fm)
        if to_delete.Count > 0:
            fa.DeleteElements(to_delete)
            return DB.FailureProcessingResult.ProceedWithCommit
        return DB.FailureProcessingResult.Continue


def place_void(g, flip):
    a, b, n = V(g["a"]), V(g["b"]), V(g["n"]).Normalize()
    if flip:
        n = n.Negate()
    if abs(n.Z) > 0.01:
        raise ValueError("only vertical faces are supported")
    d = b - a
    L = d.GetLength()
    if L < 0.05:
        raise ValueError("too short")
    d = d.Normalize()
    if abs(d.DotProduct(n)) > 0.01:
        raise ValueError("line not in face plane")
    if abs(d.Z) > 0.99:
        origin = a if a.Z < b.Z else b
        inst = doc.Create.NewFamilyInstance(origin, symbols["V"], Structure.StructuralType.NonStructural)
        ang = angle_about_z(DB.XYZ.BasisY, n)
        kind = "V"
    elif abs(d.Z) < 0.01:
        if d.CrossProduct(n).Z < 0:
            origin, d = b, d.Negate()
        else:
            origin = a
        inst = doc.Create.NewFamilyInstance(origin, symbols["H"], Structure.StructuralType.NonStructural)
        ang = angle_about_z(DB.XYZ.BasisX, d)
        kind = "H"
    else:
        raise ValueError("sloped seam not supported")
    if abs(ang) > 1e-6:
        DB.ElementTransformUtils.RotateElement(doc, inst.Id, DB.Line.CreateBound(origin, origin + DB.XYZ.BasisZ), ang)
    inst.LookupParameter("Groove Length").Set(L)
    host = doc.GetElement(DB.ElementId(int(g["element"])))
    DB.InstanceVoidCutUtils.AddInstanceVoidCut(doc, host, inst)
    return inst.Id.IntegerValue, kind, L


def run_pass(name, items, flip):
    """Place voids for `items`; returns (placed list, failed-at-placement list, ids deleted by Revit)."""
    global captured
    captured = []
    placed, failed = [], []
    t = DB.Transaction(doc, name)
    t.Start()
    fho = t.GetFailureHandlingOptions()
    fho.SetFailuresPreprocessor(Pre())
    fho.SetClearAfterRollback(True)
    t.SetFailureHandlingOptions(fho)
    for s in symbols.values():
        if not s.IsActive:
            s.Activate()
    for g in items:
        try:
            vid, kind, L = place_void(g, flip)
            placed.append({"g": g, "id": vid, "kind": kind, "len": round(L, 3)})
        except Exception as ex:
            failed.append({"tag": g.get("tag"), "error": str(ex).split("\n")[0]})
    status = t.Commit()
    log.append("%s: %s" % (name, status))
    rejected = set()
    for c in captured:
        for i in c["ids"] + c["extra"]:
            rejected.add(i)
    ok = [p for p in placed if p["id"] not in rejected]
    bad = [p["g"] for p in placed if p["id"] in rejected]
    return ok, failed, bad


def make_strips(items):
    t = DB.Transaction(doc, "Seam reveal strips")
    t.Start()
    cat_id = DB.ElementId(DB.BuiltInCategory.OST_Casework)
    opts = DB.Options()
    opts.ComputeReferences = True
    made = []
    for g in items:
        a, b, n = V(g["a"]), V(g["b"]), V(g["n"]).Normalize()
        d = (b - a).Normalize()
        L = (b - a).GetLength()
        w = d.CrossProduct(n).Normalize()  # in-face direction across the seam
        hw = WIDTH / 2.0
        # box: along d by L, across by WIDTH, along n from -PROUD (just inside the face) to +PROUD
        p0 = a - w * hw - n * PROUD
        loop = DB.CurveLoop()
        c = [p0, p0 + w * WIDTH, p0 + w * WIDTH + n * (2 * PROUD), p0 + n * (2 * PROUD)]
        for i in range(4):
            loop.Append(DB.Line.CreateBound(c[i], c[(i + 1) % 4]))
        loops = List[DB.CurveLoop]()
        loops.Add(loop)
        solid = DB.GeometryCreationUtilities.CreateExtrusionGeometry(loops, d, L)
        ds = DB.DirectShape.CreateElement(doc, cat_id)
        ds.ApplicationId = "Claude-kitchens"
        ds.ApplicationDataId = "reveal strip"
        ds.SetShape(List[DB.GeometryObject]([solid]))
        ds.Name = "CLAUDE reveal strip"
        doc.Regenerate()
        for gg in (ds.get_Geometry(opts) or []):
            if isinstance(gg, DB.Solid):
                for f in gg.Faces:
                    doc.Paint(ds.Id, f, strip_mat)
        made.append({"id": ds.Id.IntegerValue, "tag": g.get("tag"), "element": g.get("element")})
    t.Commit()
    return made


tg = DB.TransactionGroup(doc, "Cabinet seam reveals 3/32 in (Claude 2026-10-25)")
tg.Start()
try:
    ok1, failed1, bad1 = run_pass("Seam reveals pass 1", grooves, False)
    ok2, failed2, bad2 = run_pass("Seam reveals pass 2 (flipped)", bad1, True) if bad1 else ([], [], [])
    strips = make_strips(bad2) if bad2 else []
    deleted = []
    if delete_ids:
        t = DB.Transaction(doc, "Remove fridge models")
        t.Start()
        for i in delete_ids:
            try:
                doc.Delete(DB.ElementId(i))
                deleted.append(i)
            except Exception as ex:
                failed1.append({"delete": i, "error": str(ex).split("\n")[0]})
        t.Commit()
    result.update({"dry_run": dry_run, "void_cuts": len(ok1) + len(ok2), "void_cuts_flipped": len(ok2),
                   "strips": len(strips), "placement_failures": failed1 + failed2, "deleted": deleted,
                   "void_ids": [p["id"] for p in ok1 + ok2], "strip_ids": [s["id"] for s in strips],
                   "strip_tags": [s["tag"] for s in strips], "warnings": doc.GetWarnings().Count})
    if dry_run:
        tg.RollBack()
        log.append("dry run: rolled back")
    else:
        tg.Assimilate()
except Exception:
    if tg.HasStarted():
        tg.RollBack()
    raise
