# -*- coding: utf-8 -*-
"""Touch Navy 3x12 (L'Antic Colonial, SKU 100333142): build the Revit 2025 materials and the
model surface pattern in a DISPOSABLE project, save, reopen, read every setting back, and
export Realistic test views.

Run inside Revit 2025 through the pyRevit CLI (IronPython 2.7), a separate Revit instance:
  pyrevit run <absolute path to this file> --revit=2025 --purge

Materials (all four are deliverables):
  Touch Navy 3x12 Gloss - Flat                 Generic appearance, colour image + bump image
  Touch Navy 3x12 Gloss - Textured             Generic appearance, colour image + bump image
  Touch Navy 3x12 Gloss - Flat (PBR Normal)    PBR Opaque, colour image + normal map
  Touch Navy 3x12 Gloss - Textured (PBR Normal) PBR Opaque, colour image + normal map
All carry the model pattern TouchNavy_80x300_VerticalStack as surface foreground pattern.

Not done here: no ADSKLIB (Material Browser only, no API route), no Transfer Project
Standards, no ray-traced render. The JSON is written first and the error re-raised:
an exit code is not evidence.
"""
import json
import math
import os
import traceback

import clr
clr.AddReference('RevitAPI')
from Autodesk.Revit import DB
from System.Collections.Generic import List

# ---------------------------------------------------------------- job constants
SAMPLE_MM = (984.0, 1812.0)            # vertical stack: 12 pieces x 82 mm wide, 6 rows x 302 mm tall
MOD_MM = (82.0, 302.0)                 # module width x height, pieces standing
PATTERN_NAME = 'TouchNavy_80x300_VerticalStack'
GRAPHICS_RGB = (45, 64, 78)            # swatch median, sRGB
PATTERN_RGB = (125, 125, 125)        # mid grey: dark grey vanished on the navy shading (first run)
GLOSS = 0.92                           # Generic glossiness (gloss glaze, estimate)
BUMP_AMOUNT = 0.3                      # Generic bump amount; 0.5 read as hammered glints in Realistic (first run)
PBR_ROUGHNESS = 0.08                   # PBR Opaque roughness (gloss glaze, estimate)
PBR_F0 = 0.04                          # glaze, n about 1.5
MANUFACTURER = "L'Antic Colonial (Porcelanosa)"
MODEL = 'Touch Navy 3"x12" (80 x 300 mm), SKU 100333142'
URL = 'https://store.porcelanosa.com/us/touch-navy-3x12'

RUN_DIR_CANDIDATES = [
    'E:/Claude/3D-Model-Workflow/.claude/worktrees/revit-porcelanosa-tile-materials-d54dfc/output/porcelanosa_touch_navy_3x12',
    'E:/Claude/3D-Model-Workflow/output/porcelanosa_touch_navy_3x12',
]
RUN_DIR = None
for _candidate in RUN_DIR_CANDIDATES:
    if os.path.isfile(os.path.join(_candidate, 'source', 'build_maps.py')):
        RUN_DIR = os.path.normpath(_candidate)
        break
if RUN_DIR is None:
    raise RuntimeError('Run directory not found among: ' + ' | '.join(RUN_DIR_CANDIDATES))


def tex(kind, map_name):
    return os.path.join(RUN_DIR, 'textures', 'TouchNavy_' + kind + '_' + map_name + '.png')


VARIANTS = []
for _kind in ('Flat', 'Textured'):
    VARIANTS.append({'key': _kind.lower() + '_generic', 'kind': _kind, 'schema': 'generic',
                     'name': 'Touch Navy 3x12 Gloss - ' + _kind,
                     'color': tex(_kind, 'Color'), 'relief_map': tex(_kind, 'Bump16')})
    VARIANTS.append({'key': _kind.lower() + '_pbr', 'kind': _kind, 'schema': 'pbr',
                     'name': 'Touch Navy 3x12 Gloss - ' + _kind + ' (PBR Normal)',
                     'color': tex(_kind, 'Color'), 'relief_map': tex(_kind, 'Normal16_OpenGL')})

WALL_L_FT, WALL_H_FT, SPACING_FT = 8.0, 6.0, 12.0

REPORT = {'script': 'build_revit.py', 'run_dir': RUN_DIR, 'transfer_project_standards_used': False,
          'variants': {}, 'exports': {}, 'notes': [], 'stage': 'started'}


