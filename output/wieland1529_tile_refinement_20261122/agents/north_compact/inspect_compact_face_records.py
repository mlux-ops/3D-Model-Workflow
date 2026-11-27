"""Inspect existing integrator receipts only; never open or change a native scene."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT.parent / "visualization" / "evidence" / "r01"
PROBE = EVIDENCE / "North-room-face-probe.json"
TARGETS = EVIDENCE / "finish-scope-targets.json"
probe = json.loads(PROBE.read_text(encoding="utf-8-sig"))
targets = json.loads(TARGETS.read_text(encoding="utf-8-sig"))

def shape(value):
    if isinstance(value, dict):
        return {key: type(item).__name__ for key, item in value.items()}
    if isinstance(value, list):
        return {"count": len(value), "first": shape(value[0]) if value else None}
    return type(value).__name__

def relevant(name):
    plain = name.lower().replace(" ", "").replace("-", "")
    return any(part in plain for part in ("bath4", "lowerfullbath", "lowerpowder", "powder2"))

selected = [room for room in probe["rooms"] if relevant(room["name"])]
selected_targets = [target for target in targets["targets"] if target.get("unit") == "North" and relevant(target.get("room", ""))]
result = {
    "status": "READ_ONLY_RECEIPT_INSPECTION_NOT_FINISH_EXTENT_ACCEPTANCE",
    "inputs": [{"file": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in (PROBE, TARGETS)],
    "room_names": [room["name"] for room in probe["rooms"]],
    "rooms": selected,
    "targets": selected_targets,
}
(ROOT / "COMPACT_FACE_RECORDS.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps({
    "room_names": result["room_names"],
    "selected": [{"name": room["name"], "keys": list(room), "surfaces": len(room["surfaces"]),
                  "statics_shape": shape(room.get("freshNamedStaticObjects", [])),
                  "statics": room.get("freshNamedStaticObjects", [])} for room in selected],
    "targets": [{"id": target["id"], "object": target["object"], "axis": target["axis"],
                 "plane": target["planeCoordinateMetres"], "bounds": target["originalPolygonBoundsMetres"],
                 "accepted": target.get("acceptedFinishExtent")} for target in selected_targets]
}, indent=2))

implementation_path = ROOT.parents[3] / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "verification" / "North-implementation-r01.json"
implementation = json.loads(implementation_path.read_text(encoding="utf-8-sig"))
named_states = []
for name, state in implementation["expectedObjectStates"].items():
    if relevant(name) and any(word in name.lower() for word in ("mirror", "stone", "counter", "vessel", "basin", "quartzite")):
        named_states.append({"name": name, "keys": list(state), "properties": state.get("properties"),
                             "geometry_fields": {key: value for key, value in state.items() if any(word in key.lower() for word in ("bound", "dimension", "matrix", "location"))}})
(ROOT / "COMPACT_OBJECT_STATE_INDEX.json").write_text(json.dumps({"input": str(implementation_path),
    "sha256": hashlib.sha256(implementation_path.read_bytes()).hexdigest(), "objects": named_states,
    "implementation_keys": list(implementation)}, indent=2), encoding="utf-8")
print(json.dumps({"implementation_keys": list(implementation), "matching_objects": named_states}, indent=2))
