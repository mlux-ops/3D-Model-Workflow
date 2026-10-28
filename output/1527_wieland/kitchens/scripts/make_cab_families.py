# -*- coding: utf-8 -*-
"""Build the parametric island families (Casework, instance parameters), flex each one, save, close.

  CLAUDE_Base_Cabinet  toe kick, carcass (sides, bottom, back, front top rail) and handle-less fronts:
                       1 to 3 drawer fronts separated by the Gola grip gap, or a full-height door / door pair.
  CLAUDE_Island_Top    stone slab with a waterfall leg at either end and the undermount sink cut-out.
  CLAUDE_Fluted_End_<W>x<D>  fluted wood end block, ribs on front, back and one end; plan size fixed per family.

Origin: back-left-bottom (fam_lib convention), front faces local -Y.
args: {"dir": "<abs folder>", "only": ["CLAUDE_Base_Cabinet", ...] (optional),
       "fluted_sizes": [[16.0, 44.0], [16.0, 38.5]]}   outline incl. front/back ribs (triplex 41.5 + 2.5, duplex 36 + 2.5)
"""
import os
import traceback
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "fam_lib.py"))

app = uiapp.Application
OUT = args["dir"]
only = args.get("only")
report = {}


def build(name, fn):
    if only and name not in only:
        return
    F = Fam(app)
    rep = {"stage": "start"}
    t = DB.Transaction(F.doc, name)
    try:
        t.Start()
        fn(F, rep)
        rep["warnings"] = [w.GetDescriptionText() for w in F.doc.GetWarnings()]
        t.Commit()
        F.save(os.path.join(OUT, name + ".rfa"))
        rep["stage"] = "saved"
    except Exception:
        rep["error"] = traceback.format_exc()
    finally:
        if t.HasStarted() and not t.HasEnded():
            t.RollBack()
        F.doc.Close(False)
    report[name] = rep


