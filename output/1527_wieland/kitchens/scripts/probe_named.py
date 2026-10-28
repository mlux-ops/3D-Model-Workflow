# -*- coding: utf-8 -*-
"""Read-only: family instances whose family or type name contains any of the substrings (case-insensitive), with
bbox (ft), host and level. args: {"contains": ["KM 3054", "KM3054"], "z": [30, 50]} (z: optional world z filter)"""
from Autodesk.Revit import DB

subs = [s.lower() for s in args.get("contains", [])]
zr = args.get("z")
rows = []
for fi in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
    fam = fi.Symbol.Family.Name
    typ = DB.Element.Name.GetValue(fi.Symbol)
    key = (fam + " " + typ).lower()
    if not any(s in key for s in subs):
        continue
    bb = fi.get_BoundingBox(None)
    if bb is None:
        continue
    if zr and not (zr[0] <= bb.Min.Z <= zr[1]):
        continue
    rows.append({"id": fi.Id.IntegerValue, "family": fam, "type": typ,
                 "min": [round(bb.Min.X, 3), round(bb.Min.Y, 3), round(bb.Min.Z, 3)],
                 "max": [round(bb.Max.X, 3), round(bb.Max.Y, 3), round(bb.Max.Z, 3)],
                 "centre_y": round((bb.Min.Y + bb.Max.Y) / 2, 3), "host": fi.Host.Id.IntegerValue if fi.Host else None})
result["rows"] = sorted(rows, key=lambda r: (r["min"][2], r["min"][0]))
