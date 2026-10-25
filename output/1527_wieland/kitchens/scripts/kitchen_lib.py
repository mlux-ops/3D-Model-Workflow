# -*- coding: utf-8 -*-
"""Shared helpers for the 1527 Wieland kitchen scripts (IronPython 2.7 inside Revit, via kitchen-tools exec).

Loaded by each script with execfile(); nothing here opens a transaction.
"""
from Autodesk.Revit import DB

# Categories that make up a kitchen fit-out. Walls, floors, ceilings, rooms, windows and doors stay put.
KITCHEN_CATS = [
    DB.BuiltInCategory.OST_Casework,
    DB.BuiltInCategory.OST_SpecialityEquipment,
    DB.BuiltInCategory.OST_PlumbingFixtures,
    DB.BuiltInCategory.OST_GenericModel,
    DB.BuiltInCategory.OST_Furniture,
    DB.BuiltInCategory.OST_FurnitureSystems,
    DB.BuiltInCategory.OST_LightingFixtures,
    DB.BuiltInCategory.OST_LightingDevices,
    DB.BuiltInCategory.OST_ElectricalFixtures,
    DB.BuiltInCategory.OST_ElectricalEquipment,
    DB.BuiltInCategory.OST_MechanicalEquipment,
]

# Generic-model families that belong to the building, not the kitchen fit-out.
SKIP_FAMILY_SUBSTRINGS = ("CastStone_Grout_Void", "Front Facade Metal", "SURROUNDING BUILDINGS", "fluted cast stone")


def room_by_number(doc, number):
    for r in DB.FilteredElementCollector(doc).OfCategory(DB.BuiltInCategory.OST_Rooms).WhereElementIsNotElementType():
        if r.get_Parameter(DB.BuiltInParameter.ROOM_NUMBER).AsString() == number:
            return r
    raise ValueError("room %s not found" % number)


def elem_name(e):
    try:
        return DB.Element.Name.GetValue(e)
    except Exception:
        return ""


def family_name(e):
    try:
        sym = e.Symbol
        if sym is not None:
            return sym.Family.Name
    except Exception:
        pass
    try:
        return e.Category.Name if e.Category else ""
    except Exception:
        return ""


def type_name(e):
    try:
        t = e.Document.GetElement(e.GetTypeId())
        return elem_name(t) if t is not None else ""
    except Exception:
        return ""


def bbox(e, view=None):
    try:
        return e.get_BoundingBox(view)
    except Exception:
        return None


def centre(bb):
    return DB.XYZ((bb.Min.X + bb.Max.X) / 2.0, (bb.Min.Y + bb.Max.Y) / 2.0, (bb.Min.Z + bb.Max.Z) / 2.0)


def is_in_place(e):
    try:
        return bool(e.Symbol.Family.IsInPlace)
    except Exception:
        return False


def is_import(e):
    return isinstance(e, DB.ImportInstance)


def describe(e):
    bb = bbox(e)
    c = centre(bb) if bb else None
    d = {
        "id": e.Id.IntegerValue,
        "category": e.Category.Name if e.Category else "",
        "family": family_name(e),
        "type": type_name(e) or elem_name(e),
        "in_place": is_in_place(e),
        "import": is_import(e),
        "group": e.GroupId.IntegerValue if e.GroupId != DB.ElementId.InvalidElementId else None,
        "level": None,
        "centre": [round(c.X, 3), round(c.Y, 3), round(c.Z, 3)] if c else None,
        "size": [round(bb.Max.X - bb.Min.X, 3), round(bb.Max.Y - bb.Min.Y, 3), round(bb.Max.Z - bb.Min.Z, 3)] if bb else None,
    }
    try:
        lvl = e.Document.GetElement(e.LevelId)
        d["level"] = elem_name(lvl) if lvl else None
    except Exception:
        pass
    try:
        h = e.Host
        d["host"] = h.Id.IntegerValue if h is not None else None
    except Exception:
        d["host"] = None
    return d


def kitchen_elements(doc, room, z_probe_offset=1.0, z_min=None, z_max=None):
    """Model elements of KITCHEN_CATS (plus import instances) whose bounding-box centre lies in `room` in plan.

    The plan test uses room.IsPointInRoom at the room level + z_probe_offset, so tall elements and
    ceiling-hung elements count as long as their plan centre is inside the room. z_min / z_max (absolute
    feet) further restrict by the element's bounding-box centre, which keeps the floor above out.
    """
    lvl = doc.GetElement(room.LevelId)
    base_z = lvl.ProjectElevation if lvl else 0.0
    out = []
    seen = set()
    collectors = [DB.FilteredElementCollector(doc).OfCategory(c).WhereElementIsNotElementType() for c in KITCHEN_CATS]
    collectors.append(DB.FilteredElementCollector(doc).OfClass(DB.ImportInstance))
    for col in collectors:
        for e in col:
            if e.Id.IntegerValue in seen:
                continue
            seen.add(e.Id.IntegerValue)
            bb = bbox(e)
            if bb is None:
                continue
            c = centre(bb)
            if z_min is not None and c.Z < z_min:
                continue
            if z_max is not None and c.Z > z_max:
                continue
            fam = family_name(e)
            if any(s in fam for s in SKIP_FAMILY_SUBSTRINGS):
                continue
            probe = DB.XYZ(c.X, c.Y, base_z + z_probe_offset)
            try:
                inside = room.IsPointInRoom(probe)
            except Exception:
                inside = False
            if inside:
                out.append(e)
    return out


def kitchen_elements_box(doc, box):
    """Model elements of KITCHEN_CATS (plus import instances) whose bounding-box centre lies inside `box`.

    box = (xmin, xmax, ymin, ymax, zmin, zmax) in project feet. Used instead of Room.IsPointInRoom because
    the four KITCHEN rooms in this model are unbounded (no area), so point-in-room always returns False.
    """
    xmin, xmax, ymin, ymax, zmin, zmax = box
    out = []
    seen = set()
    collectors = [DB.FilteredElementCollector(doc).OfCategory(c).WhereElementIsNotElementType() for c in KITCHEN_CATS]
    collectors.append(DB.FilteredElementCollector(doc).OfClass(DB.ImportInstance))
    for col in collectors:
        for e in col:
            if e.Id.IntegerValue in seen:
                continue
            seen.add(e.Id.IntegerValue)
            bb = bbox(e)
            if bb is None:
                continue
            c = centre(bb)
            if not (xmin <= c.X <= xmax and ymin <= c.Y <= ymax and zmin <= c.Z <= zmax):
                continue
            fam = family_name(e)
            if any(s in fam for s in SKIP_FAMILY_SUBSTRINGS):
                continue
            out.append(e)
    return out


# Kitchen envelopes (project feet). The party wall between units A and B is at x = PLANE_X; unit B is north
# (lower x). y_max 198.5 keeps the powder rooms at y >= 199 out; y_min keeps the dining pendants out.
PLANE_X = -532.7004
ENVELOPES = {
    "101B": (-556.0, -536.9, 180.5, 198.5, 4.7, 18.7),
    "101A": (-528.5, -509.0, 180.5, 198.5, 4.7, 18.7),
    "401B": (-556.0, -536.9, 179.0, 198.5, 36.7, 50.7),
    "401A": (-528.5, -509.0, 179.0, 198.5, 36.7, 50.7),
}


def mirror_x(x, plane_x):
    return 2.0 * plane_x - x


def ids_to_list(ids):
    from System.Collections.Generic import List
    lst = List[DB.ElementId]()
    for i in ids:
        lst.Add(i if isinstance(i, DB.ElementId) else DB.ElementId(int(i)))
    return lst