def base_cabinet(F, rep):
    F.setup(24.0, 24.75, 33.7)
    F.text("Description", "CLAUDE island base cabinet - handle-less fronts (Gola L), drawers or doors")
    for n, v in (("Toe Height", 4.5), ("Toe Recess", 3.0), ("Toe Thickness", 0.75), ("Front Thickness", 0.75),
                 ("Carcass Thickness", 0.75), ("Back Thickness", 0.25), ("Rail Depth", 4.0), ("Reveal", 0.09375),
                 ("Grip Gap", 1.25), ("Front 1 Height", 7.9), ("Front 2 Height", 11.9), ("Min Front", 1.0)):
        F.length(n, v)
    F.yesno("Front 2", True)
    F.yesno("Front 3", True)
    F.yesno("Door Pair", False)
    F.yesno("Show Carcass", True)
    for m in ("Front Material", "Carcass Material", "Toe Material"):
        F.material(m)
    # derived values
    F.length("Half Reveal", formula="Reveal / 2")
    F.length("Split L", formula="Overall Width / 2 - Reveal / 2")
    F.length("Split R", formula="Overall Width / 2 + Reveal / 2")
    F.length("Box Front", formula="Overall Depth - Front Thickness")
    F.length("Carcass Bottom Top", formula="Toe Height + Carcass Thickness")
    F.length("Rail Bottom", formula="Overall Height - Carcass Thickness")
    F.length("Front Bottom", formula="Toe Height + Reveal / 2")
    F.length("Front Top", formula="Overall Height - Grip Gap")
    F.length("F1 Max", formula="Front Top - (Grip Gap + Min Front) * if(Front 3, 2, 1)")
    F.length("F1 Top", formula="if(Front 2, if(Front Bottom + Front 1 Height < F1 Max, Front Bottom + Front 1 Height, F1 Max), Front Top)")
    F.length("F2 Bottom", formula="F1 Top + Grip Gap")
    F.length("F2 Top", formula="if(Front 2, if(Front 3, if(F2 Bottom + Front 2 Height < Front Top - Grip Gap - Min Front, F2 Bottom + Front 2 Height, Front Top - Grip Gap - Min Front), Front Top), F2 Bottom + Min Front)")
    F.length("F3 Bottom", formula="F2 Top + Grip Gap")
    F.length("F3 Top", formula="if(and(Front 2, Front 3), Front Top, F3 Bottom + Min Front)")
    F.yesno("Show F1", None, formula="not(Door Pair)")
    F.yesno("Show F2", None, formula="and(Front 2, not(Door Pair))")
    F.yesno("Show F3", None, formula="and(Front 2, Front 3, not(Door Pair))")
    F.doc.Regenerate()
    # plan planes
    F.offset_plane("Side L In", "Left", "Carcass Thickness", 1, 0.5)
    F.offset_plane("Side R In", "Right", "Carcass Thickness", -1, 0.5)
    F.offset_plane("Front L", "Left", "Half Reveal", 1, 1.0)
    F.offset_plane("Front R", "Right", "Half Reveal", -1, 1.0)
    F.offset_plane("Split L", "Left", "Split L", 1, 1.5)
    F.offset_plane("Split R", "Left", "Split R", 1, 2.0)
    F.offset_plane("Box Front", "Back", "Box Front", -1, 0.5)
    F.offset_plane("Back In", "Back", "Back Thickness", -1, 1.0)
    F.offset_plane("Rail Back", "Box Front", "Rail Depth", 1, 1.5)
    F.offset_plane("Toe Front", "Front", "Toe Recess", 1, 2.0)
    F.offset_plane("Toe Back", "Toe Front", "Toe Thickness", 1, 2.5)
    rep["stage"] = "planes"
    F.box("Left", "Right", "Toe Front", "Toe Back", 0.0, "Toe Height", mat="Toe Material", label="toe")
    F.box("Left", "Side L In", "Box Front", "Back", "Toe Height", "Overall Height", mat="Carcass Material", visible="Show Carcass", label="side L")
    F.box("Side R In", "Right", "Box Front", "Back", "Toe Height", "Overall Height", mat="Carcass Material", visible="Show Carcass", label="side R")
    F.box("Side L In", "Side R In", "Box Front", "Back", "Toe Height", "Carcass Bottom Top", mat="Carcass Material", visible="Show Carcass", label="bottom")
    F.box("Side L In", "Side R In", "Back In", "Back", "Carcass Bottom Top", "Overall Height", mat="Carcass Material", visible="Show Carcass", label="back")
    F.box("Side L In", "Side R In", "Box Front", "Rail Back", "Rail Bottom", "Overall Height", mat="Carcass Material", visible="Show Carcass", label="top rail")
    F.box("Front L", "Front R", "Front", "Box Front", "Front Bottom", "F1 Top", mat="Front Material", visible="Show F1", label="front 1")
    F.box("Front L", "Front R", "Front", "Box Front", "F2 Bottom", "F2 Top", mat="Front Material", visible="Show F2", label="front 2")
    F.box("Front L", "Front R", "Front", "Box Front", "F3 Bottom", "F3 Top", mat="Front Material", visible="Show F3", label="front 3")
    F.box("Front L", "Split L", "Front", "Box Front", "Front Bottom", "Front Top", mat="Front Material", visible="Door Pair", label="door L")
    F.box("Split R", "Front R", "Front", "Box Front", "Front Bottom", "Front Top", mat="Front Material", visible="Door Pair", label="door R")
    rep["stage"] = "geometry"
    rep["flex"] = {}
    for tag, vals in (("3 drawers", {"Front 2": True, "Front 3": True, "Door Pair": False}),
                      ("2 drawers 36w", {"Overall Width": 36.0, "Front 3": False, "Front 1 Height": 8.0}),
                      ("door pair 33w", {"Overall Width": 33.0, "Door Pair": True}),
                      ("single door 12w", {"Overall Width": 12.0, "Door Pair": False, "Front 2": False, "Front 3": False}),
                      ("bad heights", {"Overall Width": 24.0, "Front 2": True, "Front 3": True, "Front 1 Height": 40.0, "Front 2 Height": 40.0}),
                      ("dw panel", {"Front 2": False, "Front 3": False, "Show Carcass": False, "Front 1 Height": 7.9, "Front 2 Height": 11.9}),
                      ("restore", {"Front 2": True, "Front 3": True, "Show Carcass": True, "Overall Width": 24.0})):
        rep["flex"][tag] = F.flex(vals)


