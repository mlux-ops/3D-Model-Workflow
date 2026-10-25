# -*- coding: utf-8 -*-
"""Add the north-triplex two-material upper layout to other upper cabinets: a fluted Cabinet Wood Veneer band
over the top part of each upper run (new DirectShape geometry, grooved like 101B), flat Cabinet Light Wood doors
below (existing faces painted where they have no material).

args: {
  "dry_run": true,
  "veneer_material": 17584005, "light_material": 15834246,
  "bands": [
    {"name": "401B cooktop wall", "plane": "x", "at": -552.01, "normal": 1, "u": [181.42, 191.41], "z": [45.65, 47.8]},
    {"name": "401B sink wall upper", "plane": "y", "at": 194.98, "normal": -1, "u": [-544.47, -542.26], "z": [46.4, 47.47]}
  ],
  "paint": [ {"element": 15414256, "z": [45.6, 47.5], "material": 15834246} ]
}
Band geometry: a 1/2 in backing plate on the face plus 1/2 in x 1/2 in ribs at 1 in pitch, one extruded solid,
category Casework, material veneer, Mark "CLAUDE fluted band <name>". `plane` is the axis normal to the cabinet
front; `u` is the extent along the other horizontal axis; `normal` is +1/-1 along `plane` toward the room.
"""
import os
from Autodesk.Revit import DB
from System.Collections.Generic import List

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

dry_run = bool(args.get("dry_run", True))
veneer = DB.ElementId(int(args.get("veneer_material", 17584005)))
light = DB.ElementId(int(args.get("light_material", 15834246)))
bands = args.get("bands", [])
paints = args.get("paint", [])
PLATE = 0.5 / 12.0
RIB = 0.5 / 12.0
PITCH = 1.0 / 12.0
MARGIN = 0.02


def comb_loop(plane, at, normal, u0, u1):
    """Closed polyline in plan: plate from `at` to at+normal*PLATE across [u0,u1], ribs out to at+normal*(PLATE+RIB)."""
    pts = []
    base = at
    top = at + normal * PLATE
    rib_top = at + normal * (PLATE + RIB)
    u = u0 + MARGIN
    u_end = u1 - MARGIN

    def P(uu, vv):
        return DB.XYZ(vv, uu, 0) if plane == "x" else DB.XYZ(uu, vv, 0)

    pts.append(P(u, base))
    pts.append(P(u, top))
    # ribs along u
    uu = u
    while uu + RIB <= u_end + 1e-9:
        pts.append(P(uu, rib_top))
        pts.append(P(uu + RIB, rib_top))
        pts.append(P(uu + RIB, top))
        uu += PITCH
        if uu < u_end:
            pts.append(P(uu, top))
    pts.append(P(u_end, top))
    pts.append(P(u_end, base))
    # drop consecutive duplicates
    clean = [pts[0]]
    for p in pts[1:]:
        if p.DistanceTo(clean[-1]) > 1e-6:
            clean.append(p)
    if clean[0].DistanceTo(clean[-1]) < 1e-6:
        clean.pop()
    loop = DB.CurveLoop()
    for i in range(len(clean)):
        a, b = clean[i], clean[(i + 1) % len(clean)]
        loop.Append(DB.Line.CreateBound(a, b))
    return loop, len(clean)


created = []
painted = []
tg = DB.TransactionGroup(doc, "Fluted upper bands (Claude 2026-10-25)")
tg.Start()
try:
    t = DB.Transaction(doc, "Fluted upper bands")
    t.Start()
    cat_id = DB.ElementId(DB.BuiltInCategory.OST_Casework)
    for b in bands:
        plane, at, normal = b["plane"], float(b["at"]), float(b["normal"])
        u0, u1 = [float(v) for v in b["u"]]
        z0, z1 = [float(v) for v in b["z"]]
        loop, npts = comb_loop(plane, at, normal, u0, u1)
        loops = List[DB.CurveLoop]()
        loops.Add(loop)
        so = DB.SolidOptions(DB.ElementId.InvalidElementId, veneer)
        solid = DB.GeometryCreationUtilities.CreateExtrusionGeometry(loops, DB.XYZ.BasisZ, z1 - z0, so)
        # move solid up to z0 (profile was drawn at z = 0)
        solid = DB.SolidUtils.CreateTransformed(solid, DB.Transform.CreateTranslation(DB.XYZ(0, 0, z0)))
        ds = DB.DirectShape.CreateElement(doc, cat_id)
        ds.ApplicationId = "Claude-kitchens"
        ds.ApplicationDataId = b["name"]
        ds.SetShape(List[DB.GeometryObject]([solid]))
        ds.Name = "CLAUDE fluted band - %s" % b["name"]
        try:
            ds.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK).Set("CLAUDE fluted band %s" % b["name"])
        except Exception:
            pass
        bb = ds.get_BoundingBox(None)
        created.append({"name": b["name"], "id": ds.Id.IntegerValue, "profile_points": npts, "volume": round(solid.Volume, 3),
                        "bbox": [[round(bb.Min.X, 2), round(bb.Min.Y, 2), round(bb.Min.Z, 2)], [round(bb.Max.X, 2), round(bb.Max.Y, 2), round(bb.Max.Z, 2)]] if bb else None})

    opts = DB.Options()
    opts.ComputeReferences = True
    opts.DetailLevel = DB.ViewDetailLevel.Fine
    for p in paints:
        e = doc.GetElement(DB.ElementId(int(p["element"])))
        z0, z1 = [float(v) for v in p["z"]]
        mat = DB.ElementId(int(p.get("material", light.IntegerValue)))
        n = 0
        # Paint needs references from the symbol geometry; instance-geometry faces raise "face cannot be painted".
        stack = []
        for g in e.get_Geometry(opts):
            if isinstance(g, DB.GeometryInstance):
                tf = g.Transform
                for gg in g.GetSymbolGeometry():
                    stack.append((gg, tf))
            else:
                stack.append((g, DB.Transform.Identity))
        while stack:
            g, tf = stack.pop()
            if not isinstance(g, DB.Solid) or g.Volume < 1e-6:
                continue
            sb = g.GetBoundingBox()
            mn, mx = tf.OfPoint(sb.Transform.OfPoint(sb.Min)), tf.OfPoint(sb.Transform.OfPoint(sb.Max))
            if min(mn.Z, mx.Z) < z0 - 0.05 or max(mn.Z, mx.Z) > z1 + 0.05:
                continue
            for f in g.Faces:
                if f.Reference is None:
                    continue
                try:
                    doc.Paint(e.Id, f, mat)
                    n += 1
                except Exception as ex:
                    painted.append({"element": p["element"], "error": str(ex)})
        painted.append({"element": p["element"], "faces_painted": n})
    status = t.Commit()
    log.append("commit %s" % status)
    result.update({"dry_run": dry_run, "created": created, "painted": painted, "warnings": doc.GetWarnings().Count})
    if dry_run:
        tg.RollBack()
        log.append("dry run: rolled back")
    else:
        tg.Assimilate()
except Exception:
    if tg.HasStarted():
        tg.RollBack()
    log.append("rolled back after error")
    raise
