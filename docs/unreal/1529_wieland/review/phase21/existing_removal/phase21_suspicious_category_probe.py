"""Read-only sourced actor-family classification and loose-piece relationships."""
import collections
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
snap = json.loads((ROOT / "review/phase20/atlas_integration/ue_snapshot_20261115.json").read_text(encoding="utf-8"))
meta = json.loads((ROOT / "review/phase3/building_inventory_export_2.json").read_text(encoding="utf-8"))
actors = snap["actors"]
objects = meta["objects"]
aidx = collections.defaultdict(list)
midx = collections.defaultdict(list)
for a in actors:
    aidx[a["label"]].append(a)
for m in objects:
    midx[m["label"]].append(m)

groups = {
    "furniture": lambda a: a["label"].startswith("Furniture_"),
    "seatingpad": lambda a: a["label"].startswith("Generic_Models_PI_SeatingPad"),
    "diningchair_pi": lambda a: a["label"].startswith("Furniture_ETH_FU_PI_DiningChair"),
    "pl113s": lambda a: a["label"].startswith("Generic_Models_Fritz-Hansen_PL113S"),
    "casework_stool": lambda a: a["label"].startswith("Casework_BB26_R1_TripodStool"),
    "bike": lambda a: a["label"].startswith("Generic_Models_Bicycle_BMX"),
    "bnq": lambda a: a["label"].startswith("Furniture_BNQ26_"),
    "bath_accessories": lambda a: a["label"].startswith("Furniture_Sanitary_") or a["label"].startswith("Furniture_16__Sanitary_"),
    "display_lg": lambda a: a["label"].startswith("Specialty_Equipment_Display-LG"),
}

info = {}
for name, pred in groups.items():
    group = [a for a in actors if pred(a)]
    lines = []
    for a in group:
        meta_hits = midx.get(a["label"], [])
        lines.append({
            "label": a["label"],
            "actor_path": a["path"],
            "class": a["class"],
            "level": a["path"].split(".")[0],
            "xyz_cm": a.get("loc"),
            "editor_hidden": a.get("editor_hidden"),
            "component_count": len(a.get("components", [])),
            "component_meshes": [c.get("mesh") for c in a.get("components", [])],
            "component_visible": [c.get("visible") for c in a.get("components", [])],
            "meta_hit_count": len(meta_hits),
            "metadata_category": meta_hits[0].get("category") if len(meta_hits)==1 else None,
            "family": meta_hits[0].get("family") if len(meta_hits)==1 else None,
            "unit": meta_hits[0].get("unit") if len(meta_hits)==1 else None,
            "floor": meta_hits[0].get("floor") if len(meta_hits)==1 else None,
            "revit_id": meta_hits[0].get("revit_id") if len(meta_hits)==1 else None,
            "metadata_box_cm": meta_hits[0].get("box_cm") if len(meta_hits)==1 else None,
        })
    info[name] = lines

def distances(base, other):
    ds = []
    for a in base:
        loc = a.get("xyz_cm")
        if loc is None:
            continue
        near = []
        for b in other:
            bpos = b.get("xyz_cm")
            if bpos is None:
                continue
            dist = math.hypot(loc[0]-bpos[0],loc[1]-bpos[1])
            near.append({"label":b["label"],"xy_cm":round(dist,2),
                        "z_difference_cm":round(loc[2]-bpos[2],2)})
        near.sort(key=lambda d:d["xy_cm"])
        ds.append({"source":a["label"],"nearest":near[:3]})
    return ds

info["seatingpad_to_pi_chair"] = distances(info["seatingpad"],info["diningchair_pi"])
info["metadata_label_duplicate_counts"] = {
    "metadata_repeated_labels": sum(len(x)>1 for x in midx.values()),
    "snapshot_repeated_labels": sum(len(x)>1 for x in aidx.values()),
    "furniture_meta_exact_matches": sum(r["meta_hit_count"]==1 for r in info["furniture"]),
    "furniture_missing_meta": [r["label"] for r in info["furniture"] if r["meta_hit_count"]!=1],
}
out=HERE/"PHASE21_SUSPICIOUS_CATEGORY_PROBE.json"
out.write_text(json.dumps(info,indent=2)+"\n",encoding="utf-8")
summary={k:len(v) for k,v in info.items() if isinstance(v,list)}
print(json.dumps({
    "group_counts":summary,
    "label_join":info["metadata_label_duplicate_counts"],
    "pad_nearest_chair":[{"pad":r["source"],"nearest":r["nearest"][0] if r["nearest"] else None}
                         for r in info["seatingpad_to_pi_chair"]],
    "pl113s_mesh_sample":info["pl113s"][0].get("component_meshes") if info["pl113s"] else None,
    "pl113s_unit_labels":[{"label":r["label"],"unit":r["unit"],"components":r["component_count"],"metadata":r["meta_hit_count"]}
                         for r in info["pl113s"]],
    "casework_stool_unit_labels":[{"label":r["label"],"unit":r["unit"],"components":r["component_count"],"metadata":r["meta_hit_count"]}
                          for r in info["casework_stool"]],
},indent=2))
