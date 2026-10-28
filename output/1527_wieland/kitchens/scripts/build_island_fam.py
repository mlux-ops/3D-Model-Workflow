# -*- coding: utf-8 -*-
"""Rebuild a refined island from editable Casework families instead of DirectShapes (same layout and sizes as
build_island.py): CLAUDE_Base_Cabinet modules (drawers / sink door pair / door / dishwasher panel),
CLAUDE_Island_Top (stone slab, waterfall leg, sink cut-out), CLAUDE_Fluted_End_<W>x<D>, CLAUDE_Panel (end panel,
rear panels, rear structure, filler). Nothing is grouped; every instance carries Mark "CLAUDE Island <unit> ...".
The sink, faucet, dispenser, air switch, disposal and filter are re-hosted on the new instances' faces (they are
deleted with their DirectShape hosts). The dishwasher (not hosted) stays unless "place_dishwasher" is set; the Gola channels are placed by add_gola.py.

Local frame as build_island.py: u along the island (world +Y), v from the front face into the island
(world +X * v_sign), z up; inches.

args = build_island.py's spec for the unit (islands.json) plus
  {"dry_run": true, "fam_dir": "<abs folder of the CLAUDE_*.rfa>", "delete_ids": [<old group id>], "tol": 0.003,
   "place_dishwasher": false}
"""
import os
import math
from Autodesk.Revit import DB
from System.Collections.Generic import List

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))
execfile(os.path.join(os.path.dirname(__file__), "fam_lib.py"))

dry_run = bool(args.get("dry_run", True))
tol = float(args.get("tol", 0.003))
NAME = args.get("name", "Island")
UNIT = NAME.split()[-1]
ox, oy, oz = [float(v) for v in args["origin"]]
VS = float(args.get("v_sign", 1))
L = float(args["length"]); D = float(args["depth"]); BODY_H = float(args.get("body_h", 33.7))
CT = float(args.get("counter_t", 2.3)); OVER = float(args.get("front_overhang", 1.0)); ROVER = float(args.get("rear_overhang", 12.0))
FL = float(args.get("fluted_w", 16.0)); REAR_N = int(args.get("rear_panels", 5))
WATERFALL_HIGH = args.get("waterfall_end", "high") == "high"
modules = [dict(m) for m in args["modules"]]
fams = args.get("families", {})
PANEL, GAP, TOE_H, TOE_R, GRIP, RIB = 0.75, 0.09375, 4.5, 3.0, 1.25, 0.5
CAB_D = 24.0
D_BODY = D - ROVER
FRONT_TOP = BODY_H - GRIP
TOP = BODY_H + CT
MAT = {}
for m in DB.FilteredElementCollector(doc).OfClass(DB.Material):
    MAT[elem_name(m)] = m.Id
M_VENEER, M_LIGHT, M_SS, M_TOP = MAT["Cabinet Wood Veneer"], MAT["Cabinet Light Wood"], MAT["Stainless steel"], MAT["Countertop"]
M_BLACK = MAT["Laminate, Black"]
FD = args["fam_dir"]
FLUTED = "CLAUDE_Fluted_End_%gx%g" % (FL, D_BODY + 1.5 + 2 * RIB)


def W(u, v, z):
    return DB.XYZ(ox + VS * v * IN, oy + u * IN, oz + z * IN)


def world_box(u0, u1, v0, v1, z0, z1):
    a, b = W(min(u0, u1), min(v0, v1), z0), W(max(u0, u1), max(v0, v1), z1)
    return (min(a.X, b.X), min(a.Y, b.Y), a.Z), (max(a.X, b.X), max(a.Y, b.Y), b.Z)


FRONT = (-VS, 0.0)      # world direction the island front (v = 0 side) faces
REAR = (VS, 0.0)


def ex_is_plus_u(front):
    """Does the family's +X (from its Left plane) run along +u when placed facing 'front'? (see place_box)"""
    theta = math.atan2(front[0], -front[1])
    return round(math.sin(theta)) > 0


def from_left(u, u0, u1, front):
    return (u - u0) if ex_is_plus_u(front) else (u1 - u)


syms = {}
for fname in ("CLAUDE_Panel", "CLAUDE_Base_Cabinet", "CLAUDE_Island_Top", FLUTED):
    fam = load_family(doc, os.path.join(FD, fname + ".rfa"))
    syms[fname] = doc.GetElement(list(fam.GetFamilySymbolIds())[0])


