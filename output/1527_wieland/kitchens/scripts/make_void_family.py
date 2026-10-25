# -*- coding: utf-8 -*-
"""Create and load two Generic Model void families used to cut 3/32 in reveals into the in-place cabinets.
Placing them only ever needs a rotation about Z (Revit refuses to rotate level-based instances about a
horizontal axis: "Can't rotate element into this position").

  <name>_V : vertical groove. Cross-section in the XY plane: width along X centred on 0, depth along Y from
             -DEPTH to +PROUD. Extruded along +Z from 0 to "Groove Length". Family +Y must face out of the cabinet.
  <name>_H : horizontal groove. Cross-section in the YZ plane: width along Z centred on 0, depth along Y from
             -DEPTH to +PROUD. Extruded along +X from 0 to "Groove Length". Family +Y must face out, +X along the seam.

"Cut with Voids When Loaded" is on. args: {"dir": "<abs folder>", "name": "CLAUDE_Gap_Void",
 "width_in": 0.09375, "depth_in": 0.75, "proud_in": 0.25}
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

folder = args["dir"]
base = args.get("name", "CLAUDE_Gap_Void")
width = float(args.get("width_in", 0.09375)) / 12.0
depth = float(args.get("depth_in", 0.75)) / 12.0
proud = float(args.get("proud_in", 0.25)) / 12.0
template = r"C:\ProgramData\Autodesk\RVT 2025\Family Templates\English-Imperial\Generic Model.rft"
if not os.path.isfile(template):
    raise IOError("template missing: %s" % template)
if not os.path.isdir(folder):
    os.makedirs(folder)
app = uiapp.Application
hw = width / 2.0


class Opts(DB.IFamilyLoadOptions):
    def OnFamilyFound(self, familyInUse, overwriteParameterValues):
        overwriteParameterValues.Value = True
        return True

    def OnSharedFamilyFound(self, sharedFamily, familyInUse, source, overwriteParameterValues):
        overwriteParameterValues.Value = True
        return True


def build(kind):
    path = os.path.join(folder, "%s_%s_R2025.rfa" % (base, kind))
    fam = app.NewFamilyDocument(template)
    t = DB.Transaction(fam, "void")
    try:
        t.Start()
        fm = fam.FamilyManager
        p = fam.OwnerFamily.LookupParameter("Cut with Voids When Loaded")
        if p is None:
            raise RuntimeError("Cut with Voids When Loaded parameter not found")
        p.Set(1)
        if kind == "V":
            plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisZ, DB.XYZ.Zero)
            pts = [DB.XYZ(-hw, -depth, 0), DB.XYZ(hw, -depth, 0), DB.XYZ(hw, proud, 0), DB.XYZ(-hw, proud, 0)]
        else:
            plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisX, DB.XYZ.Zero)
            pts = [DB.XYZ(0, -depth, -hw), DB.XYZ(0, proud, -hw), DB.XYZ(0, proud, hw), DB.XYZ(0, -depth, hw)]
        sp = DB.SketchPlane.Create(fam, plane)
        arr = DB.CurveArray()
        for i in range(4):
            arr.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
        prof = DB.CurveArrArray()
        prof.Append(arr)
        ext = fam.FamilyCreate.NewExtrusion(False, prof, sp, 1.0)
        gp = fm.AddParameter("Groove Length", DB.GroupTypeId.Geometry, DB.SpecTypeId.Length, True)
        fm.AssociateElementParameterToFamilyParameter(ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM), gp)
        if fm.CurrentType is None:
            fm.NewType("3-32 in reveal")
        fm.Set(gp, 1.0)
        t.Commit()
        so = DB.SaveAsOptions()
        so.OverwriteExistingFile = True
        fam.SaveAs(path, so)
    except Exception:
        import traceback
        log.append("family %s failed: %s" % (kind, traceback.format_exc()))
        try:
            if t.HasStarted() and not t.HasEnded():
                t.RollBack()
        except Exception:
            pass
        fam.Close(False)
        raise
    fam.Close(False)
    t2 = DB.Transaction(doc, "Load %s" % os.path.basename(path))
    t2.Start()
    ok, family = doc.LoadFamily(path, Opts())
    if family is None:
        name = os.path.splitext(os.path.basename(path))[0]
        for f in DB.FilteredElementCollector(doc).OfClass(DB.Family):
            if f.Name == name:
                family = f
                break
    sym = doc.GetElement(list(family.GetFamilySymbolIds())[0])
    if not sym.IsActive:
        sym.Activate()
    t2.Commit()
    cp = family.LookupParameter("Cut with Voids When Loaded")
    return {"kind": kind, "path": path, "size": os.path.getsize(path), "loaded": ok, "family": family.Name,
            "symbol_id": sym.Id.IntegerValue, "cut_flag": cp.AsInteger() if cp else None}


# close stray family documents left open by an earlier failed run, and drop the superseded single family
closed = []
for d in list(app.Documents):
    try:
        title = d.Title
        if d.IsFamilyDocument and title.startswith("Family") and not d.PathName:
            d.Close(False)
            closed.append(title)
    except Exception as ex:
        log.append("stray document skipped: %s" % str(ex).split("\n")[0])
result["closed_stray"] = closed
old = [f for f in DB.FilteredElementCollector(doc).OfClass(DB.Family) if f.Name == base + "_R2025"]
if old:
    names = [f.Name for f in old]
    t0 = DB.Transaction(doc, "Remove superseded void family")
    t0.Start()
    for f in old:
        doc.Delete(f.Id)
    t0.Commit()
    result["removed_old_family"] = names

result["families"] = [build("V"), build("H")]
