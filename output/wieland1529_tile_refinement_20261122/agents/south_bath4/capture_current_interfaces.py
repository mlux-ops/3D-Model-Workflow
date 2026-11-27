"""Preserve and reduce new integrator evidence; no Blender or native edits."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
import json

OWN = Path(__file__).resolve().parent
AGENTS = OWN.parent
DEST = OWN / "evidence" / "coordination_r07"
SOUTH = AGENTS / "visualization" / "evidence" / "interfaces_r01" / "South-interface-probe.json"
NORTH = SOUTH.with_name("North-interface-probe.json")
expected = {SOUTH: "ac1dd8fe54cdf45b8db21462c786129b3793be587fba944307563a992326f3d5", NORTH: "7430a8608ebf2d5e27ef420680da2b1e20973363f8cada0095483801802d2304"}
source_metadata = []
parsed = {}
for path, digest in expected.items():
    data = path.read_bytes()
    actual = sha256(data).hexdigest()
    if actual != digest:
        raise RuntimeError("Interface receipt differs from integrator report: " + path.name)
    parsed[path] = json.loads(data)
    source_metadata.append({"source": path.relative_to(AGENTS).as_posix(), "bytes": len(data), "sha256": actual})

DEST.mkdir(exist_ok=False)
copies = [
    (AGENTS / "visualization" / "INTERFACE_FINDINGS_R01.md", "visualization__INTERFACE_FINDINGS_R01.md"),
    (AGENTS / "luxury_critic" / "SOURCE_EVIDENCE_REVIEW_R04.md", "luxury_critic__SOURCE_EVIDENCE_REVIEW_R04.md"),
    (OWN / "SCHEMES.md", "coordinator__SCHEMES_R03a.md"),
    (OWN / "HOUSE_PALETTE.md", "coordinator__HOUSE_PALETTE_R06.md"),
]
receipt = {"captured_utc": datetime.now(timezone.utc).isoformat(), "purpose": "Actual evaluated interface and source-critique intake; no construction or native acceptance", "files": [], "native_receipts_verified": source_metadata}
for source, name in copies:
    data = source.read_bytes()
    (DEST / name).write_bytes(data)
    receipt["files"].append({"source": source.relative_to(AGENTS).as_posix(), "snapshot": name, "bytes": len(data), "sha256": sha256(data).hexdigest(), "source_modified_utc": datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).isoformat()})

source = parsed[SOUTH]
room = next(x for x in source["rooms"] if x["name"] == "Bath 4")
assemblies = [x for x in source["fixtureAssemblies"] if x["room"] == "Bath 4"]
subset = {"extracted_utc": receipt["captured_utc"], "source_receipt": source_metadata[0], "sourceSha256": source["sourceSha256"], "sourceDateUtc": source["dateUtc"], "qualification": source["qualification"], "room": room, "fixtureAssemblies": assemblies}
(DEST / "South-Bath4-current-interfaces.json").write_text(json.dumps(subset, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

mount_terms = ["valve plate", "wall foot", "wall flange", "Wall mount", "Flush drain frame", "Square inner plate"]
selected = []
for assembly in assemblies:
    for part in assembly["parts"]:
        if not any(term.casefold() in part["object"].casefold() for term in mount_terms):
            continue
        contacts = []
        for contact in part["sourcePlaneContactCandidates"]:
            vertices = contact.get("nearestWorldVertices", [])
            contacts.append({"object": contact["object"], "axis": contact["axis"], "planeCoordinateMetres": contact["planeCoordinateMetres"], "normalSign": contact["normalSign"], "signedRangeMetres": contact["signedRangeMetres"], "nearestVertexToleranceMetres": contact.get("nearestVertexToleranceMetres"), "nearestVertexCount": len(vertices), "nearestVertexBounds": [[min(v[i] for v in vertices), max(v[i] for v in vertices)] for i in range(3)] if vertices else None})
        selected.append({"assemblyId": assembly["assemblyId"], "sku": assembly["sku"], "object": part["object"], "worldBounds": part["worldBounds"], "eligibleInActiveViewLayer": part["eligibleInActiveViewLayer"], "sourcePlaneContacts": contacts, "architectureRays": [x for x in part["nearestArchitectureFromBoundsCenter"] if x.get("hit") is not None]})
samples = room["verticalClosureSamples"]
def elevations(key):
    return [s[key]["point"][2] for s in samples if s.get(key)]
floor = elevations("floorOrShowerHost")
ceiling = elevations("overheadArchitecture")
summary = {"qualification": "Evaluated model geometry, not mounting-hole dimensions, field measurement, visible finish boundary, accepted cuts, physical bearing or assembly proof", "source_receipts": source_metadata, "sourceRoomKeys": list(room), "assemblyCount": len(assemblies), "assemblies": [{"assemblyId": a["assemblyId"], "name": a["name"], "sku": a["sku"], "parts": len(a["parts"])} for a in assemblies], "selectedParts": selected, "verticalClosure": {"samples": len(samples), "floorHits": len(floor), "ceilingHits": len(ceiling), "floorRangeMetres": [min(floor), max(floor)], "ceilingRangeMetres": [min(ceiling), max(ceiling)], "sampledFloorVariationMm": 1000*(max(floor)-min(floor)), "sampledMinFloorToCeilingMm": 1000*(min(ceiling)-max(floor))}}
(DEST / "Bath4-current-interface-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
(DEST / "INPUT_RECEIPT.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps({"captured_utc": receipt["captured_utc"], "frozen_files": len(copies), "native_receipts_verified": len(source_metadata), "assemblyCount": summary["assemblyCount"], "assemblies": summary["assemblies"], "selected_parts": len(selected), "source_room_keys": summary["sourceRoomKeys"], "verticalClosure": summary["verticalClosure"], "destination": "evidence/coordination_r07"}, indent=2))