def symbol_named(fam_name):
    for f in DB.FilteredElementCollector(doc).OfClass(DB.Family):
        if f.Name == fam_name:
            ids = list(f.GetFamilySymbolIds())
            if ids:
                s = doc.GetElement(ids[0])
                if not s.IsActive:
                    s.Activate()
                return s
    return None


captured = []


class Pre(DB.IFailuresPreprocessor):
    def PreprocessFailures(self, fa):
        for fm in fa.GetFailureMessages():
            ids = [i.IntegerValue for i in fm.GetFailingElementIds()]
            captured.append({"severity": str(fm.GetSeverity()), "text": fm.GetDescriptionText(), "ids": ids,
                             "marks": [elem_name(doc.GetElement(DB.ElementId(i))) + " | " + str((doc.GetElement(DB.ElementId(i)).get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK) or DB.Parameter).AsString() if doc.GetElement(DB.ElementId(i)) and doc.GetElement(DB.ElementId(i)).get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK) else "") for i in ids]})
            if fm.GetSeverity() == DB.FailureSeverity.Warning:
                fa.DeleteWarning(fm)
        return DB.FailureProcessingResult.Continue


placed = []
checks = []
notes = []
opts = DB.Options()
opts.ComputeReferences = True


def put(part, fam, box, front, params, expect=None):
    """box in island coordinates (u0, u1, v0, v1, z0, z1); expect: the world bbox to check when it differs from
    the outline (the fluted end ribs stand outside it)."""
    bmin, bmax = world_box(*box)
    inst = place_box(doc, syms[fam], bmin, bmax, front, params)
    mark = "CLAUDE %s %s" % (NAME, part)
    inst.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK).Set(mark)
    emin, emax = expect if expect else (bmin, bmax)
    d, got = bbox_dev(doc, inst, emin, emax)
    checks.append({"part": part, "id": inst.Id.IntegerValue, "dev_ft": round(d, 5), "ok": d <= tol, "got": got,
                   "want": [round(c, 4) for c in list(emin) + list(emax)]})
    placed.append((part, inst.Id.IntegerValue))
    return inst


def top_face(inst, z_in, largest=True):
    """Reference + world point of an upward face of a family instance at island height z_in (symbol geometry,
    resolved on the instance), the largest one when several sit at that height."""
    best = None
    zw = oz + z_in * IN
    for g in inst.get_Geometry(opts):
        if not isinstance(g, DB.GeometryInstance):
            continue
        tr = g.Transform
        for s in g.GetSymbolGeometry():
            if not isinstance(s, DB.Solid) or s.Volume <= 0:
                continue
            for f in s.Faces:
                if isinstance(f, DB.PlanarFace) and tr.OfVector(f.FaceNormal).Z > 0.9 and abs(tr.OfPoint(f.Origin).Z - zw) < 0.005:
                    if best is None or f.Area > best[0]:
                        best = (f.Area, f.Reference)
    return best[1] if best else None