def out_path(*parts):
    target = os.path.normpath(os.path.join(RUN_DIR, *parts))
    if not target.startswith(RUN_DIR + os.sep):
        raise RuntimeError('Write path escapes the run directory: ' + target)
    parent = os.path.dirname(target)
    if not os.path.isdir(parent):
        os.makedirs(parent)
    return target


def checkpoint(stage):
    REPORT['stage'] = stage
    with open(out_path('source', 'revit_validation.json'), 'w') as handle:
        handle.write(json.dumps(REPORT, indent=2, default=str, sort_keys=True))


def element_name(element):
    try:
        return DB.Element.Name.GetValue(element)
    except Exception:
        param = element.get_Parameter(DB.BuiltInParameter.SYMBOL_NAME_PARAM)
        return param.AsString() if param else None


def library_asset(app, schema_name):
    for asset in app.GetAssets(DB.Visual.AssetType.Appearance):
        schema = asset.FindByName('BaseSchema')
        if schema is not None and schema.Value == schema_name:
            return asset
    raise RuntimeError(schema_name + ' appearance asset not found')


def set_doubles(prop, values):
    data = List[float]()
    for v in values:
        data.Add(float(v))
    prop.SetValueAsDoubles(data)


def set_texture_size(texture):
    for name, mm in (('texture_RealWorldScaleX', SAMPLE_MM[0]), ('texture_RealWorldScaleY', SAMPLE_MM[1])):
        sub = texture.FindByName(name)
        sub.Value = DB.UnitUtils.ConvertFromInternalUnits(mm / 304.8, sub.GetUnitTypeId())
    for name in ('texture_URepeat', 'texture_VRepeat'):
        texture.FindByName(name).Value = True
    for name in ('texture_RealWorldOffsetX', 'texture_RealWorldOffsetY'):
        texture.FindByName(name).Value = 0.0
    texture.FindByName('texture_WAngle').Value = 0.0


def clear_connection(prop):
    if prop.NumberOfConnectedProperties:
        prop.RemoveConnectedAsset()


def build_appearance(doc, app, cfg):
    log = {}
    schema = 'GenericSchema' if cfg['schema'] == 'generic' else 'PrismOpaqueSchema'
    element = DB.AppearanceAssetElement.Create(doc, cfg['name'], library_asset(app, schema))
    scope = DB.Visual.AppearanceAssetEditScope(doc)
    editable = scope.Start(element.Id)

    def assign(name, value):
        prop = editable.FindByName(name)
        clear_connection(prop)
        prop.Value = value
        log[name] = prop.Value

    def connect_bitmap(name, path):
        prop = editable.FindByName(name)
        clear_connection(prop)
        prop.AddConnectedAsset('UnifiedBitmap')
        bitmap = prop.GetSingleConnectedAsset()
        bitmap.FindByName('unifiedbitmap_Bitmap').Value = path
        set_texture_size(bitmap)
        log[name] = 'UnifiedBitmap <- ' + os.path.basename(path)

    if cfg['schema'] == 'generic':
        set_doubles(editable.FindByName('generic_diffuse'), [g / 255.0 for g in GRAPHICS_RGB] + [1.0])
        connect_bitmap('generic_diffuse', cfg['color'])
        assign('generic_glossiness', GLOSS)
        assign('generic_reflectivity_at_0deg', 0.06)
        assign('generic_reflectivity_at_90deg', 0.9)
        connect_bitmap('generic_bump_map', cfg['relief_map'])
        assign('generic_bump_amount', BUMP_AMOUNT)
    else:
        albedo = editable.FindByName('opaque_albedo')
        clear_connection(albedo)
        set_doubles(albedo, [1.0, 1.0, 1.0, 1.0])
        connect_bitmap('opaque_albedo', cfg['color'])
        assign('opaque_f0', PBR_F0)
        assign('surface_roughness', PBR_ROUGHNESS)
        assign('surface_anisotropy', 0.0)
        assign('opaque_translucency', False)
        assign('opaque_emission', False)
        clear_connection(editable.FindByName('surface_cutout'))
        normal = editable.FindByName('surface_normal')
        clear_connection(normal)
        normal.AddConnectedAsset('BumpMap')
        bump = normal.GetSingleConnectedAsset()
        bump.FindByName('bumpmap_Bitmap').Value = cfg['relief_map']
        bump.FindByName('bumpmap_Type').Value = 1
        bump.FindByName('bumpmap_NormalScale').Value = 1.0
        set_texture_size(bump)
        log['surface_normal'] = 'BumpMap(normal) <- ' + os.path.basename(cfg['relief_map'])
    scope.Commit(True)
    scope.Dispose()
    REPORT.setdefault('assignments', {})[cfg['key']] = log
    return element


