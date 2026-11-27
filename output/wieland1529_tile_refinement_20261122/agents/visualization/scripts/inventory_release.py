"""Read r01 release evidence; write only visualization inventory. Never open/save Blender."""
from pathlib import Path
import ast
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
PRIOR = PROJECT / "output/wieland_bathroom_continuation_20261122/native"
DELIVERY = PRIOR / "delivery"
EVIDENCE = ROOT / "evidence/r01"

def out_path(relative):
    path = (ROOT / relative).resolve()
    if ROOT not in path.parents:
        raise ValueError("Write outside visualization folder: " + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def write_json(relative, value):
    path = out_path(relative)
    if path.exists():
        raise FileExistsError("Preserve receipt; choose a new revision: " + str(path))
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    return path

def constants_from_script(path):
    result = {}
    for node in ast.parse(path.read_text(encoding="utf-8-sig")).body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id in ("wet", "dry", "diagnostics", "framing"):
                    result[target.id] = ast.literal_eval(node.value)
    return result

def main():
    summary = read_json(DELIVERY / "verification/SUMMARY.json")
    gallery = read_json(DELIVERY / "review/review-manifest.json")
    camera_constants = constants_from_script(PRIOR / "render_review.py")
    sources, fixture_locks, materials, inventory, cameras = [], {}, {}, [], {}
    for model in summary["models"]:
        unit = model["unit"]
        source = DELIVERY / model["model"]
        source_sha = sha(source)
        if source.stat().st_size != model["bytes"] or source_sha != model["sha256"]:
            raise ValueError("Released model differs from SUMMARY: " + str(source))
        sources.append({"unit": unit, "path": str(source), "bytes": source.stat().st_size,
                        "sha256": source_sha, "summaryMatch": True})
        verified = read_json(DELIVERY / "verification" / f"{unit}-final-verification-r01.json")
        implementation = read_json(DELIVERY / "verification" / f"{unit}-implementation-r01.json")
        current = read_json(PRIOR / "checks" / f"{unit}-final-r01.json")
        rooms = read_json(PRIOR / "review_r01" / f"{unit}-review-data.json")
        states = implementation["expectedObjectStates"]
        fixtures = []
        room_rows = []
        for room in rooms:
            room_name = room.get("name", room.get("title", room.get("room", "UNRESOLVED")))
            room_rows.append({**{k: v for k, v in room.items() if k != "fixtures"},
                              "fixtureCount": len(room["fixtures"])})
            for fixture in room["fixtures"]:
                names = fixture["objects"]
                missing = [name for name in names if name not in states]
                if missing:
                    raise ValueError("Fixture references missing from baseline: " + repr(missing))
                fixtures.append({"room": room_name, "reviewMetadata": fixture,
                                 "expectedObjects": {name: states[name] for name in names}})
        fixture_locks[unit] = {"source": str(PRIOR / "review_r01" / f"{unit}-review-data.json"),
                               "assemblyCount": len(fixtures), "rooms": room_rows,
                               "assemblies": fixtures}
        material_rows = []
        for material in verified["tileChecks"]:
            users = material["visibleUsers"]
            material_rows.append({**material,
                "allUsers": [name for name, state in states.items() if material["name"] in state["materials"]],
                "visibleObjectStates": {name: states[name] for name in users},
                "productIdentityStatus": "Modeled name/source string only; manufacturer/SKU/wet suitability require independent QA"})
        materials[unit] = material_rows
        camera_states = {name: state for name, state in states.items() if state["type"] == "CAMERA"}
        render_receipts = {tag: read_json(DELIVERY / "verification" / f"{unit}-render-{tag}.json")
                           for tag in ("final-r01", "framing-r02")}
        cameras[unit] = {"existingCameraStates": camera_states,
                         "nativeCameraInventory": current["cameras"],
                         "scriptViewDefinitions": {key: value[unit] for key, value in camera_constants.items()},
                         "renderReceipts": render_receipts,
                         "selectedViews": [v for v in gallery["finalViews"] if v["unit"] == unit],
                         "missingFromOldReceipts": ["sensor fit/width/height for temporary camera", "full camera matrix in render receipt", "world/light/color-management snapshots", "render seed"]}
        inventory.append({"unit": unit, "rooms": room_rows, "assemblies": len(fixtures),
                          "fixtureObjectNames": len({name for f in fixtures for name in f["expectedObjects"]}),
                          "source": sources[-1], "objects": len(states),
                          "tileMaterials": len(material_rows),
                          "layoutOrigins": sum(len(m["origins"]) for m in material_rows),
                          "packedImages": sum(bool(i["packed"]) for i in verified["packedImages"]),
                          "geometryUvCurveFingerprint": verified["geometryUvCurveFingerprint"],
                          "materialGraphFingerprint": verified["materialGraphFingerprint"],
                          "cameras": len(camera_states), "nativeReauditStatus": "PENDING"})
    if sum(item["assemblies"] for item in inventory) != 85:
        raise ValueError("Expected 85 fixture assemblies")
    view_checks = []
    for view in gallery["finalViews"]:
        path = DELIVERY / "review" / view["relativePath"]
        actual_sha = sha(path)
        if actual_sha != view["sha256"]:
            raise ValueError("Gallery image hash differs: " + str(path))
        view_checks.append({**view, "path": str(path), "bytes": path.stat().st_size, "hashMatch": True})
    result = {"dateUtc": datetime.now(timezone.utc).isoformat(),
              "status": "SOURCE_BYTES_AND_EXISTING_RECEIPTS_INVENTORIED; NATIVE_REAUDIT_PENDING",
              "sourceRoot": str(PRIOR), "models": inventory,
              "galleryViews": view_checks, "rooms": sum(len(i["rooms"]) for i in inventory),
              "assemblies": 85, "originalFilesWritten": False,
              "limitations": ["Existing native receipts are prior evidence, not a new native reopen.",
                              "Model material names are not verified product identities.",
                              "Inherited South Cycles 72 > 64 closure warning has no isolated originating material."]}
    files = [("baseline-sources.json", sources), ("source-inventory.json", result),
             ("fixture-locks.json", fixture_locks), ("tile-assignment-register.json", materials),
             ("camera-parity.json", cameras)]
    for name, content in files:
        write_json("evidence/r01/" + name, content)
    for item in inventory:
        print(json.dumps({key: item[key] for key in ("unit", "assemblies", "fixtureObjectNames", "objects", "tileMaterials", "layoutOrigins", "packedImages", "cameras")}, ensure_ascii=False))
        for material in materials[item["unit"]]:
            print(json.dumps({"unit": item["unit"], "material": material["name"], "source": material["source"],
                              "visibleUsers": material["visibleUsers"], "origins": material["origins"]}, ensure_ascii=False))
    print(json.dumps({"status": "INVENTORY_WRITTEN", "directory": str(EVIDENCE),
                      "rooms": result["rooms"], "assemblies": 85, "verifiedGalleryImages": len(view_checks)}))

if __name__ == "__main__":
    main()