tg = DB.TransactionGroup(doc, "Island %s as families (Claude 2026-10-25)" % NAME)
tg.Start()
try:
    t = DB.Transaction(doc, "Island %s families" % NAME)
    t.Start()
    fho = t.GetFailureHandlingOptions()
    fho.SetFailuresPreprocessor(Pre())
    t.SetFailureHandlingOptions(fho)
    removed = []
    for i in args.get("delete_ids", []):
        try:
            removed.extend([x.IntegerValue for x in doc.Delete(DB.ElementId(int(i)))])
        except Exception as ex:
            notes.append("delete %s: %s" % (i, str(ex).split("\n")[0]))

    if WATERFALL_HIGH:
        fl_u0, fl_u1, run_u0, run_u1 = 0.0, FL, FL, L - CT - PANEL
        end_panel = (L - CT - PANEL, L - CT)
        wf_at_u = L
    else:
        fl_u0, fl_u1, run_u0, run_u1 = L - FL, L, CT + PANEL, L - FL
        end_panel = (CT, CT + PANEL)
        wf_at_u = 0.0
    # fluted end: outline = core (v -0.75..D_BODY+0.75) plus the front / back ribs; end ribs at the island end
    end_low = fl_u0 < 1e-6
    fbox = (fl_u0, fl_u1, -0.75 - RIB, D_BODY + 0.75 + RIB, 0, BODY_H)
    ribs_left = (end_low == ex_is_plus_u(FRONT))
    exp = world_box(fl_u0 - (RIB if end_low else 0), fl_u1 + (0 if end_low else RIB), fbox[2], fbox[3], 0, BODY_H)
    put("fluted end block", FLUTED, fbox, FRONT,
        {"Fluted Material": M_VENEER, "Ribs Left End": 1 if ribs_left else 0, "Ribs Right End": 0 if ribs_left else 1}, expect=exp)
    put("end panel at waterfall", "CLAUDE_Panel", (end_panel[0], end_panel[1], 0, D_BODY, 0, BODY_H), (0.0, -1.0 if WATERFALL_HIGH else 1.0), {"Panel Material": M_VENEER})
    rear_v0 = D_BODY - PANEL
    pw = (run_u1 - run_u0 - (REAR_N - 1) * GAP) / REAR_N
    for i in range(REAR_N):
        u0 = run_u0 + i * (pw + GAP)
        put("rear panel %d" % (i + 1), "CLAUDE_Panel", (u0, u0 + pw, rear_v0, D_BODY, 0, BODY_H), REAR, {"Panel Material": M_VENEER})
    put("rear structure", "CLAUDE_Panel", (run_u0, run_u1, PANEL + CAB_D, rear_v0, 0, BODY_H), REAR, {"Panel Material": M_LIGHT})

    # module layout, exactly as build_island.py
    fixed = [m for m in modules if m.get("w") is not None and m is not modules[-1]]
    flex = [m for m in modules if m not in fixed]
    rem = (run_u1 - run_u0) - sum(float(m["w"]) for m in fixed)
    if flex and rem < 12.0:
        drawers = [m for m in fixed if m["type"] == "drawers"]
        if drawers:
            drawers[0]["w"] = float(drawers[0]["w"]) + rem
            notes.append("%.2f in remainder folded into the drawer stack (now %.2f in)" % (rem, drawers[0]["w"]))
            modules = fixed
    layout = []
    u = run_u0
    for i, m in enumerate(modules):
        w = m.get("w")
        if i == len(modules) - 1 or w is None:
            w = run_u1 - u
            if w < 4.0:
                m["type"] = "filler"
        layout.append((u, u + w, m))
        u += w
    sink_centre_u = None
    for (u0, u1, m) in layout:
        if m["type"] == "sink":
            sink_centre_u = (u0 + u1) / 2.0
    sink_v = PANEL + CAB_D / 2.0

    # counter: slab over the whole island, waterfall leg at the waterfall end, sink cut-out
    cbox = (0.0, L, -OVER, D, 0, TOP)
    wf_left = (from_left(wf_at_u, 0.0, L, FRONT) < 1.0)
    cparams = {"Stone Material": M_TOP, "Thickness": CT * IN, "Waterfall Left": 1 if wf_left else 0, "Waterfall Right": 0 if wf_left else 1}
    if sink_centre_u is not None:
        cparams.update({"Sink Cutout Center": from_left(sink_centre_u, 0.0, L, FRONT) * IN, "Cutout Width": 28.25 * IN,
                        "Cutout Depth": 18.0 * IN, "Cutout Front Offset": (OVER + sink_v - 9.0) * IN})
    counter = put("countertop", "CLAUDE_Island_Top", cbox, FRONT, cparams)

    drawer_gaps = []
    sink_cab = None
    dw_mod = []
    for (u0, u1, m) in layout:
        kind = m["type"]
        tag = "%s %.0f" % (kind, u0)
        if kind == "filler":
            put("filler " + tag, "CLAUDE_Panel", (u0 + GAP / 2, u1 - GAP / 2, 0, PANEL, TOE_H + GAP / 2, FRONT_TOP), FRONT, {"Panel Material": M_VENEER})
            continue
        p = {"Front Material": M_VENEER, "Carcass Material": M_LIGHT, "Toe Material": M_BLACK,
             "Front 2": 0, "Front 3": 0, "Door Pair": 0, "Show Carcass": 1}
        if kind == "drawers":
            fronts = m["fronts"]
            z = TOE_H + GAP / 2
            avail = FRONT_TOP - z - (len(fronts) - 1) * GRIP
            scale = avail / float(sum(fronts))
            hs = [fh * scale for fh in fronts]
            p["Front 2"] = 1 if len(hs) >= 2 else 0
            p["Front 3"] = 1 if len(hs) >= 3 else 0
            p["Front 1 Height"] = hs[0] * IN
            if len(hs) >= 2:
                p["Front 2 Height"] = hs[1] * IN
            for fh in hs[:-1]:
                z += fh
                drawer_gaps.append((round(u0 + GAP / 2, 2), round(u1 - GAP / 2, 2), round(z, 2)))
                z += GRIP
        elif kind == "sink":
            p["Door Pair"] = 1
        elif kind == "dishwasher":
            p["Show Carcass"] = 0
            dw_mod.append((u0, u1))
            if args.get("place_dishwasher"):
                sym = symbol_named(fams.get("dishwasher", ""))
                if sym is None:
                    notes.append("dishwasher family not loaded")
                else:
                    # as build_island.py: point placement, turned for the mirrored unit, front pushed to the toe line
                    pt = W((u0 + u1) / 2.0, PANEL + 0.1, 0)
                    dw = doc.Create.NewFamilyInstance(pt, sym, DB.Structure.StructuralType.NonStructural)
                    if VS < 0:
                        DB.ElementTransformUtils.RotateElement(doc, dw.Id, DB.Line.CreateBound(pt, pt + DB.XYZ.BasisZ), math.pi)
                    doc.Regenerate()
                    bb = dw.get_BoundingBox(None)
                    front_x = bb.Min.X if VS > 0 else bb.Max.X
                    want_x = W(0, TOE_R + PANEL + 0.05, 0).X
                    cy = (bb.Min.Y + bb.Max.Y) / 2.0
                    DB.ElementTransformUtils.MoveElement(doc, dw.Id, DB.XYZ(want_x - front_x, pt.Y - cy, 0))
                    doc.Regenerate()
                    bb = dw.get_BoundingBox(None)
                    placed.append(("dishwasher", dw.Id.IntegerValue))
                    dwu = [round((bb.Min.Y - oy) / IN, 2), round((bb.Max.Y - oy) / IN, 2)]
                    dwv = sorted([round(VS * (bb.Min.X - ox) / IN, 2), round(VS * (bb.Max.X - ox) / IN, 2)])
                    ok = u0 - 0.05 <= dwu[0] and dwu[1] <= u1 + 0.05 and dwv[0] >= TOE_R + PANEL and abs(bb.Min.Z - oz) < 0.01
                    checks.append({"part": "dishwasher", "id": dw.Id.IntegerValue, "ok": ok, "u_in": dwu, "v_in": dwv,
                                   "module_u": [round(u0, 2), round(u1, 2)], "z0_in": round((bb.Min.Z - oz) / IN, 2)})
        # a dishwasher panel hides its carcass, so its bbox is the front and the toe only
        exp = world_box(u0, u1, 0, TOE_R + PANEL, 0, FRONT_TOP) if kind == "dishwasher" else None
        inst = put("cabinet " + tag, "CLAUDE_Base_Cabinet", (u0, u1, 0, PANEL + CAB_D, 0, BODY_H), FRONT, p, expect=exp)
        if kind == "sink":
            sink_cab = inst
    doc.Regenerate()

    # disposal mount (hidden under the sink, a host face for the disposal: those families ignore offsets)
    if sink_cab is not None:
        du_disp = sink_centre_u + 3.0
        zm = BODY_H - 9.5 - 12.25
        a, b = world_box(du_disp - 0.5, du_disp + 0.5, sink_v - 0.5, sink_v + 0.5, zm - 1.0, zm)
        pts = [DB.XYZ(a[0], a[1], a[2]), DB.XYZ(b[0], a[1], a[2]), DB.XYZ(b[0], b[1], a[2]), DB.XYZ(a[0], b[1], a[2])]
        loop = DB.CurveLoop()
        for i in range(4):
            loop.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
        solid = DB.GeometryCreationUtilities.CreateExtrusionGeometry(List[DB.CurveLoop]([loop]), DB.XYZ.BasisZ, b[2] - a[2])
        mount = DB.DirectShape.CreateElement(doc, DB.ElementId(DB.BuiltInCategory.OST_GenericModel))
        mount.ApplicationId = "Claude-kitchens"
        mount.ApplicationDataId = NAME
        mount.SetShape(List[DB.GeometryObject]([solid]))
        mount.Name = "CLAUDE %s disposal mount" % NAME
        placed.append(("disposal mount", mount.Id.IntegerValue))
        doc.Regenerate()
        mount_ref = None
        for g in mount.get_Geometry(opts):
            if isinstance(g, DB.Solid):
                for f in g.Faces:
                    if isinstance(f, DB.PlanarFace) and f.FaceNormal.Z > 0.9:
                        mount_ref = f.Reference
        floor_ref = top_face(sink_cab, TOE_H + PANEL)
        for key in ("disposal", "filter"):
            sym = symbol_named(fams.get(key, ""))
            if sym is None:
                notes.append("%s family not loaded" % key)
                continue
            du = du_disp if key == "disposal" else sink_centre_u - 10.0
            host_ref = mount_ref if key == "disposal" else floor_ref
            pt = W(du, sink_v, zm if key == "disposal" else TOE_H + PANEL)
            if host_ref is None:
                notes.append("%s: host face not found" % key)
                continue
            inst = doc.Create.NewFamilyInstance(host_ref, pt, DB.XYZ(0, 1, 0), sym)
            placed.append((key, inst.Id.IntegerValue))

    # counter fixtures on the slab top face; the sink on the sink cabinet's top (z = BODY_H): an undermount
    ref = top_face(counter, TOP)
    rail_ref = top_face(sink_cab, BODY_H) if sink_cab is not None else None
    if ref is None:
        notes.append("countertop top face not found; fixtures not placed")
    elif sink_centre_u is not None:
        for key, du, dv in (("sink", 0.0, sink_v), ("faucet", 0.0, sink_v + 12.0), ("dispenser", 11.0, sink_v + 12.0), ("air_switch", -11.0, sink_v + 12.0)):
            sym = symbol_named(fams.get(key, ""))
            if sym is None:
                notes.append("%s family not loaded" % key)
                continue
            rdir = {"sink": DB.XYZ(0, 1, 0), "faucet": DB.XYZ(0, -VS, 0), "dispenser": DB.XYZ(-VS, 0, 0)}.get(key, DB.XYZ(0, 1, 0))
            host, pt = ref, W(sink_centre_u + du, dv, TOP)
            if key == "sink":
                if rail_ref is None:
                    notes.append("sink: cabinet top face not found")
                    continue
                host, pt = rail_ref, W(sink_centre_u, dv, BODY_H)
            inst = doc.Create.NewFamilyInstance(host, pt, rdir, sym)
            placed.append((key, inst.Id.IntegerValue))
    doc.Regenerate()
    # where the fixtures ended up (island coordinates, inches) and on what
    fix = {}
    for key, iid in placed:
        if key in ("sink", "faucet", "dispenser", "air_switch", "disposal", "filter"):
            e = doc.GetElement(DB.ElementId(iid))
            bb = e.get_BoundingBox(None)
            fix[key] = {"host": e.Host.Id.IntegerValue if e.Host else None,
                        "z_in": [round((bb.Min.Z - oz) / IN, 2), round((bb.Max.Z - oz) / IN, 2)],
                        "u_in": [round((bb.Min.Y - oy) / IN, 2), round((bb.Max.Y - oy) / IN, 2)]}
    # counter solid volume vs. slab + leg - cut-out (proves the sink void cuts in the project)
    vol = 0.0
    for g in counter.get_Geometry(DB.Options()):
        if isinstance(g, DB.GeometryInstance):
            for s in g.GetInstanceGeometry():
                if isinstance(s, DB.Solid):
                    vol += s.Volume
    want_vol = (L * (D + OVER) * CT + CT * (D + OVER) * BODY_H - (28.25 * 18.0 * CT if sink_centre_u is not None else 0.0)) / 1728.0
    all_ok = all(c["ok"] for c in checks) and abs(vol - want_vol) < 0.01
    st = t.Commit()
    result.update({"dry_run": dry_run, "commit": str(st), "removed_count": len(removed), "placed": placed, "checks": [c for c in checks if not c["ok"]],
                   "checked": len(checks), "fixtures": fix, "counter_volume": [round(vol, 4), round(want_vol, 4)], "notes": notes,
                   "layout": [(round(a, 2), round(b, 2), m["type"]) for a, b, m in layout], "run": [round(run_u0, 2), round(run_u1, 2)],
                   "drawer_gaps": drawer_gaps, "dw_modules": dw_mod, "failures": captured, "warnings": doc.GetWarnings().Count})
    if dry_run or not all_ok:
        tg.RollBack()
        result["status"] = "DRY RUN - rolled back" if dry_run else "ROLLED BACK - a check failed"
    else:
        tg.Assimilate()
        result["status"] = "assimilated"
except Exception:
    if tg.HasStarted() and not tg.HasEnded():
        tg.RollBack()
    raise
