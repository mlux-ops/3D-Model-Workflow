# -*- coding: utf-8 -*-
"""Helpers for building parametric Casework families in a new family document (IronPython, inside Revit).

Convention: built from Generic Model.rft with the category set to Casework (Casework.rft's Width / Depth / Height
are built-in type parameters that cannot be made instance). Origin at the back-left-bottom corner: "Left" is the
template's "Center (Left/Right)" plane (X 0), "Right" is at X +Width, "Back" is "Center (Front/Back)" (Y 0),
"Front" at Y -Depth, Z up from the reference level. Width, Depth and Height are instance parameters. Plan positions are locked by aligning extrusion faces to reference planes
in the "Ref. Level" plan; Z extents by associating the extrusion's start / end to length parameters.
"""
import math
import os
from Autodesk.Revit import DB

GENERIC_RFT = r"C:\ProgramData\Autodesk\RVT 2025\Family Templates\English-Imperial\Generic Model.rft"
IN = 1.0 / 12.0


class Fam(object):
    def __init__(self, app, template=GENERIC_RFT):
        self.doc = app.NewFamilyDocument(template)
        self.fm = self.doc.FamilyManager
        self.plan = None
        for v in DB.FilteredElementCollector(self.doc).OfClass(DB.ViewPlan).ToElements():
            if v.ViewType == DB.ViewType.FloorPlan:
                self.plan = v
        self.planes = {}
        for rp in DB.FilteredElementCollector(self.doc).OfClass(DB.ReferencePlane).ToElements():
            self.planes[rp.Name] = rp
        self.level_plane = None
        self.params = {}
        for p in self.fm.Parameters:
            self.params[p.Definition.Name] = p
        self.solids = []

    def setup(self, width_in, depth_in, height_in, plan_params=True):
        """Inside a transaction: Casework category, Overall Width / Depth / Height instance parameters (Width / Depth / Height are taken by Casework built-ins), the outline planes."""
        self.doc.OwnerFamily.FamilyCategory = self.doc.Settings.Categories.get_Item(DB.BuiltInCategory.OST_Casework)
        if self.fm.CurrentType is None:
            # Generic Model.rft has no type; Set() needs one
            self.fm.NewType("Standard")
        self.planes["Left"] = self.planes["Center (Left/Right)"]
        self.planes["Back"] = self.planes["Center (Front/Back)"]
        self.length("Overall Height", height_in)
        self.plane_x("Right", width_in * IN)
        self.plane_y("Front", -depth_in * IN)
        if plan_params:
            self.length("Overall Width", width_in)
            self.length("Overall Depth", depth_in)
            self.doc.Regenerate()
            self.label("Left", "Right", "Overall Width")
            self.label("Back", "Front", "Overall Depth")

    def ensure_level_plane(self):
        """A sketch plane on the reference level (Z 0), created inside the caller's transaction."""
        if self.level_plane is None:
            self.level_plane = DB.SketchPlane.Create(self.doc, DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisZ, DB.XYZ.Zero))
        return self.level_plane

    # ---- parameters
    def instance(self, name):
        p = self.params[name]
        if not p.IsInstance:
            self.fm.MakeInstance(p)
        return p

    def length(self, name, value_in=None, formula=None, group=DB.GroupTypeId.Geometry):
        p = self.params.get(name)
        if p is None:
            p = self.fm.AddParameter(name, group, DB.SpecTypeId.Length, True)
            self.params[name] = p
        if formula is not None:
            self.fm.SetFormula(p, formula)
        elif value_in is not None:
            self.fm.Set(p, value_in * IN)
        return p

    def yesno(self, name, value, formula=None):
        p = self.params.get(name)
        if p is None:
            p = self.fm.AddParameter(name, DB.GroupTypeId.Graphics, DB.SpecTypeId.Boolean.YesNo, True)
            self.params[name] = p
        if formula is not None:
            self.fm.SetFormula(p, formula)
        else:
            self.fm.Set(p, 1 if value else 0)
        return p

    def material(self, name):
        p = self.params.get(name)
        if p is None:
            p = self.fm.AddParameter(name, DB.GroupTypeId.Materials, DB.SpecTypeId.Reference.Material, True)
            self.params[name] = p
        return p

    def text(self, name, value, instance=False):
        p = self.params.get(name)
        if p is None:
            p = self.fm.AddParameter(name, DB.GroupTypeId.IdentityData, DB.SpecTypeId.String.Text, instance)
            self.params[name] = p
        self.fm.Set(p, value)
        return p

    # ---- reference planes, positioned and labelled relative to an existing plane
    def plane_x(self, name, x):
        rp = self.doc.FamilyCreate.NewReferencePlane(DB.XYZ(x, 3.0, 0), DB.XYZ(x, -6.0, 0), DB.XYZ.BasisZ, self.plan)
        rp.Name = name
        self.planes[name] = rp
        return rp

    def plane_y(self, name, y):
        rp = self.doc.FamilyCreate.NewReferencePlane(DB.XYZ(-6.0, y, 0), DB.XYZ(6.0, y, 0), DB.XYZ.BasisZ, self.plan)
        rp.Name = name
        self.planes[name] = rp
        return rp

    def label(self, a, b, param, offset=0.0):
        """Labelled dimension between two parallel planes (names) in the plan."""
        pa, pb = self.planes[a], self.planes[b]
        ra = DB.ReferenceArray()
        ra.Append(pa.GetReference())
        ra.Append(pb.GetReference())
        n = pa.Normal
        oa = pa.GetPlane().Origin
        ob = pb.GetPlane().Origin
        if abs(n.X) > 0.5:
            y = -4.0 - offset
            line = DB.Line.CreateBound(DB.XYZ(oa.X, y, 0), DB.XYZ(ob.X, y, 0))
        else:
            x = 4.5 + offset
            line = DB.Line.CreateBound(DB.XYZ(x, oa.Y, 0), DB.XYZ(x, ob.Y, 0))
        d = self.doc.FamilyCreate.NewDimension(self.plan, line, ra)
        d.FamilyLabel = self.params[param]
        return d

    def value(self, name):
        self.doc.Regenerate()
        p = self.params[name]
        if p.StorageType == DB.StorageType.Integer:
            return self.fm.CurrentType.AsInteger(p)
        return self.fm.CurrentType.AsDouble(p)

    def offset_plane(self, name, base, param, sign, dim_offset=0.0):
        """New plane at base + sign * value(param), with a labelled dimension from base."""
        self.doc.Regenerate()
        v = self.pos(base) + sign * self.value(param)
        if abs(self.planes[base].Normal.X) > 0.5:
            self.plane_x(name, v)
        else:
            self.plane_y(name, v)
        self.doc.Regenerate()
        self.label(base, name, param, dim_offset)
        return self.planes[name]

    def pos(self, name):
        rp = self.planes[name]
        o = rp.GetPlane().Origin
        return o.X if abs(rp.Normal.X) > 0.5 else o.Y

    # ---- a box between four plan planes and two Z parameters
    def box(self, left, right, front, back, z0, z1, mat=None, visible=None, void=False, label=None):
        """z0 / z1: parameter names, or numbers in inches (fixed)."""
        self.doc.Regenerate()
        sp = self.ensure_level_plane()
        xl, xr, yf, yb = self.pos(left), self.pos(right), self.pos(front), self.pos(back)
        pts = [DB.XYZ(xl, yf, 0), DB.XYZ(xr, yf, 0), DB.XYZ(xr, yb, 0), DB.XYZ(xl, yb, 0)]
        ca = DB.CurveArray()
        for i in range(4):
            ca.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
        prof = DB.CurveArrArray()
        prof.Append(ca)

        def zval(z):
            if isinstance(z, str):
                return self.fm.CurrentType.AsDouble(self.params[z])
            return z * IN
        za, zb = zval(z0), zval(z1)
        zb = max(zb, za + 0.01)
        ext = self.doc.FamilyCreate.NewExtrusion(not void, prof, sp, zb)
        ext.EndOffset = zb
        ext.StartOffset = za
        for which, z in ((DB.BuiltInParameter.EXTRUSION_START_PARAM, z0), (DB.BuiltInParameter.EXTRUSION_END_PARAM, z1)):
            if isinstance(z, str):
                self.fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(which), self.params[z])
        if mat is not None and not void:
            self.fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(DB.BuiltInParameter.MATERIAL_ID_PARAM), self.params[mat])
        if visible is not None:
            self.fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM), self.params[visible])
        self.doc.Regenerate()
        opts = DB.Options()
        opts.ComputeReferences = True
        opts.IncludeNonVisibleObjects = True
        want = {left: (DB.XYZ(-1, 0, 0), xl), right: (DB.XYZ(1, 0, 0), xr), front: (DB.XYZ(0, -1, 0), yf), back: (DB.XYZ(0, 1, 0), yb)}
        done = []
        if void:
            # a void has no geometry to read faces from: align its sketch profile lines instead
            for arr in ext.Sketch.Profile:
                for c in arr:
                    p0, p1 = c.GetEndPoint(0), c.GetEndPoint(1)
                    if abs(p0.X - p1.X) < 1e-6:
                        cands = [(left, xl), (right, xr)]
                        c_val = p0.X
                    else:
                        cands = [(front, yf), (back, yb)]
                        c_val = p0.Y
                    for pname, val in cands:
                        if pname not in done and abs(c_val - val) < 1e-4:
                            self.doc.FamilyCreate.NewAlignment(self.plan, self.planes[pname].GetReference(), c.Reference)
                            done.append(pname)
        for g in ([] if void else ext.get_Geometry(opts)):
            if not isinstance(g, DB.Solid):
                continue
            for f in g.Faces:
                if not isinstance(f, DB.PlanarFace):
                    continue
                for pname, (nrm, val) in want.items():
                    if pname in done:
                        continue
                    if f.FaceNormal.IsAlmostEqualTo(nrm):
                        c = f.Origin.X if abs(nrm.X) > 0.5 else f.Origin.Y
                        if abs(c - val) < 1e-4:
                            self.doc.FamilyCreate.NewAlignment(self.plan, self.planes[pname].GetReference(), f.Reference)
                            done.append(pname)
        if len(done) != 4:
            raise RuntimeError("box %s: aligned %s of 4 faces" % (label, done))
        if label:
            self.solids.append((label, ext))
        return ext

    def box_xy(self, x0, x1, y0, y1, z0, z1, mat=None, visible=None):
        """Box at fixed plan coordinates (inches), Z as in box(); no plane alignment."""
        sp = self.ensure_level_plane()
        pts = [DB.XYZ(x0 * IN, y0 * IN, 0), DB.XYZ(x1 * IN, y0 * IN, 0), DB.XYZ(x1 * IN, y1 * IN, 0), DB.XYZ(x0 * IN, y1 * IN, 0)]
        ca = DB.CurveArray()
        for i in range(4):
            ca.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
        prof = DB.CurveArrArray()
        prof.Append(ca)
        za = self.value(z0) if isinstance(z0, str) else z0 * IN
        zb = self.value(z1) if isinstance(z1, str) else z1 * IN
        ext = self.doc.FamilyCreate.NewExtrusion(True, prof, sp, zb)
        ext.EndOffset = zb
        ext.StartOffset = za
        for which, z in ((DB.BuiltInParameter.EXTRUSION_START_PARAM, z0), (DB.BuiltInParameter.EXTRUSION_END_PARAM, z1)):
            if isinstance(z, str):
                self.fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(which), self.params[z])
        if mat is not None:
            self.fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(DB.BuiltInParameter.MATERIAL_ID_PARAM), self.params[mat])
        if visible is not None:
            self.fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM), self.params[visible])
        return ext

    def flex(self, values_in):
        """Set length parameters (inches), regenerate and return the bounding box (inches) of every labelled solid."""
        for k, v in values_in.items():
            if isinstance(v, bool):
                self.fm.Set(self.params[k], 1 if v else 0)
            else:
                self.fm.Set(self.params[k], v * IN)
        self.doc.Regenerate()
        out = {}
        for name, ext in self.solids:
            bb = ext.get_BoundingBox(None)
            if bb is None:
                out[name] = None
                continue
            vis = ext.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM).AsInteger()
            out[name] = [round(c / IN, 3) for c in (bb.Min.X, bb.Min.Y, bb.Min.Z, bb.Max.X, bb.Max.Y, bb.Max.Z)] + ([] if vis else ["hidden"])
        return out

    def save(self, path):
        so = DB.SaveAsOptions()
        so.OverwriteExistingFile = True
        so.MaximumBackups = 1
        self.doc.SaveAs(path, so)


