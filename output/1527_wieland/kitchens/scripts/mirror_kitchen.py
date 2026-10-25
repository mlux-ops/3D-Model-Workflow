# -*- coding: utf-8 -*-
"""Mirror-copy a set of kitchen elements across the party wall, then delete the target kitchen's old set.

args:
  {"copy_ids": [...], "delete_ids": [...], "plane_x": -532.7004, "dry_run": true,
   "label": "101B->101A"}

Runs inside a TransactionGroup. With dry_run true the group is rolled back after reporting what the
mirror produced, so nothing changes. With dry_run false the group is assimilated into one undo step
named by `label`. The document is never saved or synchronised here.
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "kitchen_lib.py"))

copy_ids = [int(i) for i in args.get("copy_ids", [])]
delete_ids = [int(i) for i in args.get("delete_ids", [])]
plane_x = float(args.get("plane_x", PLANE_X))
dry_run = bool(args.get("dry_run", True))
label = args.get("label", "Kitchen mirror")

if not copy_ids:
    raise ValueError("copy_ids is empty")
if doc.IsReadOnly:
    raise RuntimeError("document is read-only")

before = [describe(doc.GetElement(DB.ElementId(i))) for i in copy_ids]
warn_before = doc.GetWarnings().Count
plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ(1, 0, 0), DB.XYZ(plane_x, 0, 0))

tg = DB.TransactionGroup(doc, label)
tg.Start()
new_ids = []
deleted = []
delete_failures = []
try:
    t = DB.Transaction(doc, label + " (mirror copy)")
    t.Start()
    fh = t.GetFailureHandlingOptions()
    fh.SetClearAfterRollback(True)
    t.SetFailureHandlingOptions(fh)
    produced = DB.ElementTransformUtils.MirrorElements(doc, ids_to_list(copy_ids), plane, True)
    new_ids = [i.IntegerValue for i in produced]
    status = t.Commit()
    log.append("mirror commit status: %s, produced %d elements" % (status, len(new_ids)))
    if str(status) != "Committed":
        raise RuntimeError("mirror transaction did not commit: %s" % status)

    # Commit already regenerated; Regenerate outside a transaction raises "Modification of the document is forbidden".
    after = []
    for i in new_ids:
        e = doc.GetElement(DB.ElementId(i))
        if e is not None:
            after.append(describe(e))

    if delete_ids:
        t2 = DB.Transaction(doc, label + " (delete old)")
        t2.Start()
        for i in delete_ids:
            try:
                e = doc.GetElement(DB.ElementId(i))
                if e is None:
                    delete_failures.append({"id": i, "error": "not found"})
                    continue
                gone = doc.Delete(DB.ElementId(i))
                deleted.append({"id": i, "removed": [g.IntegerValue for g in gone]})
            except Exception as ex:
                delete_failures.append({"id": i, "error": str(ex)})
        status2 = t2.Commit()
        log.append("delete commit status: %s" % status2)

    warn_after = doc.GetWarnings().Count
    result.update({
        "dry_run": dry_run,
        "plane_x": plane_x,
        "copied": len(copy_ids),
        "produced": new_ids,
        "produced_describe": after,
        "deleted": deleted,
        "delete_failures": delete_failures,
        "warnings_before": warn_before,
        "warnings_after": warn_after,
    })
    if dry_run:
        tg.RollBack()
        log.append("dry run: transaction group rolled back")
    else:
        tg.Assimilate()
        log.append("transaction group assimilated as one undo step: %s" % label)
except Exception:
    if tg.HasStarted():
        tg.RollBack()
    log.append("rolled back after error")
    raise