def make_pattern(doc):
    fp = DB.FillPattern(PATTERN_NAME, DB.FillPatternTarget.Model, DB.FillPatternHostOrientation.ToHost)
    g1 = DB.FillGrid()
    g1.Angle = 0.0
    g1.Origin = DB.UV(0, 0)
    g1.Offset = MOD_MM[1] / 304.8
    g1.Shift = 0.0
    g2 = DB.FillGrid()
    g2.Angle = math.pi / 2.0
    g2.Origin = DB.UV(0, 0)
    g2.Offset = MOD_MM[0] / 304.8          # continuous vertical joints every 82 mm
    g2.Shift = 0.0
    grids = List[DB.FillGrid]()
    grids.Add(g1)
    grids.Add(g2)
    fp.SetFillGrids(grids)
    return DB.FillPatternElement.Create(doc, fp)


def build_material(doc, app, cfg, pattern):
    appearance = build_appearance(doc, app, cfg)
    material = doc.GetElement(DB.Material.Create(doc, cfg['name']))
    material.AppearanceAssetId = appearance.Id
    material.MaterialClass = 'Ceramic'
    material.MaterialCategory = 'Ceramic'
    material.Color = DB.Color(*GRAPHICS_RGB)
    material.Shininess = 100
    material.Smoothness = 90
    material.UseRenderAppearanceForShading = False
    material.SurfaceForegroundPatternId = pattern.Id
    material.SurfaceForegroundPatternColor = DB.Color(*PATTERN_RGB)
    desc = ('Touch Navy gloss ceramic wall tile, ' + cfg['kind'].lower() + ' pieces, 80 x 300 mm, '
            '2 mm joint (assumed), vertical stack (pieces standing). Texture Sample Size 984 mm wide x 1812 mm tall.')
    for key, value in [(DB.BuiltInParameter.ALL_MODEL_DESCRIPTION, desc),
                       (DB.BuiltInParameter.ALL_MODEL_MANUFACTURER, MANUFACTURER),
                       (DB.BuiltInParameter.ALL_MODEL_MODEL, MODEL),
                       (DB.BuiltInParameter.ALL_MODEL_URL, URL),
                       (DB.BuiltInParameter.ALL_MODEL_INSTANCE_COMMENTS,
                        'Maps: ' + os.path.basename(cfg['color']) + ', ' + os.path.basename(cfg['relief_map']))]:
        param = material.get_Parameter(key)
        if param and not param.IsReadOnly:
            param.Set(value)
        else:
            REPORT['notes'].append('identity param not set: ' + str(key))
    return material


def read_texture(texture, bitmap_key):
    out = {'schema': texture.FindByName('BaseSchema').Value, 'path': texture.FindByName(bitmap_key).Value}
    for name, label in [('texture_RealWorldScaleX', 'size_x_mm'), ('texture_RealWorldScaleY', 'size_y_mm')]:
        sub = texture.FindByName(name)
        out[label] = round(DB.UnitUtils.ConvertToInternalUnits(sub.Value, sub.GetUnitTypeId()) * 304.8, 3)
    out['u_repeat'] = texture.FindByName('texture_URepeat').Value
    out['v_repeat'] = texture.FindByName('texture_VRepeat').Value
    out['rotation_deg'] = texture.FindByName('texture_WAngle').Value
    out['file_exists'] = os.path.isfile(out['path'])
    return out


