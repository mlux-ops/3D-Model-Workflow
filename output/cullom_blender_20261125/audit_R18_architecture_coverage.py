import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "scene_coverage_Cullom_Phase1_R18_Adjacent_Context.json"
OUT = ROOT / "R18_ARCHITECTURE_COVERAGE_AUDIT_R01.json"
MD = ROOT / "R18_ARCHITECTURE_COVERAGE_AUDIT_R01.md"
FT_PER_M = 3.280839895013123

d = json.loads(SRC.read_text(encoding="utf-8"))
s = next(x for x in d["scenes"] if x.get("revision") == "BL-R18-CTX-R06")
details = s["objects_detail"]
collections = s["collections"]

def bbox_union(items):
    boxes = [x.get("bounds_world") for x in items if x.get("bounds_world")]
    if not boxes:
        return None
    mins = [min(b[0][i] for b in boxes) for i in range(3)]
    maxs = [max(b[1][i] for b in boxes) for i in range(3)]
    return {"min_m": mins, "max_m": maxs,
            "size_ft": [(maxs[i] - mins[i]) * FT_PER_M for i in range(3)]}

def floor_items(level):
    token = "P1_" + level
    return [o for o in details if any(token in c for c in o.get("collections", []))]

def coll_counts(level):
    token = "P1_" + level
    return [{"name": c["name"], "objects": c.get("objects", 0),
             "hide_render": c.get("hide_render", False),
             "hide_viewport": c.get("hide_viewport", False)}
            for c in collections if token in c.get("name", "")]

def short_obj(o):
    b = o.get("bounds_world")
    size = None if not b else [round((b[1][i]-b[0][i])*FT_PER_M, 3) for i in range(3)]
    return {"name": o.get("name"), "collections": o.get("collections", []),
            "bounds_size_ft": size, "materials": o.get("materials", []),
            "props": o.get("props", {}), "verts": o.get("verts"),
            "faces": o.get("faces")}

floors = {}
for level in ["LL", "1F", "2F", "RF"]:
    items = floor_items(level)
    cats = {
        "walls_openings": [o for o in items if any("Walls and openings" in c for c in o.get("collections", []))],
        "slabs_finishes": [o for o in items if any("Slabs and finishes" in c for c in o.get("collections", []))],
        "cabinetry_fixtures": [o for o in items if any("Cabinetry and fixtures" in c for c in o.get("collections", []))],
        "cad_evidence": [o for o in items if any("CAD evidence" in c for c in o.get("collections", []))],
    }
    floors[level] = {
        "collection_counts": coll_counts(level),
        "total_objects": len(items),
        "category_counts": {k: len(v) for k, v in cats.items()},
        "wall_opening_bounds": bbox_union(cats["walls_openings"]),
        "slab_bounds": bbox_union(cats["slabs_finishes"]),
        "wall_objects": [short_obj(o) for o in cats["walls_openings"]],
        "slab_objects": [short_obj(o) for o in cats["slabs_finishes"]],
    }

def contains_any(o, terms):
    text = (o.get("name", "") + " " + " ".join(o.get("collections", [])) + " " + json.dumps(o.get("props", {}))).lower()
    return any(t.lower() in text for t in terms)

doors_windows = [o for o in details if contains_any(o, ["door_mark", "window_mark", "door |", "window |", "W201", "W202", "W203", "W204", "W205", "W206", "W207", "D101", "D102", "D103", "D201", "D202", "D203", "D204", "D205", "D206", "D207", "D208", "D209", "D210", "D211", "D212", "D213", "D214", "D215", "D216", "D217", "D218", "D219", "D220"])]
stairs = [o for o in details if contains_any(o, ["stair", "helix", "riser", "landing", "guard", "handrail"])]
roof = [o for o in details if any("P1_RF" in c for c in o.get("collections", []))]
site = [c for c in collections if "CTX" in c.get("name", "") or "Neighborhood" in c.get("name", "")]
cameras = [o for o in details if o.get("type") == "CAMERA"]

window_groups = {}
for o in details:
    mark = o.get("props", {}).get("window_mark")
    if mark:
        window_groups.setdefault(mark, []).append(o)
window_summary = []
for mark, items in sorted(window_groups.items()):
    b = bbox_union(items)
    window_summary.append({"mark": mark, "part_count": len(items), "bounds": b,
                           "overall_size_in": [round(v * 12.0, 3) for v in (b["size_ft"] if b else [])]})