# ---- project side: load and place the families
class _LoadOpts(DB.IFamilyLoadOptions):
    def OnFamilyFound(self, familyInUse, overwriteParameterValues):
        overwriteParameterValues.Value = False
        return True

    def OnSharedFamilyFound(self, sharedFamily, familyInUse, source, overwriteParameterValues):
        overwriteParameterValues.Value = False
        return True


def load_family(doc, path):
    """Load (or reload) an RFA in its own transaction (LoadFamily returned False with none open); returns the Family."""
    name = os.path.splitext(os.path.basename(path))[0]
    if not os.path.isfile(path):
        raise IOError("family file missing: %s" % path)
    tl = DB.Transaction(doc, "Load %s" % name)
    tl.Start()
    ok = doc.LoadFamily(path, _LoadOpts())
    tl.Commit()
    for f in DB.FilteredElementCollector(doc).OfClass(DB.Family).ToElements():
        if f.Name == name:
            return f
    raise RuntimeError("family %s not found after load (LoadFamily returned %s, modifiable %s)" % (name, ok, doc.IsModifiable))


def level_below(doc, z):
    best = None
    for lv in DB.FilteredElementCollector(doc).OfClass(DB.Level).ToElements():
        if lv.Elevation <= z + 1e-4 and (best is None or lv.Elevation > best.Elevation):
            best = lv
    return best


