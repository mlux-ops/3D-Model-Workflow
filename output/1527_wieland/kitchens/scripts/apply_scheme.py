# -*- coding: utf-8 -*-
"""Apply the cabinet material scheme (tall = Cabinet Wood Veneer, base = Laminate Linen Glossy) to in-place
cabinets by painting faces, plus flat DirectShape door panels where a single face spans both tall and base.

args: {"dry_run": true, "ops": [
   {"op": "paint", "element": 15414248, "solid_z": [38.6, 47.9], "face_z": [38.6, 47.9], "face_normal": "x|y|side|any",
    "face_y": [..], "face_x": [..], "material": 205407},
   {"op": "panel", "name": "...", "plane": "x", "at": -551.41, "normal": 1, "u": [177.03, 181.42], "z": [39.0, 47.8], "material": 17584005}
]}
paint: faces of solids whose bbox lies in solid_z, restricted by face bbox ranges and normal class
("side" = not up/down). Paint uses the face reference's element id (works for in-place families).
panel: 1/2 in flat plate on the given plane, category Casework, every face painted with the material.
"""
import os
from Autodesk.Revit import DB
from System.Collections.Generic import List

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

dry_run = bool(args.get("dry_run", True))
ops = args.get("ops", [])
PLATE = 0.5 / 12.0
opts = DB.Options()
opts.ComputeReferences = True
opts.DetailLevel = DB.ViewDetailLevel.Fine


def in_range(v, rng):
    return rng is None or (rng[0] - 0.02 <= v <= rng[1] + 0.02)


def face_bbox(f):
    xs, ys, zs = [], [], []
    for loop in f.EdgeLoops:
        for ed in loop:
            for p in ed.Tessellate():
                xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
    return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))


report = []
tg = DB.TransactionGroup(doc, "Cabinet material scheme (Claude 2026-10-25)")
tg.Start()
try:
    t = DB.Transaction(doc, "Cabinet material scheme")
    t.Start()
    cat_id = DB.ElementId(DB.BuiltInCategory.OST_Casework)
    for o in ops:
        if o["op"] == "delete":
            gone = []
            for i in o["ids"]:
                try:
                    doc.Delete(DB.ElementId(int(i)))
                    gone.append(int(i))
                except Exception as ex:
                    report.append({"op": "delete", "id": i, "error": str(ex).split("\n")[0]})
            report.append({"op": "delete", "deleted": gone})
            continue
        mat = DB.ElementId(int(o["material"]))
        if o["op"] == "panel":
            plane, at, normal = o["plane"], float(o["at"]), float(o["normal"])
            u0, u1 = [float(v) for v in o["u"]]
            z0, z1 = [float(v) for v in o["z"]]
            a, b = at, at + normal * PLATE
            if plane == "x":
                pts = [DB.XYZ(a, u0, 0), DB.XYZ(b, u0, 0), DB.XYZ(b, u1, 0), DB.XYZ(a, u1, 0)]
            else:
                pts = [DB.XYZ(u0, a, 0), DB.XYZ(u0, b, 0), DB.XYZ(u1, b, 0), DB.XYZ(u1, a, 0)]
            loop = DB.CurveLoop()
            for i in range(4):
                loop.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
            loops = List[DB.CurveLoop]()
            loops.Add(loop)
            solid = DB.GeometryCreationUtilities.CreateExtrusionGeometry(loops, DB.XYZ.BasisZ, z1 - z0)
            solid = DB.SolidUtils.CreateTransformed(solid, DB.Transform.CreateTranslation(DB.XYZ(0, 0, z0)))
            ds = DB.DirectShape.CreateElement(doc, cat_id)
            ds.ApplicationId = "Claude-kitchens"
            ds.ApplicationDataId = o["name"]
            ds.SetShape(List[DB.GeometryObject]([solid]))
            ds.Name = "CLAUDE door panel - %s" % o["name"]
            try:
                ds.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK).Set("CLAUDE door panel %s" % o["name"])
            except Exception:
                pass
            doc.Regenerate()  # a fresh DirectShape has no geometry until the document regenerates
            n = 0
            for g in (ds.get_Geometry(opts) or []):
                if isinstance(g, DB.Solid):
                    for f in g.Faces:
                        doc.Paint(ds.Id, f, mat)
                        n += 1
            report.append({"op": "panel", "name": o["name"], "id": ds.Id.IntegerValue, "faces_painted": n})
            continue

        e = doc.GetElement(DB.ElementId(int(o["element"])))
        sz = o.get("solid_z")
        fz, fx, fy = o.get("face_z"), o.get("face_x"), o.get("face_y")
        ncls = o.get("face_normal", "side")
        n_ok, n_err, errs = 0, 0, set()
        stack = []
        for g in e.get_Geometry(opts):
            if isinstance(g, DB.GeometryInstance):
                stack.extend([gg for gg in g.GetInstanceGeometry()])
            else:
                stack.append(g)
        for g in stack:
            if not isinstance(g, DB.Solid) or g.Volume < 1e-6:
                continue
            sb = g.GetBoundingBox()
            mn, mx = sb.Transform.OfPoint(sb.Min), sb.Transform.OfPoint(sb.Max)
            if sz and not (in_range(min(mn.Z, mx.Z), sz) and in_range(max(mn.Z, mx.Z), sz)):
                continue
            if g.Volume < float(o.get("solid_vol_min", 0.0)):
                continue
            for f in g.Faces:
                if f.Reference is None:
                    continue
                if isinstance(f, DB.PlanarFace):
                    nz = f.FaceNormal
                    if ncls == "side" and abs(nz.Z) > 0.5:
                        continue
                    if ncls == "x" and abs(nz.X) < 0.9:
                        continue
                    if ncls == "y" and abs(nz.Y) < 0.9:
                        continue
                (x0, x1), (y0, y1), (z0, z1) = face_bbox(f)
                if fz and not (in_range(z0, fz) and in_range(z1, fz)):
                    continue
                if fx and not (in_range(x0, fx) and in_range(x1, fx)):
                    continue
                if fy and not (in_range(y0, fy) and in_range(y1, fy)):
                    continue
                done = False
                for eid in (f.Reference.ElementId, e.Id):
                    try:
                        doc.Paint(eid, f, mat)
                        done = True
                        break
                    except Exception as ex:
                        errs.add(str(ex).split("\n")[0])
                if done:
                    n_ok += 1
                else:
                    n_err += 1
        report.append({"op": "paint", "element": o["element"], "family": family_name(e), "painted": n_ok, "failed": n_err,
                       "errors": list(errs)[:2]})
    status = t.Commit()
    result["report"] = report
    result["warnings"] = doc.GetWarnings().Count
    result["dry_run"] = dry_run
    if dry_run:
        tg.RollBack()
    else:
        tg.Assimilate()
except Exception:
    if tg.HasStarted():
        tg.RollBack()
    raise
