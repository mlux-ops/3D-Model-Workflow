# -*- coding: utf-8 -*-
"""Diagnostic: why does the Shaded 3D export of the QA wall show no surface pattern lines?
Opens a COPY of the disposable QA project, makes an elevation and hidden-line/shaded 3D views
of the first wall, exports them, and records the pattern/material state. Writes
source/diag_pattern.json first; re-raises on error.

  pyrevit run <abs path to this file> --revit=2025 --purge
"""
import json
import math
import os
import shutil
import traceback

import clr
clr.AddReference('RevitAPI')
from Autodesk.Revit import DB
from System.Collections.Generic import List

RUN_DIR = os.path.normpath('E:/Claude/3D-Model-Workflow/.claude/worktrees/revit-porcelanosa-tile-materials-d54dfc/output/porcelanosa_touch_navy_3x12')
SRC = os.path.join(RUN_DIR, 'qa', 'TouchNavy_QA_DISPOSABLE_R2025.rvt')
COPY = os.path.join(RUN_DIR, 'qa', 'diag', 'TouchNavy_QA_DIAG_COPY.rvt')
R = {'stage': 'start', 'notes': []}


def dump():
    with open(os.path.join(RUN_DIR, 'source', 'diag_pattern.json'), 'w') as f:
        f.write(json.dumps(R, indent=2, default=str))


def name(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return None


def main():
    app = __revit__.Application
    if not os.path.isdir(os.path.dirname(COPY)):
        os.makedirs(os.path.dirname(COPY))
    shutil.copyfile(SRC, COPY)
    doc = app.OpenDocumentFile(COPY)
    walls = list(DB.FilteredElementCollector(doc).OfClass(DB.Wall))
    wall = sorted(walls, key=lambda w: w.Location.Curve.GetEndPoint(0).X)[0]
    wt = doc.GetElement(wall.GetTypeId())
    cs = wt.GetCompoundStructure()
    layers = []
    for i in range(cs.LayerCount):
        mid = cs.GetMaterialId(i)
        m = doc.GetElement(mid)
        layers.append({'i': i, 'function': str(cs.GetLayerFunction(i)), 'material': name(m),
                       'surface_fg_pattern': name(doc.GetElement(m.SurfaceForegroundPatternId)) if m else None,
                       'surface_fg_visible': getattr(m, 'SurfaceForegroundPatternVisible', 'n/a') if m else None})
    R['wall'] = {'id': wall.Id.Value, 'type': name(wt), 'layers': layers,
                 'orientation': [wall.Orientation.X, wall.Orientation.Y, wall.Orientation.Z]}
    dump()

    tx = DB.Transaction(doc, 'diag views')
    tx.Start()
    vft3 = [v for v in DB.FilteredElementCollector(doc).OfClass(DB.ViewFamilyType) if v.ViewFamily == DB.ViewFamily.ThreeDimensional][0]
    views = []
    for style, label in ((DB.DisplayStyle.HLR, 'hidden'), (DB.DisplayStyle.Shading, 'shaded'),
                         (DB.DisplayStyle.ShadingWithEdges, 'shaded_edges')):
        v = DB.View3D.CreateIsometric(doc, vft3.Id)
        v.Name = 'diag 3d ' + label
        f = DB.XYZ(0, 1, 0)
        v.SetOrientation(DB.ViewOrientation3D(DB.XYZ(4, -30, 3), DB.XYZ(0, 0, 1), f))
        v.DisplayStyle = style
        v.DetailLevel = DB.ViewDetailLevel.Fine
        box = DB.BoundingBoxXYZ()
        box.Min = DB.XYZ(-0.2, -1, -0.1)
        box.Max = DB.XYZ(8.2, 1, 6.1)
        v.SetSectionBox(box)
        views.append(v)
    # elevation of the wall from -Y
    vfte = [v for v in DB.FilteredElementCollector(doc).OfClass(DB.ViewFamilyType) if v.ViewFamily == DB.ViewFamily.Elevation][0]
    plan = [v for v in DB.FilteredElementCollector(doc).OfClass(DB.ViewPlan) if not v.IsTemplate][0]
    marker = DB.ElevationMarker.CreateElevationMarker(doc, vfte.Id, DB.XYZ(4, -6, 0), 50)
    for idx in range(4):
        try:
            ev = marker.CreateElevation(doc, plan.Id, idx)
            ev.Name = 'diag elev %d' % idx
            ev.DisplayStyle = DB.DisplayStyle.HLR
            ev.DetailLevel = DB.ViewDetailLevel.Fine
            ev.Scale = 10
            views.append(ev)
        except Exception as exc:
            R['notes'].append('elev %d: %s' % (idx, str(exc).splitlines()[0]))
    tx.Commit()
    R['stage'] = 'views'
    dump()
    ids = List[DB.ElementId]()
    for v in views:
        ids.Add(v.Id)
    o = DB.ImageExportOptions()
    o.ExportRange = DB.ExportRange.SetOfViews
    o.SetViewsAndSheets(ids)
    o.FilePath = os.path.join(RUN_DIR, 'qa', 'diag', 'diag')
    o.HLRandWFViewsFileType = DB.ImageFileType.PNG
    o.ShadowViewsFileType = DB.ImageFileType.PNG
    o.ZoomType = DB.ZoomFitType.FitToPage
    o.FitDirection = DB.FitDirectionType.Horizontal
    o.PixelSize = 1600
    doc.ExportImage(o)
    R['exports'] = sorted(os.listdir(os.path.join(RUN_DIR, 'qa', 'diag')))
    R['stage'] = 'done'
    dump()
    doc.Close(False)


try:
    main()
except Exception:
    R['error'] = traceback.format_exc()
    dump()
    raise