def place_box(doc, sym, bmin, bmax, front, params=None, level=None):
    """Place a back-left-bottom-origin family so its Overall Width / Depth / Height fill the world box
    bmin..bmax (ft), with its front (local -Y) facing the world direction front = (nx, ny), axis-aligned.
    params: {name: value} in feet for lengths, ElementId for materials, str for text."""
    nx, ny = front
    theta = math.atan2(nx, -ny)
    ex = (round(math.cos(theta)), round(math.sin(theta)))
    origin = [0.0, 0.0]
    for a in (0, 1):
        if abs(ex[a]) > 0.5:
            origin[a] = bmin[a] if ex[a] > 0 else bmax[a]
        else:
            n = (nx, ny)[a]
            origin[a] = bmin[a] if n > 0 else bmax[a]
    width = abs(bmax[0] - bmin[0]) if abs(ex[0]) > 0.5 else abs(bmax[1] - bmin[1])
    depth = abs(bmax[1] - bmin[1]) if abs(ex[0]) > 0.5 else abs(bmax[0] - bmin[0])
    height = bmax[2] - bmin[2]
    lv = level or level_below(doc, bmin[2])
    if not sym.IsActive:
        sym.Activate()
    pt = DB.XYZ(origin[0], origin[1], lv.Elevation)
    inst = doc.Create.NewFamilyInstance(pt, sym, lv, DB.Structure.StructuralType.NonStructural)
    if abs(theta) > 1e-9:
        DB.ElementTransformUtils.RotateElement(doc, inst.Id, DB.Line.CreateBound(pt, pt + DB.XYZ.BasisZ), theta)
    inst.get_Parameter(DB.BuiltInParameter.INSTANCE_ELEVATION_PARAM).Set(bmin[2] - lv.Elevation)
    vals = {"Overall Width": width, "Overall Depth": depth, "Overall Height": height}
    vals.update(params or {})
    for k, v in vals.items():
        p = inst.LookupParameter(k)
        if p is None and k in ("Overall Width", "Overall Depth"):
            continue          # fixed-plan family (CLAUDE_Fluted_End): the type carries the plan size
        if p is None:
            raise RuntimeError("parameter %s missing on %s" % (k, sym.Family.Name))
        p.Set(v)
    return inst


def solid_bbox(inst):
    """World extents of the instance's visible solids (get_BoundingBox kept the plan extent of a hidden carcass)."""
    lo, hi = [1e9] * 3, [-1e9] * 3
    for g in inst.get_Geometry(DB.Options()):
        if not isinstance(g, DB.GeometryInstance):
            continue
        for s in g.GetInstanceGeometry():
            if not isinstance(s, DB.Solid) or s.Volume <= 0:
                continue
            for e in s.Edges:
                for p in e.Tessellate():
                    for k, c in enumerate((p.X, p.Y, p.Z)):
                        lo[k] = min(lo[k], c)
                        hi[k] = max(hi[k], c)
    return lo + hi


def bbox_dev(doc, inst, bmin, bmax):
    doc.Regenerate()
    got = solid_bbox(inst)
    want = list(bmin) + list(bmax)
    return max(abs(a - b) for a, b in zip(got, want)), [round(c, 4) for c in got]
