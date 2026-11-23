# -*- coding: utf-8 -*-
"""IronPython 2.7, runs inside Revit 2025 via `pyrevit run` (new Revit process).

Fixes the load error
  shared parameter "2ec69171-2ed7-43a5-bee7-c504ed385854" cannot be added with name
  "Weight Net (Kg)" and type "Text" because it conflicts with the existing name
  "Weight Net (Kg)" and type "Number"
in the two AXOR Universal Rectangular RFAs. The family's shared parameter keeps its
name and GUID but becomes Number (matching the project), with the numeric value kept.
If Revit refuses a shared Number parameter, the script falls back to a non-shared
Number family parameter and records that in the report.
Sources in Downloads are only opened (never saved over); fixed copies go to OUT.
Test: a disposable project owns GUID 2ec69171 as Number; the ORIGINAL family is loaded
as a control (must fail), then the fixed copy (must load).
"""
import clr
import json
import os
import time
import traceback

clr.AddReference('RevitAPI')
clr.AddReference('RevitAPIUI')
from Autodesk.Revit.DB import (Transaction, SaveAsOptions, SpecTypeId, BuiltInCategory,
                               IFamilyLoadOptions, FamilySource, Family,
                               FilteredElementCollector)

PARAM = 'Weight Net (Kg)'
GUID = '2ec69171-2ed7-43a5-bee7-c504ed385854'
SRC_DIR = r'C:\Users\cowey\Downloads'
SOURCES = [
    r'F:\My Drive\Folders\BIMObjects\Sanitary_Accessories_AXOR_42644CHN-AXOR-Universal-Rectangular-Shel.rfa',
]
if os.environ.get('AXOR_SOURCES'):
    SOURCES = [x for x in os.environ['AXOR_SOURCES'].split(';') if x]
TEMPLATE = r'C:\ProgramData\Autodesk\RVT 2025\Templates\English-Imperial\Default-Multi-discipline.rte'


