"""Read-only Phase21 local source census; writes only into this analysis folder."""
from pathlib import Path
from collections import Counter, defaultdict
import json
import hashlib
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SNAP = ROOT / "review/phase20/atlas_integration/ue_snapshot_20261115.json"
ENRICHED = ROOT / "review/phase3/building_inventory_export_2.json"
OLDER = ROOT / "review/phase3/building_inventory_export_1.json"

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

snap = load(SNAP)
enriched = load(ENRICHED)
assert len(snap["actors"]) == snap["actor_count"], (len(snap["actors"]), snap["actor_count"])
objects = enriched["objects"]
cats = Counter(str(r.get("category")) for r in objects)
prefix = Counter(a["label"].split("_")[0] for a in snap["actors"])
src = []
for a in snap["actors"]:
    label = a.get("label", "")
    if re.search(r"furnit|sofa|couch|chair|stool|bed|mattress|table|desk|nightstand|ottoman|bench|dresser|chest|armoire|shelf|bookcase|cabinet|rug|mirror|plant|artwork|decor|tv|television|console|media|lounge|pouf", label, re.I):
        src.append(a)

top_categories = Counter(a.get("category") for a in objects)
furniture = [a for a in objects if str(a.get("category", "")).lower() in {"furniture", "furniture systems"}]
summary = {
    "snapshot_sha256": sha(SNAP),
    "metadata_sha256": sha(ENRICHED),
    "older_metadata_sha256": sha(OLDER),
    "snapshot_actor_count": len(snap["actors"]),
    "metadata_object_count": len(objects),
    "categories": cats.most_common(),
    "label_prefixes": prefix.most_common(50),
    "snapshot_keyword_hits": len(src),
    "snapshot_furniture_prefix": sum(a.get("label", "").startswith("Furniture_") for a in snap["actors"]),
    "metadata_furniture_count": len(furniture),
    "metadata_furniture_family_counts": Counter(str(r.get("family")) for r in furniture).most_common(),
    "metadata_furniture_type_counts": Counter(str(r.get("type")) for r in furniture).most_common(),
    "snapshot_keyword_label_and_path": [{"label": a.get("label"), "path": a.get("path"), "class": a.get("class")} for a in src],
    "metadata_furniture": furniture,
    "snapshot_furniture_prefix_records": [a for a in snap["actors"] if a.get("label", "").startswith("Furniture_")],
    "snapshot_top_level_class_counts": Counter(a.get("class") for a in snap["actors"]).most_common(),
}
OUT = HERE / "PHASE21_INVENTORY_PROBE.json"
OUT.write_text(json.dumps(summary, indent=2, default=list) + "\n", encoding="utf-8")
print(json.dumps({
    "snapshot_actor_count": len(snap["actors"]),
    "metadata_objects": len(objects),
    "category_counts": cats.most_common(30),
    "furniture_prefix": summary["snapshot_furniture_prefix"],
    "metadata_furniture_count": len(furniture),
    "furniture_family": summary["metadata_furniture_family_counts"][:30],
    "furniture_types": summary["metadata_furniture_type_counts"][:25],
    "keyword_hits": len(src),
    "first_15_furniture_labels": [a["label"] for a in summary["snapshot_furniture_prefix_records"][:15]],
    "out": str(OUT),
}, indent=2))