def island_top(F, rep):
    F.setup(110.97, 49.0, 36.0)
    F.text("Description", "CLAUDE island counter - stone slab, waterfall legs, undermount sink cut-out")
    for n, v in (("Thickness", 2.3), ("Sink Cutout Center", 75.0), ("Cutout Width", 28.25), ("Cutout Depth", 18.0),
                 ("Cutout Front Offset", 4.75), ("Void Margin", 1.0)):
        F.length(n, v)
    F.yesno("Waterfall Left", False)
    F.yesno("Waterfall Right", True)
    F.material("Stone Material")
    F.length("Slab Bottom", formula="Overall Height - Thickness")
    F.length("Cut L", formula="Sink Cutout Center - Cutout Width / 2")
    F.length("Cut R", formula="Sink Cutout Center + Cutout Width / 2")
    F.length("Void Bottom", formula="Slab Bottom - Void Margin")
    F.length("Void Top", formula="Overall Height + Void Margin")
    F.doc.Regenerate()
    F.offset_plane("WF L In", "Left", "Thickness", 1, 0.5)
    F.offset_plane("WF R In", "Right", "Thickness", -1, 0.5)
    F.offset_plane("Cut L", "Left", "Cut L", 1, 1.0)
    F.offset_plane("Cut R", "Left", "Cut R", 1, 1.5)
    F.offset_plane("Cut Front", "Front", "Cutout Front Offset", 1, 0.5)
    F.offset_plane("Cut Back", "Cut Front", "Cutout Depth", 1, 1.0)
    F.box("Left", "Right", "Front", "Back", "Slab Bottom", "Overall Height", mat="Stone Material", label="slab")
    F.box("Left", "WF L In", "Front", "Back", 0.0, "Slab Bottom", mat="Stone Material", visible="Waterfall Left", label="waterfall L")
    F.box("WF R In", "Right", "Front", "Back", 0.0, "Slab Bottom", mat="Stone Material", visible="Waterfall Right", label="waterfall R")
    void = F.box("Cut L", "Cut R", "Cut Front", "Cut Back", "Void Bottom", "Void Top", void=True, label="sink void")
    # an API-made void does not cut by itself (slab volume unchanged, measured) and SolidSolidCutUtils refuses
    # ordinary family documents: combine slab + void (a GeometryCombination with a void is a cut)
    arr = DB.CombinableElementArray()
    arr.Append(F.solids[0][1])
    arr.Append(void)
    combo = str(F.doc.CombineElements(arr))
    F.doc.Regenerate()
    rep["stage"] = "geometry"
    rep["flex"] = {}
    for tag, vals in (("default", {}), ("102.5 x 54.5, both legs", {"Overall Width": 102.5, "Overall Depth": 54.5, "Waterfall Left": True, "Sink Cutout Center": 60.0}),
                      ("restore", {"Overall Width": 110.97, "Overall Depth": 49.0, "Waterfall Left": False, "Sink Cutout Center": 75.0})):
        rep["flex"][tag] = F.flex(vals)
        # the combined slab reports no solids in the family document; the cut is measured on a placed instance
        rep["flex"][tag]["combined"] = combo


def fluted_end_for(W, D, RIB=0.5, PITCH=1.0):
    """Outline W x D (inches) = core plus the front and back ribs; the end ribs stand outside the outline
    (X -RIB..0 on the left, W..W+RIB on the right), as build_island.py's fluted block did."""
    def fluted_end(F, rep):
        F.setup(W, D, 33.7, plan_params=False)
        F.text("Description", "CLAUDE fluted end block %.2f x %.2f in, 1/2 in ribs at 1 in pitch (plan size fixed per family)" % (W, D))
        F.yesno("Ribs Left End", True)
        F.yesno("Ribs Right End", False)
        F.material("Fluted Material")
        F.doc.Regenerate()
        F.solids.append(("core", F.box_xy(0.0, W, -D + RIB, -RIB, 0.0, "Overall Height", mat="Fluted Material")))
        n = 0
        u = 0.25
        while u + RIB <= W - 0.2:
            F.box_xy(u, u + RIB, -D, -D + RIB, 0.0, "Overall Height", mat="Fluted Material")
            F.box_xy(u, u + RIB, -RIB, 0.0, 0.0, "Overall Height", mat="Fluted Material")
            n += 1
            u += PITCH
        m = 0
        v = 0.25
        core_d = D - 2 * RIB
        while v + RIB <= core_d - 0.2:
            y0 = -D + RIB + v
            F.box_xy(-RIB, 0.0, y0, y0 + RIB, 0.0, "Overall Height", mat="Fluted Material", visible="Ribs Left End")
            F.box_xy(W, W + RIB, y0, y0 + RIB, 0.0, "Overall Height", mat="Fluted Material", visible="Ribs Right End")
            m += 1
            v += PITCH
        rep["ribs"] = {"front/back each": n, "end each": m}
        rep["stage"] = "geometry"
        rep["flex"] = {"height 30": F.flex({"Overall Height": 30.0}), "height 33.7": F.flex({"Overall Height": 33.7})}
    return fluted_end


build("CLAUDE_Base_Cabinet", base_cabinet)
build("CLAUDE_Island_Top", island_top)
for fw, fd in args.get("fluted_sizes", [[16.0, 44.0], [16.0, 38.5]]):
    build("CLAUDE_Fluted_End_%gx%g" % (fw, fd), fluted_end_for(float(fw), float(fd)))
result.update(report)
