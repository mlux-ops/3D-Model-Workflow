# -*- coding: utf-8 -*-
"""Place the two oven-column Gola L channels in 401A as the mirror of the 401B copies (MirrorElements left the
face-hosted copies on the 401B face). Line-based placement on the 4TH FLOOR level with the profile-bottom offset;
each channel is checked against the expected mirrored bbox and re-placed with the reversed line if the profile
lands on the wrong side of the panel plane. Rolled back on dry run.

args: {"dry_run": true, "delete_ids": [..bad 401A copies..], "source_ids": [..401B channel ids..],
       "mirror_x": -532.7004, "level": "4TH FLOOR", "tol": 0.03}
"""
from Autodesk.Revit import DB
from Autodesk.Revit.DB import Structure

dry = bool(args.get("dry_run", True))
mx = float(args["mirror_x"])
tol = float(args.get("tol", 0.03))


def v3(p):
    return [round(p.X, 3), round(p.Y, 3), round(p.Z, 3)]


def mirror_pt(p):
    return DB.XYZ(2 * mx - p.X, p.Y, p.Z)


level = None
for lv in DB.FilteredElementCollector(doc).OfClass(DB.Level):
    if lv.Name == args.get("level", "4TH FLOOR"):
        level = lv
if level is None:
    raise RuntimeError("level not found")

t = DB.Transaction(doc, "Duplex 401A oven-column Gola channels (Claude 2026-10-25)")
t.Start()
report = []
try:
    for eid in args.get("delete_ids", []):
        e = doc.GetElement(DB.ElementId(int(eid)))
        if e is not None:
            doc.Delete(e.Id)
    for sid in args["source_ids"]:
        src = doc.GetElement(DB.ElementId(int(sid)))
        bb = src.get_BoundingBox(None)
        want_min = DB.XYZ(2 * mx - bb.Max.X, bb.Min.Y, bb.Min.Z)
        want_max = DB.XYZ(2 * mx - bb.Min.X, bb.Max.Y, bb.Max.Z)
        crv = src.Location.Curve
        a, b = mirror_pt(crv.GetEndPoint(0)), mirror_pt(crv.GetEndPoint(1))
        off = src.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
        off_val = off.AsDouble() if off is not None and off.HasValue else 0.0
        bottom = bb.Min.Z - level.Elevation      # profile bottom above the level
        placed = None
        tries = []
        for p0, p1 in ((a, b), (b, a)):
            line = DB.Line.CreateBound(DB.XYZ(p0.X, p0.Y, level.Elevation), DB.XYZ(p1.X, p1.Y, level.Elevation))
            inst = doc.Create.NewFamilyInstance(line, src.Symbol, level, Structure.StructuralType.NonStructural)
            doc.Regenerate()
            p = inst.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
            if p is not None and not p.IsReadOnly:
                # match the source's bottom height: offset = bottom + (source offset - source bottom above its own base)
                p.Set(bottom)
                doc.Regenerate()
            ib = inst.get_BoundingBox(None)
            dx = max(abs(ib.Min.X - want_min.X), abs(ib.Max.X - want_max.X))
            dz = max(abs(ib.Min.Z - want_min.Z), abs(ib.Max.Z - want_max.Z))
            tries.append({"dir": v3(p1 - p0), "got": [v3(ib.Min), v3(ib.Max)], "dx": round(dx, 3), "dz": round(dz, 3)})
            if dx <= tol and dz <= tol:
                placed = inst
                break
            doc.Delete(inst.Id)
        report.append({"source": int(sid), "want": [v3(want_min), v3(want_max)], "placed": placed.Id.IntegerValue if placed else None,
                       "tries": tries})
    result["report"] = report
    if dry or any(r["placed"] is None for r in report):
        t.RollBack()
        result["status"] = "DRY RUN - rolled back" if dry else "ROLLED BACK - a channel did not match"
    else:
        t.Commit()
        result["status"] = "committed"
except Exception:
    t.RollBack()
    raise