def read_back(doc, cfg):
    material = None
    for candidate in DB.FilteredElementCollector(doc).OfClass(DB.Material):
        if element_name(candidate) == cfg['name']:
            material = candidate
            break
    if material is None:
        raise RuntimeError('Material missing after reopen: ' + cfg['name'])
    asset = doc.GetElement(material.AppearanceAssetId).GetRenderingAsset()
    pat = doc.GetElement(material.SurfaceForegroundPatternId)
    rec = {'material_name': cfg['name'], 'material_class': material.MaterialClass,
           'schema': asset.FindByName('BaseSchema').Value,
           'graphics_rgb': [material.Color.Red, material.Color.Green, material.Color.Blue],
           'surface_pattern': element_name(pat) if pat else None,
           'surface_pattern_is_model': bool(pat) and pat.GetFillPattern().Target == DB.FillPatternTarget.Model,
           'manufacturer': (material.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MANUFACTURER) or None) and
           material.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MANUFACTURER).AsString(),
           'color_bitmap': None, 'relief': None}
    if cfg['schema'] == 'generic':
        d = asset.FindByName('generic_diffuse')
        if d.NumberOfConnectedProperties:
            rec['color_bitmap'] = read_texture(d.GetSingleConnectedAsset(), 'unifiedbitmap_Bitmap')
        b = asset.FindByName('generic_bump_map')
        if b.NumberOfConnectedProperties:
            rec['relief'] = read_texture(b.GetSingleConnectedAsset(), 'unifiedbitmap_Bitmap')
        rec['generic_bump_amount'] = asset.FindByName('generic_bump_amount').Value
        rec['generic_glossiness'] = asset.FindByName('generic_glossiness').Value
    else:
        d = asset.FindByName('opaque_albedo')
        if d.NumberOfConnectedProperties:
            rec['color_bitmap'] = read_texture(d.GetSingleConnectedAsset(), 'unifiedbitmap_Bitmap')
        n = asset.FindByName('surface_normal')
        if n.NumberOfConnectedProperties:
            bump = n.GetSingleConnectedAsset()
            rec['relief'] = read_texture(bump, 'bumpmap_Bitmap')
            rec['relief']['bumpmap_Type'] = bump.FindByName('bumpmap_Type').Value
            rec['relief']['bumpmap_NormalScale'] = bump.FindByName('bumpmap_NormalScale').Value
        rec['surface_roughness'] = asset.FindByName('surface_roughness').Value
        rec['opaque_f0'] = asset.FindByName('opaque_f0').Value

    def same(a, b):
        return os.path.normcase(os.path.normpath(a)) == os.path.normcase(os.path.normpath(b))

    def size_ok(e):
        return abs(e['size_x_mm'] - SAMPLE_MM[0]) < 0.05 and abs(e['size_y_mm'] - SAMPLE_MM[1]) < 0.05

    c, r = rec['color_bitmap'], rec['relief']
    gates = {
        'schema': rec['schema'] == ('GenericSchema' if cfg['schema'] == 'generic' else 'PrismOpaqueSchema'),
        'class_ceramic': rec['material_class'] == 'Ceramic',
        'surface_model_pattern': rec['surface_pattern'] == PATTERN_NAME and rec['surface_pattern_is_model'],
        'color_bound': bool(c) and same(c['path'], cfg['color']) and c['file_exists'],
        'color_sample_size': bool(c) and size_ok(c) and c['u_repeat'] and c['v_repeat'],
        'relief_bound': bool(r) and same(r['path'], cfg['relief_map']) and r['file_exists'],
        'relief_sample_size': bool(r) and size_ok(r) and r['u_repeat'] and r['v_repeat'],
    }
    if cfg['schema'] == 'pbr':
        gates['relief_is_normal'] = bool(r) and r.get('bumpmap_Type') == 1
    else:
        gates['bump_amount'] = abs(rec['generic_bump_amount'] - BUMP_AMOUNT) < 1e-6
    rec['gates'] = gates
    rec['pass'] = all(gates.values())
    return rec


def read_pattern(doc):
    for fpe in DB.FilteredElementCollector(doc).OfClass(DB.FillPatternElement):
        if element_name(fpe) == PATTERN_NAME:
            fp = fpe.GetFillPattern()
            grids = []
            for g in fp.GetFillGrids():
                grids.append({'angle_deg': round(math.degrees(g.Angle), 6),
                              'origin_mm': [round(g.Origin.U * 304.8, 4), round(g.Origin.V * 304.8, 4)],
                              'offset_mm': round(g.Offset * 304.8, 4), 'shift_mm': round(g.Shift * 304.8, 4),
                              'segments_mm': [round(s * 304.8, 4) for s in g.GetSegments()]})
            ok = (fp.Target == DB.FillPatternTarget.Model and len(grids) == 2
                  and grids[0]['angle_deg'] == 0 and abs(grids[0]['offset_mm'] - 302) < 1e-3
                  and abs(grids[1]['angle_deg'] - 90) < 1e-4 and abs(grids[1]['offset_mm'] - 82) < 1e-3
                  and abs(grids[1]['shift_mm']) < 1e-3 and grids[1]['segments_mm'] == [])
            return {'name': PATTERN_NAME, 'target_model': fp.Target == DB.FillPatternTarget.Model,
                    'grids': grids, 'matches_pat_file': ok}
    return {'name': PATTERN_NAME, 'missing': True, 'matches_pat_file': False}


