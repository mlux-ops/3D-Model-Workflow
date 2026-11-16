"""Offline strict furniture classification. Exact saved Unreal actor/metadata evidence.

Only creates audit deliverables under review/phase21/existing_removal.
Never connects to Unreal, modifies source snapshots, or changes original assets.
"""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SNAP = ROOT / "review/phase20/atlas_integration/ue_snapshot_20261115.json"
META = ROOT / "review/phase3/building_inventory_export_2.json"
OLD = ROOT / "review/phase3/building_inventory_export_1.json"

def read_json(p):
    return json.loads(p.read_text(encoding="utf-8"))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def write_csv(name, rows, fields):
    with (HERE / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

snap = read_json(SNAP)
metaroot = read_json(META)
SNAP_SHA = digest(SNAP)
META_SHA = digest(META)
actors = snap["actors"]
meta = metaroot["objects"]
assert len(actors) == 5181 == snap["actor_count"]
assert len(meta) == 2585
by_meta = defaultdict(list)
for record in meta:
    by_meta[record["label"]].append(record)

def meshlist(a):
    return [str(c.get("mesh")) for c in a.get("components", [])]

def role_for(a, m):
    label = a["label"]
    category = m["category"]
    family = m.get("family") or ""
    if category == "Furniture":
        if "Sanitary-Accessories" in family or "Sanitary-Accessories" in label:
            return "PRESERVE", "FIXED_BATHROOM_ACCESSORY_NOT_FURNITURE", "Revit Furniture category but physically attached coat hook / towel rail"
        if family.startswith("BNQ26_"):
            return "HOLD", "CUSTOM_BANQUETTE_INTEGRATION_UNCERTAIN", "Custom built-in bench, curved return, end cap and adjacent made-to-fit table require installed/joinery review"
        return "ALLOW", "REVIT_FURNITURE_LOOSE", "Source category Furniture and named independent chair/sofa/bed/rug/loose table"
    if category == "Generic Models":
        if family == "Fritz-Hansen_PL113S":
            return "ALLOW", "GENERIC_MODEL_LOOSE_LOUNGE_SEATING", "Fritz-Hansen seat family with standalone leg/seat materials and floor-size footprint"
        if (family == "PI_SeatingPad" or (label.startswith("Generic_Models_PI_SeatingPad_PI_SeatingPad")
                and all("PI_SeatingPad" in str(c.get("mesh")) for c in a.get("components", [])))):
            return "ALLOW", "GENERIC_MODEL_CHAIR_SEATPAD", "Separate cushion part belonging to PI dining chairs; 8 generated metadata entries omit family but retain exact PI_SeatingPad mesh/label and verified source-ID associations"
        if family == "Bicycle_BMX_10200":
            return "HOLD", "LOOSE_BICYCLE_OTHER_BELONGINGS", "Freestanding bicycle can be cleared under loose belongings instruction; separate from furniture removal authorization"
        return "PRESERVE", "INTEGRATED_OR_UNRELATED_GENERIC_MODEL", "Architectural, millwork, drapery, railing, shower, void, fireplace, fixture or otherwise unproven loose furnishing"
    if category == "Casework":
        if family == "BB26_R1_TripodStool":
            return "HOLD", "CASEWORK_TRIPOD_STOOL_SOURCE_CLASS", "Named movable tripod stool, but authored as Casework; confirm the 4 exact actors before hide"
        return "PRESERVE", "CASEWORK_INTEGRATED", "Cabinetry, shelves, panels, counter, fixed casework and related design elements"
    if category == "Specialty Equipment":
        if family == "Display-LG_Electronics-US340C":
            return "HOLD", "DISPLAY_BUILT_IN_OR_FREE_STANDING_UNKNOWN", "Television/display may be fixed wall-mounted or loose; retain until geometry/mounting verified"
        return "PRESERVE", "SPECIALTY_EQUIPMENT_FIXED", "Appliances, cooktops, dishwashers, ovens, refrigeration and stairs"
    return "PRESERVE", "NON_FURNITURE_ARCH_OR_MEP", "Revit category is architecture, doors, glazing, guard, MEP, lighting, site or other protected component"

rows = []
unmatched_meta = []
duplicate_labels = []
for a in actors:
    matches = by_meta.get(a["label"], [])
    # Restrict any removable target to a genuine original source-owned interior StaticMeshActor.
    is_interior = a["path"].startswith("/Game/Wieland1529/Interiors/Levels/L_W1529_")
    if len(matches) != 1:
        if len(matches) > 1:
            duplicate_labels.append(a["label"])
        if a["label"].startswith(("Furniture_", "Generic_Models_", "Casework_", "Specialty_Equipment_")):
            unmatched_meta.append(a["label"])
        continue
    m = matches[0]
    if m["category"] not in ("Furniture", "Generic Models", "Casework", "Specialty Equipment"):
        continue
    state, reason, explanation = role_for(a, m)
    if state == "ALLOW" and (a["class"] != "StaticMeshActor" or not is_interior):
        state, reason = "HOLD", "ALLOW_CANDIDATE_NOT_IN_INTERIOR_STATICMESH_SCOPE"
        explanation = "Only exact original interior-level StaticMeshActor source actors can be automatically hidden"
    if state == "ALLOW" and (a.get("editor_hidden") or not a.get("components")):
        state, reason = "HOLD", "CURRENT_VISIBILITY_OR_COMPONENT_UNCERTAIN"
        explanation = "Candidate is already hidden or has no actual mesh component; do not apply blind visibility"
    if state == "ALLOW" and any(not c.get("visible") for c in a.get("components", [])):
        state, reason = "HOLD", "PARTIALLY_HIDDEN_COMPONENT"
        explanation = "Source actor has mixed component visibility and requires individual component-state proof"
    if state == "ALLOW" and any(not c.get("mesh") or "/Game/Wieland1529/" not in str(c.get("mesh")) for c in a.get("components", [])):
        state, reason = "HOLD", "UNTRUSTED_OR_NULL_MESH"
        explanation = "Mesh source does not match exact expected project"
    if state == "ALLOW" and any("Combined" in str(c.get("mesh")) or "GLTF" in str(c.get("mesh")) for c in a.get("components", [])):
        state, reason = "HOLD", "COMBINED_OR_GLTF_MESH_UNCERTAIN"
        explanation = "Combined imported geometry cannot be hidden without proving it contains furniture only"
    if state == "ALLOW" and len(matches) != 1:
        state, reason = "HOLD", "NON_UNIQUE_CATEGORY_MATCH"
        explanation = "Metadata join is ambiguous"
    loc = a.get("loc") or [None, None, None]
    row = {
        "status": state,
        "reason_code": reason,
        "actor_label": a["label"],
        "actor_class": a["class"],
        "actor_path": a["path"],
        "owning_level": a["path"].split(".")[0],
        "source_category": m["category"],
        "source_family": m.get("family") or "",
        "source_type": m.get("type") or "",
        "source_revit_id": str(m.get("revit_id") or ""),
        "source_unit": m.get("unit") or "",
        "source_floor": m.get("floor") or "",
        "source_floor_tag": m.get("floor_tag") or "",
        "source_unit_tag": m.get("unit_tag") or "",
        "source_category_layers": "|".join(str(x) for x in m.get("layers", [])),
        "source_mesh_paths": "|".join(meshlist(a)),
        "source_component_names": "|".join(str(c.get("component")) for c in a.get("components", [])),
        "source_components_visible": "|".join(str(bool(c.get("visible"))).lower() for c in a.get("components", [])),
        "source_component_count": len(a.get("components", [])),
        "source_editor_hidden": str(bool(a.get("editor_hidden"))).lower(),
        "actor_location_x_cm": loc[0],
        "actor_location_y_cm": loc[1],
        "actor_location_z_cm": loc[2],
        "source_metadata_box_cm": json.dumps(m.get("box_cm"), separators=(",", ":")),
        "explanation": explanation,
        "source_snapshot_sha256": SNAP_SHA,
        "source_metadata_sha256": META_SHA,
    }
    rows.append(row)

allow = [r for r in rows if r["status"]=="ALLOW"]
holds = [r for r in rows if r["status"]=="HOLD"]
preserve = [r for r in rows if r["status"]=="PRESERVE"]
assert len({r["actor_path"] for r in rows}) == len(rows)
assert len({r["actor_path"] for r in allow}) == len(allow)
assert not any(r["actor_path"] in {s["actor_path"] for s in holds+preserve} for r in allow)
assert not duplicate_labels
assert len([r for r in rows if r["source_category"]=="Furniture"]) == 148
assert len([r for r in allow if r["reason_code"]=="REVIT_FURNITURE_LOOSE"]) == 131
assert len([r for r in allow if r["reason_code"]=="GENERIC_MODEL_LOOSE_LOUNGE_SEATING"]) == 6
assert len([r for r in allow if r["reason_code"]=="GENERIC_MODEL_CHAIR_SEATPAD"]) == 16, [(r['actor_label'],r['status'],r['reason_code']) for r in rows if 'PI_SeatingPad' in r['actor_label']]
assert len(allow) == 153
assert len([r for r in holds if r["reason_code"]=="CUSTOM_BANQUETTE_INTEGRATION_UNCERTAIN"]) == 8
assert len([r for r in holds if r["reason_code"]=="CASEWORK_TRIPOD_STOOL_SOURCE_CLASS"]) == 4
assert len([r for r in holds if r["reason_code"]=="LOOSE_BICYCLE_OTHER_BELONGINGS"]) == 4
assert len([r for r in holds if r["reason_code"]=="DISPLAY_BUILT_IN_OR_FREE_STANDING_UNKNOWN"]) == 3
assert len([r for r in preserve if r["reason_code"]=="FIXED_BATHROOM_ACCESSORY_NOT_FURNITURE"]) == 9

fields = list(rows[0])
write_csv("EXACT_LOOSE_FURNITURE_HIDE_ALLOWLIST_R01.csv", allow, fields)
write_csv("AMBIGUOUS_ITEMS_HOLD_R01.csv", holds, fields)
write_csv("FIXED_CASEWORK_ARCHITECTURE_PROTECTED_R01.csv", preserve, fields)

source_state = {
    "schema":"W1529.P21.ExistingFurnitureRemoval.OfflineInventory.v1",
    "generated_offline_only": True,
    "source_snapshot": str(SNAP),
    "source_snapshot_sha256":SNAP_SHA,
    "source_metadata": str(META),
    "source_metadata_sha256":META_SHA,
    "metadata_old_sha256": digest(OLD),
    "model_master": "/Game/Wieland1529/L_Site_M4",
    "snapshot_actors_all_levels":len(actors),
    "metadata_objects":len(meta),
    "mapped_interior_candidate_count":len(rows),
    "allow_count":len(allow),
    "hold_count":len(holds),
    "preserve_count":len(preserve),
    "source_category_counts": dict(Counter(r["source_category"] for r in rows)),
    "allow_reason_counts": dict(Counter(r["reason_code"] for r in allow)),
    "hold_reason_counts": dict(Counter(r["reason_code"] for r in holds)),
    "preserve_reason_counts": dict(Counter(r["reason_code"] for r in preserve)),
    "allow_by_unit": dict(Counter(r["source_unit"] for r in allow)),
    "allow_by_floor":dict(Counter(r["source_floor"] for r in allow)),
    "hold_by_unit":dict(Counter(r["source_unit"] for r in holds)),
    "allow_by_unit_floor": dict(Counter(r["source_unit"]+" | "+r["source_floor"] for r in allow)),
    "unmatched_metadata_like_actor_count":len(unmatched_meta),
    "unmatched_metadata_like_actor_sample":unmatched_meta[:40],
    "protect_all_exterior_surroundings_and_project_combined":True,
    "classification_method":"Exact unique actor label crosswalk + original category/family + actual existing mesh component visibility and original interior owning level; conservative explicit exclusions",
    "source_only_caveat":"Saved 2026-11-15 scene census is not a current live Unreal state; all 153 allow paths must pass prime native read-only actor/component/mesh/visibility identity gates immediately before any reversible hide",
}
(HERE / "REMOVAL_AUDIT_SUMMARY_R01.json").write_text(json.dumps(source_state,indent=2)+"\n", encoding="utf-8")
print(json.dumps({k:source_state[k] for k in ("snapshot_actors_all_levels","metadata_objects","mapped_interior_candidate_count","allow_count","hold_count","preserve_count","allow_reason_counts","hold_reason_counts","allow_by_unit_floor","unmatched_metadata_like_actor_count")},indent=2))