door_named = [o for o in details if any(t in o.get("name", "").lower() for t in ["door", "leaf", "bifold", "pocket"])]

report = {
    "source": str(SRC),
    "scene": s["name"],
    "revision": s["revision"],
    "scene_objects": s["objects"],
    "object_types": s["types"],
    "images": d.get("images", []),
    "libraries": d.get("libraries", []),
    "unlinked_objects": d.get("unlinked_objects", []),
    "floors": floors,
    "door_window_related_objects": [short_obj(o) for o in doors_windows],
    "window_groups": window_summary,
    "door_named_objects": [short_obj(o) for o in door_named],
    "stair_circulation_related_objects": [short_obj(o) for o in stairs],
    "roof_objects": [short_obj(o) for o in roof],
    "context_collections": [{"name": c["name"], "objects": c.get("objects", 0), "children": c.get("children", [])} for c in site],
    "camera_names": [o.get("name") for o in cameras],
    "material_count": len(d.get("materials", [])),
}
OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")

lines = ["# R18 Architectural Coverage Audit R01", "",
         f"- Scene: {s['name']}", f"- Revision: {s['revision']}",
         f"- Objects: {s['objects']} ({s['types']})", f"- Materials: {len(d.get('materials', []))}",
         f"- Packed images: {len(d.get('images', []))}; external libraries: {len(d.get('libraries', []))}; unlinked objects: {len(d.get('unlinked_objects', []))}", "",
         "## Floor-by-floor inventory", "",
         "| Level | Total objects | Walls/openings | Slabs/finishes | Cabinetry/fixtures | CAD evidence |", "|---|---:|---:|---:|---:|---:|"]
for level, x in floors.items():
    c = x["category_counts"]
    lines.append(f"| {level} | {x['total_objects']} | {c['walls_openings']} | {c['slabs_finishes']} | {c['cabinetry_fixtures']} | {c['cad_evidence']} |")
lines += ["", "## Wall/opening extents (world-space bounding boxes)", ""]
for level, x in floors.items():
    b = x["wall_opening_bounds"]
    lines.append(f"- {level}: {json.dumps(b)}")
lines += ["", "## Principal wall/opening objects", ""]
for level, x in floors.items():
    lines.append(f"### {level}")
    for o in x["wall_objects"]:
        lines.append(f"- {o['name']} | size_ft={o['bounds_size_ft']} | props={json.dumps(o['props'], ensure_ascii=False)}")
lines += ["", "## Door/window-related object candidates", ""]
for o in report["door_window_related_objects"]:
    lines.append(f"- {o['name']} | {o['collections']} | {json.dumps(o['props'], ensure_ascii=False)}")
lines += ["", "## Window group sizes", "", "| Mark | Parts | Overall X/Y/Z size (in) |", "|---|---:|---|"]
for w in window_summary:
    lines.append(f"| {w['mark']} | {w['part_count']} | {w['overall_size_in']} |")
lines += ["", "## Named door objects", ""]
for o in door_named:
    so = short_obj(o)
    lines.append(f"- {so['name']} | {so['collections']} | {so['bounds_size_ft']} | {json.dumps(so['props'], ensure_ascii=False)}")
lines += ["", "## Stair/circulation-related object candidates", ""]
for o in report["stair_circulation_related_objects"]:
    lines.append(f"- {o['name']} | {o['collections']} | {json.dumps(o['props'], ensure_ascii=False)}")
lines += ["", "## Roof objects", ""]
for o in report["roof_objects"]:
    lines.append(f"- {o['name']} | {o['bounds_size_ft']} | {json.dumps(o['props'], ensure_ascii=False)}")
lines += ["", "## Context collection groups", ""]
for c in report["context_collections"]:
    lines.append(f"- {c['name']} ({c['objects']} objects)")
lines += ["", "## Camera inventory", ""] + [f"- {n}" for n in report["camera_names"]]
MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps({"json": str(OUT), "markdown": str(MD), "floors": {k: {"total": v["total_objects"], "categories": v["category_counts"], "wall_bounds": v["wall_opening_bounds"]} for k,v in floors.items()}, "window_groups": window_summary, "door_named_objects": [o["name"] for o in door_named], "stairs_related": len(stairs), "roof_objects": len(roof), "cameras": len(cameras)}, indent=2))