def set_light(views, azimuth_deg, altitude_deg, label):
    log = []
    for view in views:
        entry = {'view': view.Name}
        try:
            s = view.SunAndShadowSettings
            s.SunAndShadowType = DB.SunAndShadowType.Lighting
            s.RelativeToView = True
            s.Azimuth = math.radians(azimuth_deg)
            s.Altitude = math.radians(altitude_deg)
            entry['azimuth_deg'] = round(math.degrees(s.Azimuth), 3)
            entry['altitude_deg'] = round(math.degrees(s.Altitude), 3)
        except Exception as exc:
            entry['error'] = str(exc).splitlines()[0][:200]
        log.append(entry)
    REPORT['notes'].append({'light_' + label: log})


def export_views(doc, views, prefix):
    ids = List[DB.ElementId]()
    for view in views:
        ids.Add(view.Id)
    options = DB.ImageExportOptions()
    options.ExportRange = DB.ExportRange.SetOfViews
    options.SetViewsAndSheets(ids)
    options.FilePath = out_path('qa', prefix)
    options.HLRandWFViewsFileType = DB.ImageFileType.PNG
    options.ShadowViewsFileType = DB.ImageFileType.PNG
    options.ImageResolution = DB.ImageResolution.DPI_150
    options.ZoomType = DB.ZoomFitType.FitToPage
    options.FitDirection = DB.FitDirectionType.Horizontal
    options.PixelSize = 1600
    doc.ExportImage(options)


