# -*- coding: utf-8 -*-
"""Read-only: what depends on the Claude-built casework DirectShapes (island groups + duplex tall-column panels).
For every DirectShape whose name starts with one of the prefixes: hosted family instances, dimensions that
reference it, and other dependents. args: {"prefixes": ["CLAUDE Island", "CLAUDE door panel"]}"""
from Autodesk.Revit import DB

prefixes = args.get("prefixes", ["CLAUDE Island", "CLAUDE door panel"])
ds = {}
for e in DB.FilteredElementCollector(doc).OfClass(DB.DirectShape).ToElements():
    n = DB.Element.Name.GetValue(e) or ""
    if any(n.startswith(p) for p in prefixes):
        ds[e.Id.IntegerValue] = n
groups = []
for g in DB.FilteredElementCollector(doc).OfClass(DB.Group).ToElements():
    if DB.Element.Name.GetValue(g.GroupType).startswith("CLAUDE"):
        groups.append({"id": g.Id.IntegerValue, "type": DB.Element.Name.GetValue(g.GroupType), "members": len(list(g.GetMemberIds()))})
hosted = []
for fi in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
    h = fi.Host
    if h is not None and h.Id.IntegerValue in ds:
        hosted.append({"id": fi.Id.IntegerValue, "family": fi.Symbol.Family.Name, "host": h.Id.IntegerValue, "host_name": ds[h.Id.IntegerValue]})
dims = []
for d in DB.FilteredElementCollector(doc).OfClass(DB.Dimension).ToElements():
    hit = [r.ElementId.IntegerValue for r in d.References if r.ElementId.IntegerValue in ds]
    if hit:
        dims.append({"id": d.Id.IntegerValue, "view": d.OwnerViewId.IntegerValue, "view_name": DB.Element.Name.GetValue(doc.GetElement(d.OwnerViewId)), "refs": hit})
other = {}
for i in ds:
    for dep in doc.GetElement(DB.ElementId(i)).GetDependentElements(None):
        if dep.IntegerValue == i or dep.IntegerValue in ds:
            continue
        e = doc.GetElement(dep)
        c = e.Category.Name if e is not None and e.Category is not None else (e.GetType().Name if e is not None else "?")
        other.setdefault(c, set()).add(dep.IntegerValue)
names = {}
for i, n in ds.items():
    key = " ".join(n.split()[:4])
    names[key] = names.get(key, 0) + 1
result.update({"directshapes": len(ds), "by_prefix": names, "groups": groups, "hosted": hosted, "dims": dims,
               "other_dependents": dict((k, sorted(v)[:40] + ([len(v)] if len(v) > 40 else [])) for k, v in other.items())})
