"""Summarize existing read-only receipts before a bounded interface probe."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/r01"
locks = json.loads((EVIDENCE / "fixture-locks.json").read_text(encoding="utf-8"))
for unit in ("North", "South"):
    native = json.loads((EVIDENCE / f"{unit}-native-baseline.json").read_text(encoding="utf-8"))
    states = native["objectStates"]
    print(json.dumps({"unit": unit, "ceilingRoofMeshes": [name for name, state in states.items() if state["type"] == "MESH" and any(token in name.lower() for token in ("ceiling", "roof"))]}))
    for room in locks[unit]["rooms"]:
        if "primary" in room["name"].lower():
            continue
        groups = [group for group in locks[unit]["assemblies"] if group["room"] == room["name"]]
        print(json.dumps({"unit": unit, "room": room["name"], "bounds": room["bounds"],
                          "static": [{"kind": row["kind"], "name": row["name"]} for row in room["static"]],
                          "fixtureAssemblies": [{"metadataKeys": list(group["reviewMetadata"]),
                                                  "identity": {key: val for key, val in group["reviewMetadata"].items() if key in ("id", "name", "label", "kind", "product", "host")},
                                                  "objectCount": len(group["expectedObjects"]),
                                                  "objects": list(group["expectedObjects"]) if (unit == "South" and room["name"] == "Bath 4") or any("15757001" in name for name in group["expectedObjects"]) else []} for group in groups]}, ensure_ascii=False))
