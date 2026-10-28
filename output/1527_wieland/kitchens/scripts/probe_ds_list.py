# -*- coding: utf-8 -*-
"""Read-only: Claude-built DirectShapes whose name starts with a prefix, with bbox (ft), level, painted materials
and solid count. args: {"prefixes": ["CLAUDE door panel"]}"""
from Autodesk.Revit import DB

prefixes = args.get("prefixes", ["CLAUDE door panel"])
opts = DB.Options()
rows = []
for e in DB.FilteredElementCollector(doc).OfClass(DB.DirectShape).ToElements():
    n = DB.Element.Name.GetValue(e) or ""
    if not any(n.startswith(p) for p in prefixes):
        continue
    bb = e.get_BoundingBox(None)
    mats = [DB.Element.Name.GetValue(doc.GetElement(m)) for m in e.GetMaterialIds(True)]
    solids = [g for g in (e.get_Geometry(opts) or []) if isinstance(g, DB.Solid) and g.Volume > 0]
    rows.append({"id": e.Id.IntegerValue, "name": n, "min": [round(bb.Min.X, 4), round(bb.Min.Y, 4), round(bb.Min.Z, 4)],
                 "max": [round(bb.Max.X, 4), round(bb.Max.Y, 4), round(bb.Max.Z, 4)], "paint": mats, "solids": len(solids),
                 "vol_ratio": round(sum(s.Volume for s in solids) / max(1e-9, (bb.Max.X - bb.Min.X) * (bb.Max.Y - bb.Min.Y) * (bb.Max.Z - bb.Min.Z)), 3)})
result["rows"] = sorted(rows, key=lambda r: r["name"])
