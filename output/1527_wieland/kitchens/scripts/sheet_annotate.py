# -*- coding: utf-8 -*-
"""Stage 2 of the ID1.0 / ID1.1 refinement: annotation. One transaction, rolled back on dry run.

args: {"dry_run": true, "spec": {...}}  (spec = sheet_annos.json, built by tools/build_annos.py)
spec keys: crops, hide_cats, deletes, moves (annotation elements to a new point), texts_move,
           dims (face-referenced dimension strings), keynotes (hexagon symbols), texts (leader callouts),
           delete_views
Every item is attempted on its own; failures are collected in result["errors"] and do not stop the run.
"""
import os
from Autodesk.Revit import DB

execfile(os.path.join(os.path.dirname(__file__), "sheet_lib.py"))

spec = args["spec"]
dry = bool(args.get("dry_run", True))
errors = []
done = {"crops": 0, "hide": 0, "deletes": 0, "moves": 0, "dims": [], "keynotes": [], "texts": [], "views_deleted": 0}


def view(vid):
    return doc.GetElement(DB.ElementId(int(vid)))


t = DB.Transaction(doc, "Kitchen sheets ID1.0/ID1.1 annotation (Claude 2026-10-25)")
t.Start()
try:
    for c in spec.get("crops", []):
        try:
            v = view(c["view"])
            cb = v.CropBox
            mn, mx = cb.Min, cb.Max
            cb.Min = DB.XYZ(c.get("umin", mn.X), c.get("vmin", mn.Y), mn.Z)
            cb.Max = DB.XYZ(c.get("umax", mx.X), c.get("vmax", mx.Y), mx.Z)
            v.CropBox = cb
            done["crops"] += 1
        except Exception as ex:
            errors.append("crop %s: %s" % (c, ex))

    for h in spec.get("hide_cats", []):
        v = view(h["view"])
        for bic in h["cats"]:
            try:
                cat = DB.Category.GetCategory(doc, getattr(DB.BuiltInCategory, bic))
                if cat is not None and v.CanCategoryBeHidden(cat.Id):
                    v.SetCategoryHidden(cat.Id, True)
                    done["hide"] += 1
            except Exception as ex:
                errors.append("hide %s in %s: %s" % (bic, h["view"], ex))

    for eid in spec.get("deletes", []):
        try:
            if doc.GetElement(DB.ElementId(int(eid))) is not None:
                doc.Delete(DB.ElementId(int(eid)))
                done["deletes"] += 1
        except Exception as ex:
            errors.append("delete %s: %s" % (eid, ex))

    for m in spec.get("moves", []):
        try:
            e = doc.GetElement(DB.ElementId(int(m["id"])))
            if "delta" in m:
                DB.ElementTransformUtils.MoveElement(doc, e.Id, xyz(m["delta"]))
                done["moves"] += 1
                continue
            v = view(m["view"])
            if isinstance(e, DB.TextNote):
                cur = e.Coord
            else:
                cur = e.Location.Point
            target = project_to_view_plane(v, xyz(m["to"]))
            DB.ElementTransformUtils.MoveElement(doc, e.Id, target - cur)
            done["moves"] += 1
        except Exception as ex:
            errors.append("move %s: %s" % (m["id"], ex))

    for d in spec.get("dims", []):
        try:
            v = view(d["view"])
            refs = []
            for r in d["refs"]:
                if "level" in r:
                    refs.append(level_ref(doc, r["level"]))
                elif "floor_at" in r:
                    fa = r["floor_at"]
                    refs.append(floor_top_ref(doc, fa[0], fa[1], fa[2]))
                else:
                    refs.append(find_face_ref(doc, r["elem"], r["axis"], r["sign"], r["at"],
                                              r.get("tol", 0.02), r.get("within")))
            dim_type = DB.ElementId(int(d["type_id"]))
            dim = make_dimension(doc, v, xyz(d["line"][0]), xyz(d["line"][1]), refs, dim_type)
            vals = [s.ValueString for s in dim.Segments] if dim.NumberOfSegments > 0 else [dim.ValueString]
            done["dims"].append([d.get("label", ""), dim.Id.IntegerValue, vals])
        except Exception as ex:
            errors.append("dim %s: %s" % (d.get("label", d), ex))

    for k in spec.get("keynotes", []):
        try:
            v = view(k["view"])
            inst = place_symbol(doc, v, k["symbol"], xyz(k["pos"]), {"Keynote Number": k["number"]})
            done["keynotes"].append([k["number"], inst.Id.IntegerValue])
        except Exception as ex:
            errors.append("keynote %s: %s" % (k, ex))

    for tx in spec.get("texts", []):
        try:
            v = view(tx["view"])
            note = make_text(doc, v, xyz(tx["pos"]), tx["text"], DB.ElementId(int(tx["type_id"])),
                             xyz(tx["leader"]) if tx.get("leader") else None, tx.get("align", "Left"))
            done["texts"].append([tx["text"][:30], note.Id.IntegerValue])
        except Exception as ex:
            errors.append("text %s: %s" % (tx.get("text", "")[:30], ex))

    for vid in spec.get("delete_views", []):
        try:
            v = view(vid)
            if v is not None:
                doc.Delete(v.Id)
                done["views_deleted"] += 1
        except Exception as ex:
            errors.append("delete view %s: %s" % (vid, ex))

    doc.Regenerate()
    if dry:
        t.RollBack()
        done["status"] = "DRY RUN - rolled back"
    else:
        t.Commit()
        done["status"] = "committed"
except Exception:
    t.RollBack()
    raise
result.update(done)
result["errors"] = errors
