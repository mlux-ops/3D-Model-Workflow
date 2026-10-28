# -*- coding: utf-8 -*-
"""Helpers for sheet annotation scripts (IronPython inside Revit, loaded with execfile). No transactions here."""
from Autodesk.Revit import DB

AXIS = {"x": 0, "y": 1, "z": 2}


def _comp(p, axis):
    return (p.X, p.Y, p.Z)[AXIS[axis]]


def _faces_of(elem):
    """Planar faces with references as (face, world_origin, world_normal).

    DirectShape solids are read directly. Family instances are read through their symbol geometry, with the
    instance transform applied to origin and normal: references taken from GetInstanceGeometry() of an in-place
    family with a non-identity transform place dimensions at family-internal coordinates (seen 2026-10-25 on the
    duplex party-wall bench), while symbol-geometry references are resolved by Revit on the instance."""
    opt = DB.Options()
    opt.ComputeReferences = True
    opt.DetailLevel = DB.ViewDetailLevel.Fine
    geo = elem.get_Geometry(opt)
    out = []
    if geo is None:
        return out

    def walk(g, tf):
        for obj in g:
            if isinstance(obj, DB.Solid):
                if obj.Volume > 1e-9:
                    for f in obj.Faces:
                        if isinstance(f, DB.PlanarFace):
                            o = tf.OfPoint(f.Origin) if tf else f.Origin
                            n = tf.OfVector(f.FaceNormal) if tf else f.FaceNormal
                            out.append((f, o, n, tf))
            elif isinstance(obj, DB.GeometryInstance):
                t = obj.Transform
                walk(obj.GetSymbolGeometry(), t if tf is None else tf.Multiply(t))
    walk(geo, None)
    return out


def face_bbox(face, tf=None):
    bb = face.GetBoundingBox()
    pts = []
    for u, v in ((bb.Min.U, bb.Min.V), (bb.Max.U, bb.Min.V), (bb.Min.U, bb.Max.V), (bb.Max.U, bb.Max.V)):
        p = face.Evaluate(DB.UV(u, v))
        pts.append(tf.OfPoint(p) if tf else p)
    mn = DB.XYZ(min(p.X for p in pts), min(p.Y for p in pts), min(p.Z for p in pts))
    mx = DB.XYZ(max(p.X for p in pts), max(p.Y for p in pts), max(p.Z for p in pts))
    return mn, mx


def find_face_ref(doc, elem_id, axis, sign, at, tol=0.02, within=None):
    """Reference of the largest planar face of elem whose (world) normal is +/- axis and which lies at `at`.
    within: optional {"x": [lo, hi], ...} filter on the world face bbox (any overlap)."""
    elem = doc.GetElement(DB.ElementId(int(elem_id)))
    if elem is None:
        raise ValueError("element %s not found" % elem_id)
    best = None
    best_area = -1.0
    for f, o, n, tf in _faces_of(elem):
        if abs(_comp(n, axis) - sign) > 0.01:
            continue
        if abs(_comp(o, axis) - at) > tol:
            continue
        if within:
            mn, mx = face_bbox(f, tf)
            ok = True
            for ax, (lo, hi) in within.items():
                if _comp(mx, ax) < lo or _comp(mn, ax) > hi:
                    ok = False
            if not ok:
                continue
        if f.Area > best_area and f.Reference is not None:
            best = f
            best_area = f.Area
    if best is None:
        raise ValueError("no face on %s with normal %s%s at %.3f" % (elem_id, "+" if sign > 0 else "-", axis, at))
    return best.Reference


def floor_top_ref(doc, x, y, z, tol=0.6):
    """Reference of the top face of the floor under (x, y) whose top is within tol of z.
    Used where a Level reference does not draw (its datum extent does not reach the view)."""
    pt = DB.XYZ(x, y, z)
    for fl in DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Floors).WhereElementIsNotElementType():
        bb = fl.get_BoundingBox(None)
        if bb is None or not (bb.Min.X - 0.1 <= x <= bb.Max.X + 0.1 and bb.Min.Y - 0.1 <= y <= bb.Max.Y + 0.1):
            continue
        if abs(bb.Max.Z - z) > tol:
            continue
        for r in DB.HostObjectUtils.GetTopFaces(fl):
            face = fl.GetGeometryObjectFromReference(r)
            try:
                res = face.Project(pt)
            except Exception:
                res = None
            if res is not None and res.Distance < tol:
                return r
    raise ValueError("no floor top face at (%.2f, %.2f, %.2f)" % (x, y, z))


def level_ref(doc, name):
    for lv in DB.FilteredElementCollector(doc).OfClass(DB.Level):
        if lv.Name == name:
            return DB.Reference(lv)
    raise ValueError("level %s not found" % name)


def project_to_view_plane(view, p):
    """Project a model point onto the view's plane (through the crop transform origin)."""
    o = view.CropBox.Transform.Origin
    d = view.ViewDirection
    return p - d.Multiply((p - o).DotProduct(d))


def xyz(a):
    return DB.XYZ(float(a[0]), float(a[1]), float(a[2]))


def type_id_by_name(doc, cls, name):
    for t in DB.FilteredElementCollector(doc).OfClass(cls):
        if DB.Element.Name.GetValue(t) == name:
            return t.Id
    raise ValueError("%s '%s' not found" % (cls.__name__, name))


def make_dimension(doc, view, p1, p2, refs, dim_type_id):
    ra = DB.ReferenceArray()
    for r in refs:
        ra.Append(r)
    a = project_to_view_plane(view, p1)
    b = project_to_view_plane(view, p2)
    line = DB.Line.CreateBound(a, b)
    return doc.Create.NewDimension(view, line, ra, doc.GetElement(dim_type_id))


def make_text(doc, view, pos, text, type_id, leader_end=None, align="Left"):
    opts = DB.TextNoteOptions(type_id)
    opts.HorizontalAlignment = getattr(DB.HorizontalTextAlignment, align)
    p = project_to_view_plane(view, pos)
    note = DB.TextNote.Create(doc, view.Id, p, text, opts)
    if leader_end is not None:
        e = project_to_view_plane(view, leader_end)
        side = (e - p).DotProduct(view.RightDirection)
        kind = DB.TextNoteLeaderTypes.TNLT_STRAIGHT_R if side > 0 else DB.TextNoteLeaderTypes.TNLT_STRAIGHT_L
        ldr = note.AddLeader(kind)
        ldr.End = e
    return note


def place_symbol(doc, view, symbol_id, pos, params=None):
    sym = doc.GetElement(DB.ElementId(int(symbol_id)))
    if not sym.IsActive:
        sym.Activate()
    p = project_to_view_plane(view, pos)
    inst = doc.Create.NewFamilyInstance(p, sym, view)
    for k, v in (params or {}).items():
        prm = inst.LookupParameter(k)
        if prm is not None and not prm.IsReadOnly:
            prm.Set(v)
    return inst
