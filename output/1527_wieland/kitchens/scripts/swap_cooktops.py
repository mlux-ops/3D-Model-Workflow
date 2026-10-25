# -*- coding: utf-8 -*-
"""Replace the Miele KM 3054-1 SketchUp imports with the accepted KM 3054-1 face-based family.

args: {"rfa": "<abs path>", "targets": [{"import_id": 15295894, "front": "+x"}, ...], "dry_run": true}

For each target: take the import's bounding-box centre, fire a ray straight down from 3 ft above it
(ReferenceIntersector, Casework only) to find the countertop top face, place the family on that face
at the hit point with its width along world Y and its front (local -Y) facing `front`, then delete
the import. One TransactionGroup; dry_run rolls it back.
"""
import os
from Autodesk.Revit import DB
from Autodesk.Revit.DB import Structure

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

rfa = args["rfa"]
targets = args.get("targets", [])
dry_run = bool(args.get("dry_run", True))
if not os.path.isfile(rfa):
    raise IOError("rfa not found: %s" % rfa)

# a 3D view for the reference intersector (any non-template 3D view will do)
view3d = None
for v in DB.FilteredElementCollector(doc).OfClass(DB.View3D):
    if not v.IsTemplate:
        view3d = v
        break
if view3d is None:
    raise RuntimeError("no 3D view for ReferenceIntersector")

tg = DB.TransactionGroup(doc, "KM 3054-1 cooktop swap (Claude 2026-10-25)")
tg.Start()
placed = []
try:
    t = DB.Transaction(doc, "Load KM 3054-1 family")
    t.Start()
    fam_ref = [None]

    class Opts(DB.IFamilyLoadOptions):
        def OnFamilyFound(self, familyInUse, overwriteParameterValues):
            overwriteParameterValues.Value = True
            return True

        def OnSharedFamilyFound(self, sharedFamily, familyInUse, source, overwriteParameterValues):
            overwriteParameterValues.Value = True
            return True

    ok, family = doc.LoadFamily(rfa, Opts())
    if not ok or family is None:
        # already loaded: find it by name
        fname = os.path.splitext(os.path.basename(rfa))[0]
        for f in DB.FilteredElementCollector(doc).OfClass(DB.Family):
            if f.Name == fname:
                family = f
                break
    if family is None:
        raise RuntimeError("family did not load and was not found")
    sym_ids = list(family.GetFamilySymbolIds())
    symbol = doc.GetElement(sym_ids[0])
    if not symbol.IsActive:
        symbol.Activate()
    t.Commit()
    log.append("family %s, %d types, using %s" % (family.Name, len(sym_ids), elem_name(symbol)))

    def top_face_under(x, y, z_top_max):
        """Upward planar casework face containing (x, y) in plan, highest one at or below z_top_max.

        Walks the in-place family geometry with ComputeReferences so the face references are placeable.
        Returns (reference, point_on_face, host_element) or None.
        """
        opts = DB.Options()
        opts.ComputeReferences = True
        opts.DetailLevel = DB.ViewDetailLevel.Fine
        best = None
        for host in DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Casework).WhereElementIsNotElementType():
            hb = bbox(host)
            if hb is None or not (hb.Min.X - 0.1 <= x <= hb.Max.X + 0.1 and hb.Min.Y - 0.1 <= y <= hb.Max.Y + 0.1):
                continue
            if hb.Min.Z > z_top_max + 0.1:
                continue
            geo = host.get_Geometry(opts)
            if geo is None:
                continue
            stack = [g for g in geo]
            while stack:
                g = stack.pop()
                if isinstance(g, DB.GeometryInstance):
                    stack.extend([gg for gg in g.GetInstanceGeometry()])
                    continue
                if not isinstance(g, DB.Solid) or g.Faces.Size == 0:
                    continue
                for f in g.Faces:
                    if not isinstance(f, DB.PlanarFace) or f.FaceNormal.Z < 0.9 or f.Reference is None:
                        continue
                    fz = f.Origin.Z
                    if fz > z_top_max + 0.1:
                        continue
                    res = f.Project(DB.XYZ(x, y, fz))
                    if res is None or res.Distance > 0.01:
                        continue
                    if best is None or fz > best[0]:
                        best = (fz, f.Reference, res.XYZPoint, host)
        return best

    t2 = DB.Transaction(doc, "Place KM 3054-1 cooktops")
    t2.Start()
    for tgt in targets:
        imp = doc.GetElement(DB.ElementId(int(tgt["import_id"])))
        if imp is None:
            placed.append({"import_id": tgt["import_id"], "error": "import not found"})
            continue
        bb = bbox(imp)
        c = centre(bb)
        found = top_face_under(c.X, c.Y, bb.Min.Z + 0.25)
        if found is None:
            placed.append({"import_id": tgt["import_id"], "error": "no upward casework face under the import",
                           "centre": [c.X, c.Y, c.Z], "import_bottom": bb.Min.Z})
            continue
        fz, ref, pt, host = found
        front = tgt.get("front", "+x")
        ref_dir = DB.XYZ(0, 1, 0) if front == "+x" else DB.XYZ(0, -1, 0)
        inst = doc.Create.NewFamilyInstance(ref, pt, ref_dir, symbol)
        doc.Delete(imp.Id)
        placed.append({"import_id": tgt["import_id"], "new_id": inst.Id.IntegerValue, "host": ref.ElementId.IntegerValue,
                       "host_family": family_name(host), "point": [round(pt.X, 3), round(pt.Y, 3), round(pt.Z, 3)],
                       "import_centre": [round(c.X, 3), round(c.Y, 3), round(c.Z, 3)], "front": front})
    t2.Commit()
    doc.Regenerate() if False else None
    for p in placed:
        if "new_id" in p:
            e = doc.GetElement(DB.ElementId(p["new_id"]))
            b = bbox(e)
            if b:
                p["bbox_min"] = [round(b.Min.X, 3), round(b.Min.Y, 3), round(b.Min.Z, 3)]
                p["bbox_max"] = [round(b.Max.X, 3), round(b.Max.Y, 3), round(b.Max.Z, 3)]
    result["placed"] = placed
    result["warnings"] = doc.GetWarnings().Count
    result["dry_run"] = dry_run
    if dry_run:
        tg.RollBack()
        log.append("dry run: rolled back")
    else:
        tg.Assimilate()
        log.append("assimilated")
except Exception:
    if tg.HasStarted():
        tg.RollBack()
    log.append("rolled back after error")
    raise
