"""Summarize immutable interface receipts offline; no Blender or source writes."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evidence/interfaces_r01"

def box(points):
    return [[min(p[k] for p in points), max(p[k] for p in points)] for k in range(3)] if points else None

def grouped_hits(samples, field):
    groups = defaultdict(list)
    for sample in samples:
        hit = sample[field]
        key = (hit["object"], round(hit["point"][2], 6), tuple(round(v, 6) for v in hit["worldNormal"])) if hit else (None, None, None)
        groups[key].append(sample)
    return [{"object": key[0], "zMetres": key[1], "normal": key[2], "sampleCount": len(rows),
             "sampleOrigins": [row["origin"] for row in rows],
             "materials": sorted({row[field]["material"] or "" for row in rows if row[field]})} for key, rows in groups.items()]

result = {"qualification": "Offline summaries of exact native observations. Rays are sample points; bounds and infinite-plane distances are not finish quantities, physical support, assembly clearance or visibility acceptance.", "units": {}}
for unit in ("North", "South"):
    path = OUTPUT / f"{unit}-interface-probe.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["status"] == "READ_ONLY_INTERFACE_PROBE_PASS"
    assert all(raw[key] for key in ("allObjectStatesUnchanged", "geometryAndMaterialFingerprintsUnchanged", "sourceAndStagedBytesUnchanged"))
    unit_row = {"receiptSha256": hashlib.sha256(path.read_bytes()).hexdigest(), "receiptBytes": path.stat().st_size,
                "sourceSha256": raw["sourceSha256"], "rooms": [], "targets": [], "assemblies": []}
    for room in raw["rooms"]:
        floors = defaultdict(list)
        for face in room["candidateFloorPolygons"]:
            floors[(face["object"], face["material"], tuple(round(n, 6) for n in face["worldNormal"]))].append(face)
        unit_row["rooms"].append({"name": room["name"], "planningBounds": room["planningBounds"],
            "overheadGroups": grouped_hits(room["verticalClosureSamples"], "overheadArchitecture"),
            "floorGroups": grouped_hits(room["verticalClosureSamples"], "floorOrShowerHost"),
            "floorFaceGroups": [{"object": key[0], "material": key[1], "normal": key[2], "count": len(faces),
                                 "polygonIds": [face["evaluatedPolygonIndex"] for face in faces],
                                 "worldBounds": box([p for face in faces for p in face["worldVertices"]])} for key, faces in floors.items()],
            "fixedObjects": [{key: obj.get(key) for key in ("object", "worldBounds", "eligibleInActiveViewLayer", "vertexCount", "polygonCount")} for obj in room["fixedObjects"]]})
    for target in raw["targets"]:
        sections = defaultdict(list)
        for section in target["architecturalSections"]:
            key = (section["object"], section["kind"], tuple(round(n, 6) for n in section["worldNormal"]))
            sections[key].append(section)
        unit_row["targets"].append({key: value for key, value in target.items() if key not in ("architecturalSections", "qualification")} |
            {"sections": [{"object": key[0], "kind": key[1], "normal": key[2], "polygonCount": len(rows),
                           "polygonIds": [row["evaluatedPolygonIndex"] for row in rows],
                           "worldBounds": box([p for row in rows for p in row["intersectionWorldPoints"]])} for key, rows in sections.items()]})
    for assembly in raw["fixtureAssemblies"]:
        unit_row["assemblies"].append({key: value for key, value in assembly.items() if key != "parts"} |
            {"parts": [{"object": part["object"], "worldBounds": part.get("worldBounds"),
                        "nearestArchitectureFromBoundsCenter": part.get("nearestArchitectureFromBoundsCenter", []),
                        "sourcePlaneContactCandidates": [{key: value for key, value in contact.items() if key not in ("nearestWorldVertices", "qualification")} |
                            {"nearestVertexBounds": box(contact["nearestWorldVertices"]), "nearestVertexCount": len(contact["nearestWorldVertices"])}
                            for contact in part.get("sourcePlaneContactCandidates", [])]} for part in assembly["parts"]]})
    result["units"][unit] = unit_row

destination = OUTPUT / "interface-summary.json"
assert not destination.exists()
destination.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
for unit, data in result["units"].items():
    print(json.dumps({"unit": unit, "receiptSha256": data["receiptSha256"], "receiptBytes": data["receiptBytes"]}, ensure_ascii=True))
    for room in data["rooms"]:
        print(json.dumps({"room": room["name"], "overhead": [{key: value for key, value in group.items() if key != "sampleOrigins"} for group in room["overheadGroups"]],
                          "floor": [{key: value for key, value in group.items() if key != "sampleOrigins"} for group in room["floorGroups"]],
                          "floorFaceGroupCount": len(room["floorFaceGroups"]), "fixedObjectCount": len(room["fixedObjects"])}, ensure_ascii=True))
print("INTERFACE_SUMMARY_WRITTEN " + str(destination))
