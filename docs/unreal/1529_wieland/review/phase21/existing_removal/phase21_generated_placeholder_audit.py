"""Offline strict source-owned legacy PH_ placeholder actors, never modify Unreal."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SNAP = ROOT / "review/phase20/atlas_integration/ue_snapshot_20261115.json"
SRC_SHA = hashlib.sha256(SNAP.read_bytes()).hexdigest()
snapshot=json.loads(SNAP.read_text(encoding="utf-8"))
all_ph=[a for a in snapshot["actors"] if a["label"].startswith("PH_")]
assert len(all_ph)==81,len(all_ph)

def rank(a):
    label=a["label"].lower()
    if "_garage_car_" in label:
        return "HOLD","PARKED_VEHICLE_NOT_FURNITURE","Garage vehicle retained until owner verifies separate car/staging removal"
    if "_planter_" in label:
        return "HOLD","OUTDOOR_PLANTER_FIXED_OR_PORTABLE_UNKNOWN","Outdoor terrace/roof planter may be architectural landscaping, waterproofing or fixed installation"
    if "_media_cabinet_" in label:
        return "HOLD","MEDIA_CABINET_ANCHORED_OR_FREE_STANDING_UNKNOWN","Could be anchored built-in; do not remove without mounting confirmation"
    if "_display_shelves_" in label:
        return "HOLD","DISPLAY_SHELVES_BUILTIN_OR_LOOSE_UNKNOWN","Could be wall-anchored architectural millwork; verify independent source geometry/mounting"
    if "_sideboard_" in label:
        return "ALLOW","LEGACY_LOOSE_SIDEBOARD","Standalone generated placeholding furniture cabinet/sideboard; not Revit casework"
    if any(key in label for key in ("_coffee_table_", "_lounge_chair_", "_armchair_", "_desk_", "_dresser_", "_console_table_", "_outdoor_sectional_", "_outdoor_dining_")):
        return "ALLOW","LEGACY_LOOSE_FURNITURE_PLACEHOLDER","Source-owned separate generated staticmesh primitive for loose furnishing/outdoor seating/dining"
    return "HOLD","LEGACY_PLACEHOLDER_OTHER_UNKNOWN","PH_ name does not establish removable freestanding classification"

rows=[]
for a in all_ph:
    label=a["label"]
    state,reason,note=rank(a)
    parts=a.get("components", [])
    loc=a.get("loc") or [None]*3
    proper=(a.get("class")=="StaticMeshActor"
            and a["path"].startswith("/Game/Wieland1529/Interiors/Levels/L_W1529_")
            and len(parts)==1 and bool(parts[0].get("visible"))
            and not a.get("editor_hidden")
            and str(parts[0].get("mesh","")).startswith("/Game/Wieland1529/Interiors/Generated/Placeholders/")
            and all(str(p).startswith("/Game/Wieland1529/Interiors/Generated/Placeholders/")
                    for p in parts[0].get("materials", [])))
    if state=="ALLOW" and not proper:
        state,reason,note="HOLD","PLACEHOLDER_SOURCE_COMPONENT_IDENTITY_DRIFT","Generated placeholder source mesh/category/visibility/level could not be individually certified"
    rows.append({
        "status":state,"reason_code":reason,"actor_label":label,
        "actor_class":a["class"],"actor_path":a["path"],
        "owning_level":a["path"].split(".")[0],
        "source_category":"GENERATED_LEGACY_PLACEHOLDER_NOT_REVIT",
        "source_family":"PH_PLACEHOLDER",
        "source_type":"Generated/Placeholders",
        "source_revit_id":"",
        "source_unit": "North penthouse" if "NorthPenthouse" in label else
          "South penthouse" if "SouthPenthouse" in label else
          "North triplex" if "NorthTriplex" in label else
          "South triplex" if "SouthTriplex" in label else "UNKNOWN",
        "source_floor": ("Roof deck" if "_P_R_" in label else
                         "4th floor" if "_P_4_" in label else
                         "3rd floor" if "_P_3_" in label else
                         "2nd floor" if "_T_2_" in label else
                         "1st floor" if "_T_1_" in label else
                         "Lower level and grade" if "_T_L_" in label else "UNRESOLVED"),
        "source_floor_tag":"","source_unit_tag":"","source_category_layers":"",
        "source_mesh_paths":"|".join(str(p.get("mesh","")) for p in parts),
        "source_component_names":"|".join(str(p.get("component","")) for p in parts),
        "source_components_visible":"|".join(str(bool(p.get("visible"))).lower() for p in parts),
        "source_component_count":len(parts),
        "source_editor_hidden":str(bool(a.get("editor_hidden"))).lower(),
        "actor_location_x_cm":loc[0],
        "actor_location_y_cm":loc[1],
        "actor_location_z_cm":loc[2],
        "source_metadata_box_cm":"",
        "explanation":note,
        "source_snapshot_sha256":SRC_SHA,
        "source_metadata_sha256":"",
    })

assert len({r["actor_path"] for r in rows})==81
out=HERE/"PH_LEGACY_PLACEHOLDER_CLASSIFICATION_R01.csv"
with out.open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader();w.writerows(rows)
counts=Counter(r["status"] for r in rows)
reasons=Counter(r["reason_code"] for r in rows)
print(json.dumps({"status":dict(counts),"reason":dict(reasons),
                  "by_unit":dict(Counter(r["source_unit"] for r in rows if r["status"]=="ALLOW")),
                  "source_snapshot_sha256":SRC_SHA,
                  "out":str(out)},indent=2))
