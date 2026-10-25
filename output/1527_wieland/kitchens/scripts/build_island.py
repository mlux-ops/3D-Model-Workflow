# -*- coding: utf-8 -*-
"""Build a refined kitchen island to the triplex reference render: wood-veneer body, thick stone counter with a
stone waterfall down one short end, a fluted wood block at the other short end, a seating overhang on the stool
side, handle-less fronts with 3/32 in reveals and Richelieu Gola, Blum LEGRABOX drawers and CLIP top hinges,
and the scheduled sink, faucet, dispenser, air switch, disposal, filter and dishwasher.

Local frame: u along the island length (world +Y), v from the front face into the island (world +X for the
north units, -X for the south units), z up. Dimensions in inches.

args = {
  "dry_run": true, "name": "Island 101B", "origin": [x_front_face, y_low_end, z_level], "v_sign": 1,
  "length": 102.5, "depth": 53.5, "body_h": 33.7, "counter_t": 2.3, "front_overhang": 1.0, "rear_overhang": 12.0,
  "fluted_w": 16.0, "waterfall_end": "high", "rear_panels": 5,
  "modules": [ {"type": "drawers", "w": 24, "fronts": [8.5, 20.0], "series": ["M", "F"]},
               {"type": "sink", "w": 33}, {"type": "dishwasher", "w": 24}, {"type": "door", "hinge": "right"} ],
  "delete_ids": [...], "families": {...}, "load_dir": "<abs folder with the RFAs>"
}
The last module takes whatever run length is left; under 4 in it becomes a veneer filler.
"""
import os
import math
from Autodesk.Revit import DB
from Autodesk.Revit.DB import Structure
from System.Collections.Generic import List

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

IN = 1.0 / 12.0
dry_run = bool(args.get("dry_run", True))
NAME = args.get("name", "Island")
ox, oy, oz = [float(v) for v in args["origin"]]
VS = float(args.get("v_sign", 1))
L = float(args["length"]); D = float(args["depth"]); BODY_H = float(args.get("body_h", 33.7))
CT = float(args.get("counter_t", 2.3)); OVER = float(args.get("front_overhang", 1.0)); ROVER = float(args.get("rear_overhang", 12.0))
FL = float(args.get("fluted_w", 16.0)); REAR_N = int(args.get("rear_panels", 5))
WATERFALL_HIGH = args.get("waterfall_end", "high") == "high"
modules = args["modules"]
fams = args.get("families", {})
load_dir = args.get("load_dir")
PANEL, BACK, GAP, TOE_H, TOE_R, GRIP = 0.75, 0.25, 0.09375, 4.5, 3.0, 1.25
CAB_D = 24.0
D_BODY = D - ROVER
FRONT_TOP = BODY_H - GRIP
TOP = BODY_H + CT
LEGRA = {"N": 66.5 / 25.4, "M": 90.5 / 25.4, "K": 128.5 / 25.4, "C": 177.0 / 25.4, "F": 241.0 / 25.4}
LEGRA_LEN = 500.0 / 25.4
RIB, PITCH = 0.5, 1.0
MAT = {}
for m in DB.FilteredElementCollector(doc).OfClass(DB.Material):
    MAT[elem_name(m)] = m.Id
M_VENEER, M_LIGHT, M_SS, M_TOP = MAT["Cabinet Wood Veneer"], MAT["Cabinet Light Wood"], MAT["Stainless steel"], MAT["Countertop"]
M_BLACK = MAT["Laminate, Black"]


def W(u, v, z):
    return DB.XYZ(ox + VS * v * IN, oy + u * IN, oz + z * IN)


def box_solid(u0, u1, v0, v1, z0, z1):
    a, b = W(min(u0, u1), min(v0, v1), 0), W(max(u0, u1), max(v0, v1), 0)
    xs, xe = min(a.X, b.X), max(a.X, b.X)
    ys, ye = min(a.Y, b.Y), max(a.Y, b.Y)
    pts = [DB.XYZ(xs, ys, 0), DB.XYZ(xe, ys, 0), DB.XYZ(xe, ye, 0), DB.XYZ(xs, ye, 0)]
    loop = DB.CurveLoop()
    for i in range(4):
        loop.Append(DB.Line.CreateBound(pts[i], pts[(i + 1) % 4]))
    loops = List[DB.CurveLoop]()
    loops.Add(loop)
    s = DB.GeometryCreationUtilities.CreateExtrusionGeometry(loops, DB.XYZ.BasisZ, (z1 - z0) * IN)
    return DB.SolidUtils.CreateTransformed(s, DB.Transform.CreateTranslation(DB.XYZ(0, 0, oz + z0 * IN)))


