"""Derive room surface planes from immutable native polygon receipts; no Blender use."""
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/r01"
POWDER_BASIS = ROOT.parent / "powder_rooms/ELEVATION_BASIS.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bounds(vertices):
    return [[min(v[k] for v in vertices), max(v[k] for v in vertices)] for k in range(3)]


def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def polygon_area(vertices):
    origin = vertices[0]
    shifted = [[v[k]-origin[k] for k in range(3)] for v in vertices]
    vector = [0.0, 0.0, 0.0]
    for a, b in zip(shifted, shifted[1:] + shifted[:1]):
        value = cross(a, b)
        vector = [vector[k] + value[k] for k in range(3)]
    return math.sqrt(sum(value*value for value in vector))/2


def output(path, value):
    path = path.resolve()
    assert ROOT in path.parents
    assert not path.exists(), "Preserve prior receipt: " + str(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


tokens = {
    "North": ("Tones", "Camel and Wheat", "Indigo Edge", "North Bath 4 | Cortar Charcoal wall"),
    "South": ("Tones", "Earth Lines", "South Bath 4 | Cortar Bone Ribbed wall"),
}
inputs = []
planes = []
for unit in ("North", "South"):
    source = EVIDENCE / f"{unit}-surface-supplement.json"
    report = read_json(source)
    assert report["status"] == "READ_ONLY_SUPPLEMENT_PASS"
    inputs.append({"path": str(source), "sha256": sha256(source), "sourceBlendSha256": report["sourceSha256"]})
    for surface in report["surfaces"]:
        if not surface["eligibleInActiveViewLayer"] or not any(t in surface["material"] for t in tokens[unit]):
            continue
        grouped = defaultdict(list)
        for polygon in surface["polygons"]:
            normal = polygon["worldNormal"]
            axis = max(range(3), key=lambda k: abs(normal[k]))
            vertices = polygon["worldVertices"]
            spread = max(v[axis] for v in vertices)-min(v[axis] for v in vertices)
            if abs(normal[axis]) > 0.99999 and spread <= 1e-5:
                coordinate = sum(v[axis] for v in vertices)/len(vertices)
                key = (polygon["materialSlot"], axis, 1 if normal[axis] > 0 else -1, round(coordinate, 6))
            else:
                key = (polygon["materialSlot"], -1, 0, polygon["index"])
            grouped[key].append(polygon)
        for key, polygons in sorted(grouped.items()):
            vertices = [v for polygon in polygons for v in polygon["worldVertices"]]
            axis = key[1]
            box = bounds(vertices)
            row = {"unit": unit, "object": surface["object"], "data": surface["data"],
                   "material": surface["material"], "materialSlot": key[0],
                   "polygonIndices": [p["index"] for p in polygons], "worldBoundsMetres": box,
                   "areaSquareMetres": sum(polygon_area(p["worldVertices"]) for p in polygons),
                   "axis": "XYZ"[axis] if axis >= 0 else None, "normalSign": key[2],
                   "planeMetres": (box[axis][0]+box[axis][1])/2 if axis >= 0 else None,
                   "planeSpreadMetres": box[axis][1]-box[axis][0] if axis >= 0 else None,
                   "scopeQualification": "Existing material-slot polygons, before procedural shader masks or occlusion. Not a whole-room finish takeoff."}
            planes.append(row)

powder_basis = read_json(POWDER_BASIS)
powder_checks = []
for unit, host in (("North", "15803346"), ("South", "12384944")):
    retained = powder_basis["units"][unit]["retainedGeometry"]
    mirrors = [(name, value) for name, value in retained.items() if "mirror" in name.lower()]
    assert len(mirrors) == 1, (unit, [name for name, _ in mirrors])
    mirror_name, mirror = mirrors[0]
    for plane in planes:
        if plane["unit"] != unit or host not in plane["object"] or plane["axis"] != "Y":
            continue
        # Room-facing surface is the bound in the direction of the wall's normal.
        index = 0 if plane["normalSign"] < 0 else 1
        mirror_face = mirror["bounds"][1][index]
        powder_checks.append({"unit": unit, "wallObject": plane["object"], "wallMaterial": plane["material"],
                              "wallPolygonIndices": plane["polygonIndices"], "wallNormalSignY": plane["normalSign"],
                              "wallPlaneYMetres": plane["planeMetres"], "wallBoundsMetres": plane["worldBoundsMetres"],
                              "wallMaterialPolygonAreaSquareMetres": plane["areaSquareMetres"],
                              "retainedMirrorObject": mirror_name, "mirrorBoundsMetres": mirror["bounds"],
                              "mirrorFaceYMetres": mirror_face,
                              "wallMinusMirrorFaceMillimetres": (plane["planeMetres"]-mirror_face)*1000,
                              "qualification": "Wall plane independently derived from fresh r01 native polygon receipt. Mirror bounds cross-referenced to powder producer's r01 receipt-derived ELEVATION_BASIS, not a new physical survey. No substrate or adhesive depth established."})

result = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "OFFLINE_NATIVE_POLYGON_DERIVATION",
          "scriptSha256": sha256(Path(__file__)), "inputs": inputs,
          "powderMirrorReference": {"path": str(POWDER_BASIS), "sha256": sha256(POWDER_BASIS)},
          "planes": planes, "powderMirrorChecks": powder_checks,
          "sceneOpened": False, "sceneSaved": False, "rendered": False,
          "limitations": ["Eligible material-slot polygons are recorded before shader masks, not an automatic assignment permission.",
                          "Axis-aligned planes grouped to six decimal metres; exact vertices remain in the source supplement.",
                          "Occluded wall behind mirrors, shelves and plumbing is included in geometric area.",
                          "Physical build-up, finish gauge, adhesive, waterproofing and mirror mounting remain unverified."]}
output(EVIDENCE / "surface-plane-inventory.json", result)
print(json.dumps({"status": result["status"], "planeGroups": len(planes), "powderMirrorChecks": powder_checks}, ensure_ascii=False))
