"""Read-only offline inventory of the Unreal 5.9 snapshot exported by prime."""
import collections
import hashlib
import json
from pathlib import Path

folder = Path(__file__).resolve().parent
src = folder / "ue_snapshot_20261115.json"
blob = src.read_bytes()
data = json.loads(blob)
actors = data["actors"]
prefixes = collections.Counter(a["label"].split("_", 1)[0] for a in actors)
mesh_count = sum(len(a["components"]) for a in actors)
materials = collections.Counter(
    material
    for actor in actors
    for comp in actor["components"]
    for material in comp["materials"]
    if material
)
terms = ("1525", "1527", "1529", "1531", "1533", "1535", "1537",
         "781632", "780226", "781331", "781075", "815229",
         "306143", "815230", "305926", "W1525", "W1533")
nearby = [
    {"label": a["label"], "path": a["path"], "loc": a["loc"],
     "class": a["class"], "hidden": a["editor_hidden"],
     "components": a["components"]}
    for a in actors
    if any(term.lower() in (a["label"]+" "+
      " ".join((c["mesh"] or "").rsplit("/", 1)[-1]
               for c in a["components"])).lower()
      for term in terms)
]
summary = {
    "snapshot":str(src), "sha256":hashlib.sha256(blob).hexdigest(),
    "all_actors":len(actors),"component_count":mesh_count,
    "dirty_maps":data["dirty_maps"],"dirty_content":data["dirty_content"],
    "error_count":len(data["errors"]),
    "largest_label_prefixes":prefixes.most_common(25),
    "distinct_materials":len(materials),"top_materials":materials.most_common(20),
    "visible_NDF":sum(a["label"].startswith("NDF_") and
                      not a["editor_hidden"] for a in actors),
    "visible_NS":sum(a["label"].startswith("NS_") and
                     not a["editor_hidden"] for a in actors),
    "neighbor_identity_hits":len(nearby),"neighbor_hits":nearby
}
output=folder/"ue_snapshot_summary_20261115.json"
output.write_text(json.dumps(summary,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items()
                  if k not in ("neighbor_hits","top_materials")},indent=2))
print("output:",output)
