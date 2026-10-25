# -*- coding: utf-8 -*-
"""Place the Richelieu Gola channels on a refined island (line-based family: NewFamilyInstance(Line, symbol, level)).
args: {"dry_run": true, "origin": [x,y,z], "v_sign": 1, "length": 102.5, "end_panel": 4.0, "body_h": 33.7, "grip": 1.25,
       "family_L": "Richelieu_Gola_L_Channel_Horizontal_2025", "level_z": 6.6667, "group_id": 18206823,
       "l_channels": [{"u0": 16.05, "u1": 42.4, "z": 12.5}]}
The L channel runs along the front top edge over the cabinet run; one more L sits in each grip-high gap between
drawer fronts ("z" is the gap bottom). The instances are added to the island group when group_id is given.
"""
import os
from Autodesk.Revit import DB
from Autodesk.Revit.DB import Structure
from System.Collections.Generic import List

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

IN = 1.0 / 12.0
dry_run = bool(args.get("dry_run", True))
ox, oy, oz = [float(v) for v in args["origin"]]
VS = float(args.get("v_sign", 1))
L = float(args["length"]); BODY_H = float(args.get("body_h", 33.7)); GRIP = float(args.get("grip", 1.25))
RUN0, RUN1 = [float(v) for v in args.get("run", [4.0, L - 4.0])]


def W(u, v, z):
    return DB.XYZ(ox + VS * v * IN, oy + u * IN, oz + z * IN)


def symbol_named(name):
    for f in DB.FilteredElementCollector(doc).OfClass(DB.Family):
        if f.Name == name:
            s = doc.GetElement(list(f.GetFamilySymbolIds())[0])
            if not s.IsActive:
                s.Activate()
            return s, f.FamilyPlacementType
    return None, None


level = None
for lv in DB.FilteredElementCollector(doc).OfClass(DB.Level):
    if abs(lv.ProjectElevation - float(args.get("level_z", oz))) < 0.01:
        level = lv
placed = []
notes = []
t = DB.Transaction(doc, "Island Gola channels")
t.Start()
try:
    symL, ptype = symbol_named(args.get("family_L", "Richelieu_Gola_L_Channel_Horizontal_2025"))
    notes.append("L placement type: %s" % ptype)
    zc = BODY_H - GRIP / 2.0
    # measured 2026-10-25: a line drawn along +u (world +Y) puts the profile on the -v side of the line, i.e. proud of
    # the fronts. The line runs -u on a v_sign +1 island (and +u on the mirrored one) so the channel sits behind the
    # front plane, inside the grip band.
    a, b = W(RUN0, 0.0, zc), W(RUN1, 0.0, zc)
    if VS > 0:
        a, b = b, a
    def lift(inst, z_in):
        """Curve-based instances land on the level; raise them to the seam height through the offset parameter,
        falling back to a move."""
        for bip in (DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM, DB.BuiltInParameter.INSTANCE_ELEVATION_PARAM):
            p = inst.get_Parameter(bip)
            if p is not None and not p.IsReadOnly:
                p.Set(z_in * IN)
                return "param"
        doc.Regenerate()
        bb = inst.get_BoundingBox(None)
        if bb is not None:
            DB.ElementTransformUtils.MoveElement(doc, inst.Id, DB.XYZ(0, 0, oz + z_in * IN - bb.Min.Z))
            return "moved"
        return "none"

    try:
        inst = doc.Create.NewFamilyInstance(DB.Line.CreateBound(a, b), symL, level, Structure.StructuralType.NonStructural)
        notes.append("L lift: %s" % lift(inst, BODY_H - GRIP + 0.05))  # lift value = bottom of the 1.06 in profile
        placed.append(("gola_L", inst.Id.IntegerValue))
    except Exception as ex:
        notes.append("gola_L: %s" % str(ex).split("\n")[0])
    for c in args.get("l_channels", []):
        a, b = W(c["u0"], 0.0, c["z"]), W(c["u1"], 0.0, c["z"])
        if VS > 0:
            a, b = b, a
        try:
            inst = doc.Create.NewFamilyInstance(DB.Line.CreateBound(a, b), symL, level, Structure.StructuralType.NonStructural)
            lift(inst, c["z"] + 0.05)
            placed.append(("gola_L_drawer", inst.Id.IntegerValue))
        except Exception as ex:
            notes.append("gola_L_drawer: %s" % str(ex).split("\n")[0])
    symC, ptypeC = symbol_named(args.get("family_C", "Richelieu_Gola_C_Channel_Horizontal_2025"))
    for c in args.get("c_channels", []):
        a, b = W(c["u0"], 0.0, c["z"]), W(c["u1"], 0.0, c["z"])
        if VS < 0:
            a, b = b, a
        try:
            inst = doc.Create.NewFamilyInstance(DB.Line.CreateBound(a, b), symC, level, Structure.StructuralType.NonStructural)
            placed.append(("gola_C", inst.Id.IntegerValue))
        except Exception as ex:
            notes.append("gola_C: %s" % str(ex).split("\n")[0])
    gid = args.get("group_id")
    if gid and placed:
        try:
            grp = doc.GetElement(DB.ElementId(int(gid)))
            ids = List[DB.ElementId]([DB.ElementId(i) for _, i in placed])
            grp.AddMembers(ids) if hasattr(grp, "AddMembers") else notes.append("group has no AddMembers; left ungrouped")
        except Exception as ex:
            notes.append("group add: %s" % str(ex).split("\n")[0])
    if dry_run:
        t.RollBack()
    else:
        t.Commit()
except Exception:
    t.RollBack()
    raise
result.update({"placed": placed, "notes": notes, "dry_run": dry_run})