created = []
opts = DB.Options()
opts.ComputeReferences = True


def make_ds(part, solids, material):
    ds = DB.DirectShape.CreateElement(doc, DB.ElementId(DB.BuiltInCategory.OST_Casework))
    ds.ApplicationId = "Claude-kitchens"
    ds.ApplicationDataId = NAME
    ds.SetShape(List[DB.GeometryObject](solids))
    ds.Name = "CLAUDE %s %s" % (NAME, part)
    try:
        ds.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK).Set("CLAUDE %s %s" % (NAME, part))
    except Exception:
        pass
    created.append((ds.Id, material))
    return ds


def paint_all():
    doc.Regenerate()
    n = 0
    for eid, mat in created:
        e = doc.GetElement(eid)
        for g in (e.get_Geometry(opts) or []):
            if isinstance(g, DB.Solid):
                for f in g.Faces:
                    try:
                        doc.Paint(eid, f, mat)
                        n += 1
                    except Exception:
                        pass
    return n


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


class LoadOpts(DB.IFamilyLoadOptions):
    def OnFamilyFound(self, familyInUse, overwriteParameterValues):
        overwriteParameterValues.Value = False
        return True

    def OnSharedFamilyFound(self, sharedFamily, familyInUse, source, overwriteParameterValues):
        overwriteParameterValues.Value = False
        return True


def ensure_family(fam_name):
    s = symbol_named(fam_name)
    if s is None and load_dir:
        p = os.path.join(load_dir, fam_name + ".rfa")
        if os.path.isfile(p):
            doc.LoadFamily(p, LoadOpts())
            s = symbol_named(fam_name)
    return s


def top_face_ref(ds_id, z_in):
    e = doc.GetElement(ds_id)
    for g in (e.get_Geometry(opts) or []):
        if isinstance(g, DB.Solid):
            for f in g.Faces:
                if isinstance(f, DB.PlanarFace) and f.FaceNormal.Z > 0.9 and abs(f.Origin.Z - (oz + z_in * IN)) < 0.01:
                    return f.Reference
    return None


def fluted_block(u0, u1, v0, v1, z0, z1):
    """Core box plus 1/2 in ribs at 1 in pitch on the three exposed faces (front, end, rear)."""
    solids = [box_solid(u0, u1, v0, v1, z0, z1)]
    end_u = u0 if u0 < 1e-6 else u1          # the exposed short end is the island end
    # front and rear faces: ribs along u
    u = u0 + 0.25
    while u + RIB <= u1 - 0.2:
        solids.append(box_solid(u, u + RIB, v0 - RIB, v0, z0, z1))
        solids.append(box_solid(u, u + RIB, v1, v1 + RIB, z0, z1))
        u += PITCH
    # end face: ribs along v
    v = v0 + 0.25
    while v + RIB <= v1 - 0.2:
        if end_u == u0:
            solids.append(box_solid(u0 - RIB, u0, v, v + RIB, z0, z1))
        else:
            solids.append(box_solid(u1, u1 + RIB, v, v + RIB, z0, z1))
        v += PITCH
    return solids