def main():
    app = __revit__.Application
    REPORT['revit_version'] = app.VersionNumber
    REPORT['revit_build'] = app.VersionBuild
    for cfg in VARIANTS:
        for key in ('color', 'relief_map'):
            if not os.path.isfile(cfg[key]):
                raise RuntimeError('Map missing, run build_maps.py first: ' + cfg[key])

    doc = app.NewProjectDocument(DB.UnitSystem.Imperial)
    tx = DB.Transaction(doc, 'Touch Navy QA')
    tx.Start()
    level = DB.FilteredElementCollector(doc).OfClass(DB.Level).FirstElement()
    base_type = None
    for wall_type in DB.FilteredElementCollector(doc).OfClass(DB.WallType):
        if wall_type.Kind == DB.WallKind.Basic:
            base_type = wall_type
            break
    if base_type is None:
        raise RuntimeError('No basic wall type in the default project')
    pattern = make_pattern(doc)

    walls = {}
    for i, cfg in enumerate(VARIANTS):
        material = build_material(doc, app, cfg, pattern)
        wtype = base_type.Duplicate('QA Touch ' + cfg['key'])
        wtype.SetCompoundStructure(DB.CompoundStructure.CreateSingleLayerCompoundStructure(
            DB.MaterialFunctionAssignment.Finish1, 10.0 / 304.8, material.Id))
        x = i * SPACING_FT
        line = DB.Line.CreateBound(DB.XYZ(x, 0, 0), DB.XYZ(x + WALL_L_FT, 0, 0))
        walls[cfg['key']] = DB.Wall.Create(doc, line, wtype.Id, level.Id, WALL_H_FT, 0.0, False, False)
    doc.Regenerate()

    view_type = None
    for candidate in DB.FilteredElementCollector(doc).OfClass(DB.ViewFamilyType):
        if candidate.ViewFamily == DB.ViewFamily.ThreeDimensional:
            view_type = candidate
            break
    all_ids = [w.Id for w in walls.values()]

    def make_view(name, key, forward, style, half=False):
        i = [c['key'] for c in VARIANTS].index(key)
        view = DB.View3D.CreateIsometric(doc, view_type.Id)
        view.Name = name
        length = math.sqrt(sum(c * c for c in forward))
        f = DB.XYZ(forward[0] / length, forward[1] / length, forward[2] / length)
        right = f.CrossProduct(DB.XYZ.BasisZ).Normalize()
        up = right.CrossProduct(f).Normalize()
        centre = DB.XYZ(i * SPACING_FT + WALL_L_FT / 2.0, 0.0, WALL_H_FT / 2.0)
        view.SetOrientation(DB.ViewOrientation3D(centre - f.Multiply(30.0), up, f))
        view.DisplayStyle = style
        view.DetailLevel = DB.ViewDetailLevel.Fine
        hide = List[DB.ElementId]()
        for eid in all_ids:
            if eid != walls[key].Id and doc.GetElement(eid).CanBeHidden(view):
                hide.Add(eid)
        if hide.Count:
            view.HideElements(hide)
        for category in (DB.BuiltInCategory.OST_Levels, DB.BuiltInCategory.OST_Grids, DB.BuiltInCategory.OST_SectionBox):
            try:
                view.SetCategoryHidden(DB.ElementId(category), True)
            except Exception as exc:
                REPORT['notes'].append('category hide failed: ' + str(exc).splitlines()[0][:120])
        x0 = i * SPACING_FT
        box = DB.BoundingBoxXYZ()
        # close-up box: 2 ft x 1.5 ft of wall, so pieces and relief are large in the export
        if half:
            box.Min = DB.XYZ(x0 + 3.0, -1.0, 2.25)
            box.Max = DB.XYZ(x0 + 5.0, 1.0, 3.75)
        else:
            box.Min = DB.XYZ(x0 - 0.2, -1.0, -0.1)
            box.Max = DB.XYZ(x0 + WALL_L_FT + 0.2, 1.0, WALL_H_FT + 0.1)
        view.SetSectionBox(box)
        view.IsSectionBoxActive = True
        return view

    # wall runs along +X, exterior face toward -Y; look from -Y toward +Y
    views = []
    for cfg in VARIANTS:
        views.append(make_view('full ' + cfg['key'], cfg['key'], (0.0, 1.0, 0.0), DB.DisplayStyle.Realistic))
        views.append(make_view('close ' + cfg['key'], cfg['key'], (0.0, 1.0, 0.0), DB.DisplayStyle.Realistic, True))
        views.append(make_view('oblique ' + cfg['key'], cfg['key'], (0.8, 1.0, -0.1), DB.DisplayStyle.Realistic, True))
    views.append(make_view('pattern shaded flat_generic', 'flat_generic', (0.0, 1.0, 0.0), DB.DisplayStyle.Shading, True))
    set_light(views, 180.0, 15.0, 'grazing')
    tx.Commit()
    checkpoint('built')

    rvt = out_path('qa', 'TouchNavy_QA_DISPOSABLE_R2025.rvt')
    save = DB.SaveAsOptions()
    save.OverwriteExistingFile = True
    doc.SaveAs(rvt, save)
    checkpoint('saved')
    try:
        export_views(doc, views, 'grazing')
        REPORT['exports']['grazing'] = 'exported'
    except Exception:
        REPORT['exports']['grazing'] = 'FAILED ' + traceback.format_exc().splitlines()[-1]
    checkpoint('exported')
    doc.Save()
    doc.Close(False)

    doc = app.OpenDocumentFile(rvt)
    REPORT['reopened'] = True
    REPORT['rvt_path'] = rvt
    REPORT['project_warnings'] = [w.GetDescriptionText() for w in doc.GetWarnings()]
    REPORT['pattern'] = read_pattern(doc)
    for cfg in VARIANTS:
        REPORT['variants'][cfg['key']] = read_back(doc, cfg)
    doc.Close(False)

    REPORT['qa_images'] = sorted(n for n in os.listdir(os.path.join(RUN_DIR, 'qa')) if n.lower().endswith('.png'))
    REPORT['adsklib'] = {'status': 'PENDING', 'reason': 'Material Browser export only; no Revit API route.'}
    failed = dict((k, sorted(n for n, ok in v['gates'].items() if not ok)) for k, v in REPORT['variants'].items())
    REPORT['failed_gates'] = failed
    REPORT['zero_project_warnings'] = not REPORT['project_warnings']
    REPORT['revit_pass'] = all(v['pass'] for v in REPORT['variants'].values()) and REPORT['pattern']['matches_pat_file']
    checkpoint('complete')
    if not REPORT['revit_pass']:
        raise RuntimeError('Gate failures: ' + json.dumps(failed) + ' pattern ok=' + str(REPORT['pattern']['matches_pat_file']))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        REPORT['error'] = traceback.format_exc()
        try:
            checkpoint('failed')
        finally:
            raise
