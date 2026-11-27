"""Locate existing native measurements for compact-room fixed objects in read-only receipts."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT.parent / "visualization" / "evidence" / "r01"
FILES = ["North-native-baseline.json", "North-surface-supplement.json", "fixture-locks.json"]
results = []

def matches(value):
    if not isinstance(value, str):
        return False
    plain = value.lower().replace(" ", "").replace("-", "")
    return ("powder2" in plain or "lowerpowder" in plain) and any(word in plain for word in ("mirror", "vessel", "stone", "taj", "counter", "soap"))

def shape(value):
    if isinstance(value, dict):
        return {"type": "dict", "count": len(value)}
    if isinstance(value, list):
        return {"type": "list", "count": len(value)}
    return type(value).__name__

for filename in FILES:
    path = EVIDENCE / filename
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    hits = []
    def visit(value, trail="root"):
        if isinstance(value, dict):
            if any(matches(value.get(key)) for key in ("name", "object", "objectName", "displayName")):
                hits.append({"path": trail, "value": value})
                return
            for key, child in value.items():
                if matches(key):
                    hits.append({"path": trail + "." + key, "value": child})
                elif isinstance(child, (dict, list)):
                    visit(child, trail + "." + key)
        elif isinstance(value, list):
            for i, child in enumerate(value):
                if isinstance(child, (dict, list)):
                    visit(child, trail + f"[{i}]")
    visit(data)
    results.append({"input": filename, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "shape": {key: shape(value) for key, value in data.items()}, "hits": hits})
(ROOT / "NATIVE_DIMENSION_LOCATORS.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
for result in results:
    print(json.dumps({"input": result["input"], "shape": result["shape"], "hits": [
        {"path": hit["path"], "value": hit["value"]} for hit in result["hits"]
        if len(json.dumps(hit["value"])) < 3500
    ], "hit_count": len(result["hits"])}, indent=2))