placed = []
notes = []
tg = DB.TransactionGroup(doc, "Refined island %s (Claude 2026-10-25)" % NAME)
tg.Start()
try:
    t = DB.Transaction(doc, "Build %s" % NAME)
    t.Start()
    removed = []
    for i in args.get("delete_ids", []):
        try:
            doc.Delete(DB.ElementId(int(i)))
            removed.append(int(i))
        except Exception as ex:
            notes.append("delete %s: %s" % (i, str(ex).split("\n")[0]))

    # ---- ends: fluted block at one end, stone waterfall at the other
    if WATERFALL_HIGH:
        fl_u0, fl_u1 = 0.0, FL
        wf_u0, wf_u1 = L - CT, L
        run_u0, run_u1 = FL, L - CT - PANEL
        end_panel = (L - CT - PANEL, L - CT)
    else:
        fl_u0, fl_u1 = L - FL, L
        wf_u0, wf_u1 = 0.0, CT
        run_u0, run_u1 = CT + PANEL, L - FL
        end_panel = (CT, CT + PANEL)
    make_ds("fluted end block", fluted_block(fl_u0, fl_u1, -0.75, D_BODY + 0.75, 0, BODY_H), M_VENEER)
    make_ds("stone waterfall", [box_solid(wf_u0, wf_u1, -OVER, D, 0, BODY_H)], M_TOP)
    make_ds("end panel at waterfall", [box_solid(end_panel[0], end_panel[1], 0, D_BODY, 0, BODY_H)], M_VENEER)
    # ---- rear (stool side) face: full-height veneer panels with reveals, under the seating overhang
    rear_v0, rear_v1 = D_BODY - PANEL, D_BODY
    pw = (run_u1 - run_u0 - (REAR_N - 1) * GAP) / REAR_N
    for i in range(REAR_N):
        u0 = run_u0 + i * (pw + GAP)
        make_ds("rear panel %d" % (i + 1), [box_solid(u0, u0 + pw, rear_v0, rear_v1, 0, BODY_H)], M_VENEER)
    make_ds("rear structure", [box_solid(run_u0, run_u1, PANEL + CAB_D, rear_v0, 0, BODY_H)], M_LIGHT)
    # ---- front toe kick
    make_ds("front toe", [box_solid(run_u0, run_u1, TOE_R, TOE_R + PANEL, 0, TOE_H)], M_BLACK)
    # ---- counter with sink cut-out (covers the fluted block and the waterfall)
    counter = box_solid(0, L, -OVER, D, BODY_H, TOP)
    # the last module (or any without a width) takes the remaining run; a remainder under 12 in makes a silly
    # door, so it is folded into the drawer stack instead (LEGRABOX widths are free up to 1200 mm)
    modules = [dict(m) for m in modules]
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
    if abs(u - run_u1) > 0.05:
        notes.append("module widths sum to %.2f, run is %.2f" % (u - run_u0, run_u1 - run_u0))
    sink_centre_u = None
    for (u0, u1, m) in layout:
        if m["type"] == "sink":
            sink_centre_u = (u0 + u1) / 2.0
    sink_v = PANEL + CAB_D / 2.0
    if sink_centre_u is not None:
        cut = box_solid(sink_centre_u - 28.25 / 2, sink_centre_u + 28.25 / 2, sink_v - 9.0, sink_v + 9.0, BODY_H - 1, TOP + 1)
        counter = DB.BooleanOperationsUtils.ExecuteBooleanOperation(counter, cut, DB.BooleanOperationsType.Difference)
    counter_ds = make_ds("countertop", [counter], M_TOP)
    drawer_gaps = []
    sink_carcass_id = None

    # ---- modules
    cab_v1 = PANEL + CAB_D
    for (u0, u1, m) in layout:
        kind = m["type"]
        tag = "%s %.0f" % (kind, u0)
        fu0, fu1 = u0 + GAP / 2, u1 - GAP / 2
        if kind == "filler":
            make_ds("filler " + tag, [box_solid(fu0, fu1, 0, PANEL, TOE_H + GAP / 2, FRONT_TOP)], M_VENEER)
            continue
        if kind != "dishwasher":
            carcass = [box_solid(u0, u0 + PANEL, PANEL, cab_v1, TOE_H, BODY_H), box_solid(u1 - PANEL, u1, PANEL, cab_v1, TOE_H, BODY_H),
                       box_solid(u0 + PANEL, u1 - PANEL, PANEL, cab_v1, TOE_H, TOE_H + PANEL),
                       box_solid(u0 + PANEL, u1 - PANEL, cab_v1 - BACK, cab_v1, TOE_H + PANEL, BODY_H),
                       box_solid(u0 + PANEL, u1 - PANEL, PANEL, PANEL + 4.0, BODY_H - PANEL, BODY_H),
                       box_solid(u0 + PANEL, u1 - PANEL, cab_v1 - BACK - 4.0, cab_v1 - BACK, BODY_H - PANEL, BODY_H)]
            carcass_ds = make_ds("carcass " + tag, carcass, M_LIGHT)
            if kind == "sink":
                sink_carcass_id = carcass_ds.Id
        if kind == "drawers":
            fronts, series = m["fronts"], m.get("series", [])
            # the spec heights are proportions: the fronts fill the stack with a grip-high gap (Gola L) between them
            z = TOE_H + GAP / 2
            avail = FRONT_TOP - z - (len(fronts) - 1) * GRIP
            scale = avail / float(sum(fronts))
            fronts = [fh * scale for fh in fronts]
            hw = []
            for i, fh in enumerate(fronts):
                z1 = z + fh
                if i < len(fronts) - 1:
                    drawer_gaps.append((round(fu0, 2), round(fu1, 2), round(z1, 2)))
                make_ds("drawer front %d %s" % (i + 1, tag), [box_solid(fu0, fu1, 0, PANEL, z, z1)], M_VENEER)
                s = series[i] if i < len(series) else "C"
                bh = LEGRA.get(s, LEGRA["C"])
                bz0 = z + 0.9
                bu0, bu1 = u0 + PANEL + 1.0, u1 - PANEL - 1.0
                bv0, bv1 = PANEL + 0.25, PANEL + 0.25 + LEGRA_LEN
                box = [box_solid(bu0, bu0 + 0.5, bv0, bv1, bz0, bz0 + bh), box_solid(bu1 - 0.5, bu1, bv0, bv1, bz0, bz0 + bh),
                       box_solid(bu0 + 0.5, bu1 - 0.5, bv1 - 0.5, bv1, bz0, bz0 + bh), box_solid(bu0 + 0.5, bu1 - 0.5, bv0, bv1, bz0 + 0.5, bz0 + 0.5 + 0.63)]
                make_ds("LEGRABOX %s drawer %d %s" % (s, i + 1, tag), box, M_SS)
                hw.append(box_solid(u0 + PANEL, u0 + PANEL + 0.5, bv0, bv1, bz0 - 0.9, bz0 + 0.5))
                hw.append(box_solid(u1 - PANEL - 0.5, u1 - PANEL, bv0, bv1, bz0 - 0.9, bz0 + 0.5))
                z = z1 + GRIP
            make_ds("runners " + tag, hw, M_SS)
        elif kind == "dishwasher":
            make_ds("DW panel " + tag, [box_solid(fu0, fu1, 0, PANEL, TOE_H + GAP / 2, FRONT_TOP)], M_VENEER)
            sym = ensure_family(fams.get("dishwasher", ""))
            if sym is not None:
                try:
                    pt = W((u0 + u1) / 2.0, PANEL + 0.1, 0)
                    inst = doc.Create.NewFamilyInstance(pt, sym, Structure.StructuralType.NonStructural)
                    if VS < 0:
                        DB.ElementTransformUtils.RotateElement(doc, inst.Id, DB.Line.CreateBound(pt, pt + DB.XYZ.BasisZ), math.pi)
                    doc.Regenerate()
                    bb = inst.get_BoundingBox(None)
                    if bb is not None:
                        front_x = bb.Min.X if VS > 0 else bb.Max.X
                        want_x = W(0, TOE_R + PANEL + 0.05, 0).X
                        cy = (bb.Min.Y + bb.Max.Y) / 2.0
                        DB.ElementTransformUtils.MoveElement(doc, inst.Id, DB.XYZ(want_x - front_x, pt.Y - cy, 0))
                    placed.append(("dishwasher", inst.Id.IntegerValue))
                except Exception as ex:
                    notes.append("dishwasher: %s" % str(ex).split("\n")[0])
            else:
                notes.append("dishwasher family not available")
        else:
            n_doors = 2 if kind == "sink" else 1
            dw = (fu1 - fu0 - (n_doors - 1) * GAP) / n_doors
            hinges = []
            for i in range(n_doors):
                d0 = fu0 + i * (dw + GAP)
                make_ds("door %d %s" % (i + 1, tag), [box_solid(d0, d0 + dw, 0, PANEL, TOE_H + GAP / 2, FRONT_TOP)], M_VENEER)
                hinge_side_low = (n_doors == 2 and i == 0) or (n_doors == 1 and m.get("hinge", "left") == "left")
                cu = (d0 + 45 / 25.4) if hinge_side_low else (d0 + dw - 45 / 25.4)
                r = 35 / 50.8
                for zc in (TOE_H + 3.5, FRONT_TOP - 3.5):
                    hinges.append(box_solid(cu - r, cu + r, PANEL - 13 / 25.4, PANEL, zc - r, zc + r))
                    su = u0 + PANEL if hinge_side_low else u1 - PANEL - 0.2
                    hinges.append(box_solid(su, su + 0.2, PANEL, PANEL + 2.6, zc - 0.6, zc + 0.6))
            make_ds("hinges " + tag, hinges, M_SS)
            if kind == "sink":
                # measured 2026-10-25: a point-placed instance of these families is locked to world z 0 and ignores
                # MoveElement and the offset parameters, so they are hosted on the cabinet bottom's top face instead
                # the disposal hangs from the bowl drain: a 1 in mounting block (hidden under the unit) gives it a host
                # face at bowl bottom (BODY_H - 9.5, measured) minus the unit height (12.25, measured)
                du_disp = sink_centre_u + 3.0
                zm = BODY_H - 9.5 - 12.25
                mount = make_ds("disposal mount " + tag, [box_solid(du_disp - 0.5, du_disp + 0.5, PANEL + CAB_D / 2.0 - 0.5, PANEL + CAB_D / 2.0 + 0.5, zm - 1.0, zm)], M_SS)
                doc.Regenerate()
                floor_ref = top_face_ref(sink_carcass_id, TOE_H + PANEL)
                mount_ref = top_face_ref(mount.Id, zm)
                for key in ("disposal", "filter"):
                    sym = ensure_family(fams.get(key, ""))
                    if sym is None:
                        notes.append("%s family not available" % key)
                        continue
                    du = du_disp if key == "disposal" else sink_centre_u - 10.0
                    host_ref = mount_ref if key == "disposal" else floor_ref
                    pt = W(du, PANEL + CAB_D / 2.0, zm if key == "disposal" else TOE_H + PANEL)
                    try:
                        if host_ref is None:
                            raise RuntimeError("host face not found")
                        inst = doc.Create.NewFamilyInstance(host_ref, pt, DB.XYZ(0, 1, 0), sym)
                        placed.append((key, inst.Id.IntegerValue))
                    except Exception as ex:
                        notes.append("%s hosted placement failed (%s); left out" % (key, str(ex).split("\n")[0]))
    npaint = paint_all()
    t.Commit()

    # ---- fixtures on the counter, hosted on the countertop top face
    t2 = DB.Transaction(doc, "Island fixtures %s" % NAME)
    t2.Start()
    ref = top_face_ref(counter_ds.Id, TOP)
    rail_ref = top_face_ref(sink_carcass_id, BODY_H) if sink_carcass_id is not None else None
    if ref is None:
        notes.append("countertop top face reference not found; fixtures not placed")
    elif sink_centre_u is not None:
        for key, du, dv in (("sink", 0.0, sink_v), ("faucet", 0.0, sink_v + 12.0), ("dispenser", 11.0, sink_v + 12.0), ("air_switch", -11.0, sink_v + 12.0)):
            sym = ensure_family(fams.get(key, ""))
            if sym is None:
                notes.append("%s family not available" % key)
                continue
            try:
                pt = W(sink_centre_u + du, dv, TOP)
                # measured 2026-10-25: sink length is family X; the faucet spout is family -Y; the dispenser spout is
                # family +X. Each is turned so the sink runs along u and both spouts reach over the bowl (-v).
                rdir = {"sink": DB.XYZ(0, 1, 0), "faucet": DB.XYZ(0, -VS, 0), "dispenser": DB.XYZ(-VS, 0, 0)}.get(key, DB.XYZ(0, 1, 0))
                # the sink rim lands on its host plane and its offset parameter does nothing (measured 2026-10-25):
                # the cabinet top rail (z = BODY_H) makes it an undermount under the stone; the counter top face is
                # the fallback (rim flush with the stone)
                host = ref
                if key == "sink" and rail_ref is not None:
                    host, pt = rail_ref, W(sink_centre_u, dv, BODY_H)
                try:
                    inst = doc.Create.NewFamilyInstance(host, pt, rdir, sym)
                except Exception as ex:
                    if host is ref:
                        raise
                    notes.append("sink on the rail plane failed (%s); hosted on the counter top instead" % str(ex).split("\n")[0])
                    inst = doc.Create.NewFamilyInstance(ref, W(sink_centre_u, dv, TOP), rdir, sym)
                placed.append((key, inst.Id.IntegerValue))
            except Exception as ex:
                notes.append("%s: %s" % (key, str(ex).split("\n")[0]))
    t2.Commit()

    t3 = DB.Transaction(doc, "Group %s" % NAME)
    t3.Start()
    grp = doc.Create.NewGroup(List[DB.ElementId]([i for i, _ in created]))
    try:
        grp.GroupType.Name = "CLAUDE %s" % NAME
    except Exception as ex:
        notes.append("group name: %s" % str(ex).split("\n")[0])
    t3.Commit()

    result.update({"dry_run": dry_run, "parts": len(created), "faces_painted": npaint, "removed": removed, "placed": placed,
                   "notes": notes, "group": grp.Id.IntegerValue, "layout": [(round(a, 2), round(b, 2), m["type"]) for a, b, m in layout],
                   "run": [round(run_u0, 2), round(run_u1, 2)], "drawer_gaps": drawer_gaps, "warnings": doc.GetWarnings().Count})
    if dry_run:
        tg.RollBack()
    else:
        tg.Assimilate()
except Exception:
    if tg.HasStarted():
        tg.RollBack()
    raise