def find_root():
    env = os.environ.get('AXOR_FIX_ROOT')
    cands = [env] if env else []
    cands.append(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\rfa-error-fixes-28b707')
    for c in cands:
        if c and os.path.isfile(os.path.join(c, 'AGENTS.md')):
            return c, ('env' if c == env else 'candidate')
    raise Exception('repo root with AGENTS.md not found')


ROOT, ROOT_SRC = find_root()
BASE = os.path.join(ROOT, 'output', 'axor-weight-param-fix')
OUT = os.path.join(BASE, 'fixed')
LOGS = os.path.join(BASE, 'logs')
for d in (OUT, LOGS):
    if not os.path.isdir(d):
        os.makedirs(d)


def out_path(p):
    full = os.path.abspath(p)
    if not full.lower().startswith(os.path.abspath(BASE).lower() + os.sep):
        raise Exception('write outside run dir refused: ' + full)
    return full


STAMP = time.strftime('%Y%m%d-%H%M%S')
REPORT = {'repo_root': ROOT, 'repo_root_source': ROOT_SRC, 'stage': 'start', 'families': [],
          'project_test': {}, 'dialogs': [], 'technical_pass': False,
          'visual_verdict': 'PENDING REVIEWER', 'error': None}


def checkpoint(stage):
    REPORT['stage'] = stage
    for p in (os.path.join(BASE, 'validation.json'),
              os.path.join(LOGS, 'validation-%s.json' % STAMP)):
        with open(out_path(p), 'w') as f:
            json.dump(REPORT, f, indent=1, sort_keys=True)


def spec_of(p):
    return p.Definition.GetDataType().TypeId


def describe_params(fm):
    rows = []
    for p in fm.Parameters:
        row = {'name': p.Definition.Name, 'shared': bool(p.IsShared),
               'instance': bool(p.IsInstance), 'data_type': spec_of(p)}
        if p.IsShared:
            row['guid'] = str(p.GUID)
        rows.append(row)
    return rows


def parse_num(s):
    try:
        return float(str(s).strip().replace(',', ''))
    except Exception:
        return None


def read_values(doc, fm, p, as_text):
    vals = {}
    tx = Transaction(doc, 'read values')
    tx.Start()
    try:
        for t in fm.Types:
            fm.CurrentType = t
            vals[t.Name] = t.AsString(p) if as_text else t.AsDouble(p)
    finally:
        tx.RollBack()
    return vals


def make_shared_file():
    sp = out_path(os.path.join(LOGS, 'test_shared_params_%s.txt' % STAMP))
    with open(sp, 'w') as f:
        f.write('# This is a Revit shared parameter file.\n# Do not edit manually.\n'
                '*META\tVERSION\tMINVERSION\nMETA\t2\t1\n*GROUP\tID\tNAME\nGROUP\t1\tData\n'
                '*PARAM\tGUID\tNAME\tDATATYPE\tDATATYPE_COMMENT\tGROUP\tVISIBLE\tDESCRIPTION'
                '\tUSERMODIFIABLE\tHIDEWHENNOVALUE\n'
                'PARAM\t%s\t%s\tNUMBER\t\t1\t1\t\t1\t0\n' % (GUID, PARAM))
    return sp


def fix_family(app, src_name, ext_def):
    rec = {'source': src_name}
    REPORT['families'].append(rec)
    src = os.path.join(SRC_DIR, src_name)
    rec['source_path'] = src
    rec['source_bytes'] = os.path.getsize(src)
    doc = app.OpenDocumentFile(src)
    try:
        fm = doc.FamilyManager
        rec['category'] = doc.OwnerFamily.FamilyCategory.Name
        rec['nested_families'] = [f.Name for f in FilteredElementCollector(doc).OfClass(Family)]
        rec['params_before'] = describe_params(fm)
        fp = [p for p in fm.Parameters if p.Definition.Name == PARAM][0]
        rec['before'] = {'shared': bool(fp.IsShared), 'guid': str(fp.GUID) if fp.IsShared else None,
                         'data_type': spec_of(fp), 'instance': bool(fp.IsInstance)}
        rec['guid_matches_error'] = (rec['before']['guid'] == GUID)
        vals = read_values(doc, fm, fp, True)
        rec['values_before'] = vals
        nums = dict((k, parse_num(v)) for k, v in vals.items())
        rec['unparseable_values'] = [k for k, v in nums.items() if v is None]
        group = fp.Definition.GetGroupTypeId()
        inst = bool(fp.IsInstance)
        rec['mode'] = 'shared_number'
        tx = Transaction(doc, 'Weight Net (Kg) Text -> Number')
        tx.Start()
        try:
            fm.RemoveParameter(fp)
            try:
                newp = fm.AddParameter(ext_def, group, inst)
            except Exception as e:
                rec['mode'] = 'nonshared_number_fallback'
                rec['shared_add_error'] = str(e)
                newp = fm.AddParameter(PARAM, group, SpecTypeId.Number, inst)
            for t in fm.Types:
                fm.CurrentType = t
                v = nums.get(t.Name)
                if v is not None:
                    fm.Set(newp, v)
            st = tx.Commit()
            if st.ToString() != 'Committed':
                raise Exception('transaction status ' + st.ToString())
        except Exception:
            if tx.GetStatus().ToString() == 'Started':
                tx.RollBack()
            raise
        so = SaveAsOptions()
        so.OverwriteExistingFile = False
        dst = out_path(os.path.join(OUT, os.path.basename(src_name)))
        if os.path.exists(dst):
            dst = out_path(os.path.join(OUT, STAMP + '__' + os.path.basename(src_name)))
        doc.SaveAs(dst, so)
        rec['saved'] = dst
        rec['saved_bytes'] = os.path.getsize(dst)
    finally:
        doc.Close(False)
    d2 = app.OpenDocumentFile(rec['saved'])
    try:
        fm2 = d2.FamilyManager
        rec['params_after'] = describe_params(fm2)
        hits = [p for p in fm2.Parameters if p.Definition.Name == PARAM]
        rec['after'] = [{'shared': bool(p.IsShared), 'guid': str(p.GUID) if p.IsShared else None,
                         'data_type': spec_of(p), 'instance': bool(p.IsInstance)} for p in hits]
        rec['values_after'] = read_values(d2, fm2, hits[0], False)
        want_shared = (rec['mode'] == 'shared_number')
        rec['reopen_ok'] = (len(hits) == 1 and spec_of(hits[0]) == SpecTypeId.Number.TypeId and
                            bool(hits[0].IsShared) == want_shared and
                            (not want_shared or str(hits[0].GUID) == GUID) and
                            not rec['unparseable_values'])
        before_other = sorted((r['name'], r.get('guid')) for r in rec['params_before']
                              if r['shared'] and r['name'] != PARAM)
        after_other = sorted((r['name'], r.get('guid')) for r in rec['params_after']
                             if r['shared'] and r['name'] != PARAM)
        rec['other_shared_unchanged'] = (before_other == after_other)
    finally:
        d2.Close(False)
    checkpoint('family:' + src_name)


class _Opts(IFamilyLoadOptions):
    def OnFamilyFound(self, familyInUse, overwriteParameterValues):
        overwriteParameterValues.Value = True
        return True

    def OnSharedFamilyFound(self, sharedFamily, familyInUse, source, overwriteParameterValues):
        overwriteParameterValues.Value = True
        source.Value = FamilySource.Family
        return True


def on_dialog(sender, args):
    try:
        REPORT['dialogs'].append({'id': str(args.DialogId), 'message': str(getattr(args, 'Message', ''))})
        args.OverrideResult(1)
    except Exception:
        pass


def on_failures(sender, args):
    try:
        fa = args.GetFailuresAccessor()
        for m in fa.GetFailureMessages():
            REPORT.setdefault('failures', []).append(
                {'severity': str(m.GetSeverity()), 'text': m.GetDescriptionText()})
    except Exception as e:
        REPORT.setdefault('failures', []).append({'handler_error': str(e)})


def stock_family():
    root = r'C:\ProgramData\Autodesk\RVT 2025\Libraries\English-Imperial\US\Structural Precast'
    for dp, dn, fn in os.walk(root):
        for f in sorted(fn):
            if f.lower().endswith('.rfa'):
                return os.path.join(dp, f)
    return None


def count_families(doc):
    return sorted(f.Name for f in FilteredElementCollector(doc).OfClass(Family))


def try_load(doc, path):
    r = {'path': path, 'loaded': False, 'error': None}
    n0 = len(REPORT['dialogs'])
    before = count_families(doc)
    r['count_before'] = len(before)
    fam = clr.Reference[Family]()
    try:
        r['loaded'] = bool(doc.LoadFamily(path, fam))
        r['family_name'] = fam.Value.Name if fam.Value is not None else None
    except Exception as e:
        r['error'] = str(e)
    if not r['loaded']:
        # second route: the family document loads itself into the project (raises with text)
        r['doc_load_route'] = {'loaded': False, 'error': None}
        fdoc = None
        try:
            fdoc = REVIT_APP.OpenDocumentFile(path)
            lf = fdoc.LoadFamily(doc)
            r['doc_load_route']['loaded'] = lf is not None
            r['doc_load_route']['family_name'] = lf.Name if lf is not None else None
            r['loaded'] = lf is not None
            r['family_name'] = lf.Name if lf is not None else None
        except Exception as e:
            r['doc_load_route']['error'] = str(e)
            r['error'] = str(e)
        finally:
            if fdoc is not None:
                fdoc.Close(False)
    after = count_families(doc)
    r['count_after'] = len(after)
    r['new_families'] = [n for n in after if n not in before]
    r['dialogs'] = REPORT['dialogs'][n0:]
    return r


def project_test(app, sp):
    pt = REPORT['project_test']
    doc = app.NewProjectDocument(TEMPLATE)
    try:
        ext = app.OpenSharedParameterFile().Groups.get_Item('Data').Definitions.get_Item(PARAM)
        cats = app.Create.NewCategorySet()
        for bic in (BuiltInCategory.OST_GenericModel, BuiltInCategory.OST_PlumbingFixtures,
                    BuiltInCategory.OST_SpecialityEquipment, BuiltInCategory.OST_LightingFixtures):
            cats.Insert(doc.Settings.Categories.get_Item(bic))
        tx = Transaction(doc, 'bind test param')
        tx.Start()
        pt['bound'] = bool(doc.ParameterBindings.Insert(ext, app.Create.NewInstanceBinding(cats)))
        tx.Commit()
        pt['project_param'] = {'name': PARAM, 'guid': GUID, 'data_type': 'Number'}
        sf = stock_family()
        pt['sanity'] = try_load(doc, sf) if sf else None
        if sf:
            pt['sanity']['family'] = sf
        pt['controls'] = []
        pt['fixed'] = []
        for rec in REPORT['families']:
            c = try_load(doc, rec['source_path'])
            c['family'] = rec['source']
            c['expected'] = 'fail (conflict)'
            pt['controls'].append(c)
        for rec in REPORT['families']:
            r = try_load(doc, rec['saved'])
            r['family'] = rec['source']
            r['expected'] = 'load'
            pt['fixed'].append(r)
    finally:
        doc.Close(False)


def main():
    uiapp = __revit__
    global REVIT_APP
    app = uiapp.Application
    REVIT_APP = app
    REPORT['revit_version'] = app.VersionNumber
    REPORT['revit_build'] = app.VersionBuild
    REPORT['revit_process_id'] = os.getpid()
    checkpoint('init')
    uiapp.DialogBoxShowing += on_dialog
    app.FailuresProcessing += on_failures
    prev = app.SharedParametersFilename
    sp = make_shared_file()
    app.SharedParametersFilename = sp
    try:
        ext = app.OpenSharedParameterFile().Groups.get_Item('Data').Definitions.get_Item(PARAM)
        for s in SOURCES:
            fix_family(app, s, ext)
        project_test(app, sp)
    finally:
        app.SharedParametersFilename = prev or ''
        uiapp.DialogBoxShowing -= on_dialog
        app.FailuresProcessing -= on_failures
    pt = REPORT['project_test']
    REPORT['technical_pass'] = bool(
        len(REPORT['families']) == len(SOURCES) and
        all(f['reopen_ok'] and f['other_shared_unchanged'] for f in REPORT['families']) and
        pt.get('bound') and
        len(pt['controls']) == len(SOURCES) and
        all((not c['loaded']) for c in pt['controls']) and
        len(pt['fixed']) == len(SOURCES) and
        all(r['loaded'] and not r['error'] and r.get('family_name') for r in pt['fixed']))
    checkpoint('complete')


try:
    main()
except Exception:
    REPORT['error'] = traceback.format_exc()
    checkpoint(REPORT.get('stage', 'unknown') + ':error')
    raise
