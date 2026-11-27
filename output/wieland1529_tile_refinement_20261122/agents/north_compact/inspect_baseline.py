"""Read existing JSON receipts only; emit scoped evidence for North compact baths."""
from pathlib import Path
import hashlib
import json
import re

ROLE = Path(__file__).resolve().parent
REPO = ROLE.parents[3]
BASE = REPO / "output/wieland_bathroom_continuation_20261122/native"

def load(rel):
    path = BASE / rel
    return json.loads(path.read_text(encoding="utf-8-sig"))

def shape(value):
    if isinstance(value, dict):
        return {k: type(v).__name__ for k, v in value.items()}
    if isinstance(value, list):
        return {"type": "list", "count": len(value), "first": shape(value[0]) if value else None}
    return type(value).__name__

implementation = load("delivery/verification/North-implementation-r01.json")
verification = load("delivery/verification/North-final-verification-r01.json")
reviewer = load("review_r01/North-review-data.json")
pattern = re.compile(r"north.*(?:bath\s*4|powder\s*2)|lower powder", re.I)
objects = []
for name, state in implementation["expectedObjectStates"].items():
    if pattern.search(name) or pattern.search(json.dumps(state.get("properties", {}))):
        objects.append({"name": name, "type": state.get("type"), "materials": state.get("materials"), "properties": state.get("properties"), "hideRender": state.get("hideRender"), "hidden": state.get("hidden")})
materials = sorted({m for state in implementation["expectedObjectStates"].values() for m in state.get("materials", []) if isinstance(m, str) and re.search(r"tile|cortar|powder|indigo|stone|limestone", m, re.I)})
tile_checks = [x for x in verification["tileChecks"] if "Bath 4" in x["name"]]
manifest = load("delivery/review/review-manifest.json")
images = []
for item in manifest["finalViews"]:
    if item["unit"] == "North" and item["label"] in {"Bath-4-shower", "Bath-4-overview", "Powder-2-vanity", "Correction-north-5-33"}:
        path = BASE / "delivery/review" / item["relativePath"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        images.append({**item, "observedSha256": digest, "hashMatch": digest == item["sha256"]})
rooms = [r for r in reviewer if re.search(r"bath\s*4|powder\s*2|lower powder", r.get("name", ""), re.I)]
result = {"status": "READ-ONLY RECEIPT EXTRACT; NOT LIVE MODEL OR SCHEDULE VERIFICATION", "sourceModelSha256": verification["fileSha256"], "objects": objects, "materialNamesAcrossNorth": materials, "bath4TileChecks": tile_checks, "reviewerShape": shape(reviewer), "reviewerRooms": rooms, "images": images}
target = ROLE / "BASELINE_EVIDENCE.json"
target.write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps({"output": str(target), "matchedObjects": len(objects), "bath4TileChecks": len(tile_checks), "renderHashesPass": all(i["hashMatch"] for i in images), "relevantObjects": [{"name": o["name"], "materials": o["materials"]} for o in objects if not re.search(r"faucet|spout|stem|arm|mount|hose|shower|mixer|retaining|base|escutcheon|valve|holder|control", o["name"], re.I)], "rooms": [{"name": r.get("name"), "bounds": r.get("bounds"), "notes": r.get("notes"), "static": r.get("static"), "catalog": r.get("catalog")} for r in rooms]}, indent=2))
