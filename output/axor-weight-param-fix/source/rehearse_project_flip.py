# -*- coding: utf-8 -*-
"""IronPython 2.7 via `pyrevit run` (new Revit process). Rehearses, in a disposable project,
flipping a project's shared parameter 2ec69171 "Weight Net (Kg)" from Number back to Text:
load Number copies -> delete the SharedParameterElement -> reload Text originals.
Never touches a real project. Report: output/axor-weight-param-fix/rehearsal.json
"""
import clr
import json
import os
import time
import traceback

clr.AddReference('RevitAPI')
from Autodesk.Revit.DB import (Transaction, SharedParameterElement, IFamilyLoadOptions, FamilySource,
                               Family, FilteredElementCollector)
from System import Guid

GUID = '2ec69171-2ed7-43a5-bee7-c504ed385854'
PARAM = 'Weight Net (Kg)'
ROOT = r'E:\Claude\3D-Model-Workflow\.claude\worktrees\rfa-error-fixes-28b707'
BASE = os.path.join(ROOT, 'output', 'axor-weight-param-fix')
FIXED = os.path.join(BASE, 'fixed')
DL = r'C:\Users\cowey\Downloads'
TEMPLATE = r'C:\ProgramData\Autodesk\RVT 2025\Templates\English-Imperial\Default-Multi-discipline.rte'
NUM_SOAP = os.path.join(FIXED, '16__Sanitary_Accessories_AXOR_42605XXX-AXOR-Universal-Rectangular-Soap_rfa.rfa')
NUM_TOWEL = os.path.join(FIXED, '16__Sanitary_Accessories_AXOR_42626XXX-AXOR-Universal-Rectangular-Towe_rfa.rfa')
NUM_TOILET = os.path.join(FIXED, '16__Sanitary_Toilet-Accessories_AXOR_42656XXX-AXOR-Universal-Rectangular-Toil_rfa.rfa')
TXT_SOAP = os.path.join(DL, '16__Sanitary_Accessories_AXOR_42605XXX-AXOR-Universal-Rectangular-Soap_rfa.rfa')
TXT_TOWEL = os.path.join(DL, '16__Sanitary_Accessories_AXOR_42626XXX-AXOR-Universal-Rectangular-Towe_rfa.rfa')

R = {'steps': [], 'failures': [], 'error': None, 'stage': 'start'}
OUT = os.path.join(BASE, 'rehearsal.json')


def save(stage):
    R['stage'] = stage
    with open(OUT, 'w') as f:
        json.dump(R, f, indent=1, sort_keys=True)


def on_failures(sender, args):
    try:
        for m in args.GetFailuresAccessor().GetFailureMessages():
            R['failures'].append({'severity': str(m.GetSeverity()), 'text': m.GetDescriptionText()})
    except Exception as e:
        R['failures'].append({'handler_error': str(e)})


class Opts(IFamilyLoadOptions):
    def OnFamilyFound(self, familyInUse, overwriteParameterValues):
        overwriteParameterValues.Value = True
        return True

    def OnSharedFamilyFound(self, sharedFamily, familyInUse, source, overwriteParameterValues):
        overwriteParameterValues.Value = True
        source.Value = FamilySource.Family
        return True


def spe_state(doc):
    spe = SharedParameterElement.Lookup(doc, Guid(GUID))
    if spe is None:
        return None
    d = spe.GetDefinition()
    return {'id': spe.Id.IntegerValue if hasattr(spe.Id, 'IntegerValue') else str(spe.Id),
            'name': d.Name, 'data_type': d.GetDataType().TypeId}


def load(app, doc, path, label):
    n0 = len(R['failures'])
    step = {'step': 'load ' + label, 'path': path, 'loaded': False, 'error': None}
    fdoc = None
    try:
        fdoc = app.OpenDocumentFile(path)
        fam = fdoc.LoadFamily(doc, Opts())
        step['loaded'] = fam is not None
        step['family'] = fam.Name if fam is not None else None
    except Exception as e:
        step['error'] = str(e)
    finally:
        if fdoc is not None:
            fdoc.Close(False)
    step['failures'] = R['failures'][n0:]
    step['spe_after'] = spe_state(doc)
    R['steps'].append(step)
    return step


def family_param_in_project(doc, fam_name):
    fam = [f for f in FilteredElementCollector(doc).OfClass(Family) if f.Name == fam_name]
    if not fam:
        return {'family_found': False}
    fdoc = doc.EditFamily(fam[0])
    try:
        hits = [p for p in fdoc.FamilyManager.Parameters if p.Definition.Name == PARAM]
        return {'family_found': True, 'param_in_family_doc': [
            {'shared': bool(p.IsShared), 'data_type': p.Definition.GetDataType().TypeId} for p in hits]}
    finally:
        fdoc.Close(False)


def main():
    uiapp = __revit__
    app = uiapp.Application
    R['revit_process_id'] = os.getpid()
    app.FailuresProcessing += on_failures
    try:
        doc = app.NewProjectDocument(TEMPLATE)
        try:
            load(app, doc, NUM_SOAP, 'Number soap (stand-in for Huron state)')
            load(app, doc, NUM_TOWEL, 'Number towel')
            R['spe_before_delete'] = spe_state(doc)
            save('loaded_number')
            spe = SharedParameterElement.Lookup(doc, Guid(GUID))
            tx = Transaction(doc, 'delete SPE')
            tx.Start()
            deleted = doc.Delete(spe.Id)
            st = tx.Commit()
            R['delete'] = {'status': str(st), 'deleted_count': deleted.Count if deleted is not None else None}
            R['spe_after_delete'] = spe_state(doc)
            R['soap_family_after_delete'] = family_param_in_project(
                doc, '16__Sanitary_Accessories_AXOR_42605XXX-AXOR-Universal-Rectangular-Soap_rfa')
            save('deleted')
            load(app, doc, TXT_SOAP, 'Text original soap (reload over existing)')
            load(app, doc, TXT_TOWEL, 'Text original towel (reload over existing)')
            R['spe_final'] = spe_state(doc)
            load(app, doc, NUM_TOILET, 'Number toilet (must now FAIL: project is Text)')
            s = R['steps']
            R['rehearsal_pass'] = bool(
                R['spe_before_delete'] and 'number' in R['spe_before_delete']['data_type'] and
                R['delete']['status'] == 'Committed' and R['spe_after_delete'] is None and
                s[2]['loaded'] and s[3]['loaded'] and
                R['spe_final'] and 'string' in R['spe_final']['data_type'] and
                not s[4]['loaded'])
        finally:
            doc.Close(False)
    finally:
        app.FailuresProcessing -= on_failures
    save('complete')


try:
    main()
except Exception:
    R['error'] = traceback.format_exc()
    save(R.get('stage', '') + ':error')
    raise
