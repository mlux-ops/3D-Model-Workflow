"""Print bounded selections from the native interface summary; no files are changed."""
from pathlib import Path
import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument("scope", choices=("north_powder", "north_lower_powder", "south_powder", "north2", "south4", "all_closures"))
parser.add_argument("--fixtures-only", action="store_true")
parser.add_argument("--surfaces-only", action="store_true")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
data = json.loads((root / "evidence/interfaces_r01/interface-summary.json").read_text(encoding="utf-8"))

def emit(value):
    print(json.dumps(value, ensure_ascii=True, separators=(",", ":")))

def short_section(section):
    return {key: section[key] for key in ("object", "kind", "normal", "polygonIds", "worldBounds")}

for unit, info in data["units"].items():
    if args.scope.startswith("north") and unit != "North" or args.scope.startswith("south") and unit != "South":
        continue
    powder_name = "Powder 2" if args.scope == "north_lower_powder" else "Powder Room"
    wanted = [room for room in info["rooms"] if args.scope == "all_closures" or ("powder" in args.scope and room["name"] == powder_name) or (args.scope == "north2" and room["name"] == "Bath 2") or (args.scope == "south4" and room["name"] == "Bath 4")]
    for room in wanted:
        if not args.fixtures_only:
            emit({"unit": unit, "room": room["name"], "fixedObjects": room["fixedObjects"]})
        if args.scope in ("south4", "north2") and not args.fixtures_only:
            emit({"room": room["name"], "floorFaceGroups": room["floorFaceGroups"]})
        for target in info["targets"]:
            if target["room"] != room["name"] or args.fixtures_only:
                continue
            emit({key: value for key, value in target.items() if key != "sections"} | {"sections": [short_section(section) for section in target["sections"] if section["kind"] == "wall" or section["kind"] in ("ceiling", "floor", "roof") and abs(section["normal"][2]) > .9]})
        for assembly in info["assemblies"]:
            if assembly["room"] != room["name"] or args.surfaces_only:
                continue
            if args.scope == "north2" and assembly["sku"] != "15757001":
                continue
            keep = []
            for part in assembly["parts"]:
                name = part["object"].lower()
                if args.scope == "south4" and not any(token in name for token in ("plate", "wall foot", "flange", "wall mount", "flush drain frame", "recessed perimeter")):
                    continue
                keep.append(part)
            if keep:
                emit({key: assembly[key] for key in ("assemblyId", "name", "sku", "legacyHost")} | {"parts": keep})
