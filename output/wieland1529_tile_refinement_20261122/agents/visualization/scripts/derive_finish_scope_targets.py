"""Record exact candidate planes from read-only r01 evidence, without accepting finish extents."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence/r01"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bounds(points):
    return [[min(v[k] for v in points), max(v[k] for v in points)] for k in range(3)]


reports = {unit: read(EVIDENCE / f"{unit}-room-face-probe.json") for unit in ("North", "South")}
archive = ROOT / "scripts/inspect_room_faces_r01.py"
assert all(report["status"] == "READ_ONLY_ROOM_FACE_PROBE_PASS" for report in reports.values())
assert all(report["scriptSha256"] == sha(archive) for report in reports.values()), "r01 probe archive must match both native receipts"
targets = [
    ("N2_controls_and_vanity_wall", "North", "Bath 2", "12459687", 0, -12.293704987, -1),
    ("N2_copper_back_wall", "North", "Bath 2", "12459747", 1, 22.421659470, -1),
    ("N2_niche_back", "North", "Bath 2", "12459747", 1, 22.510559082, -1),
    ("N2_niche_sill", "North", "Bath 2", "12459747", 2, 6.502399921, 1),
    ("N2_niche_head", "North", "Bath 2", "12459747", 2, 6.959599972, -1),
    ("N2_partial_height_wet_face", "North", "Bath 2", "15501471", 0, -13.716104507, 1),
    ("N3_vanity_backing_wall", "North", "Bath 3", "16437951", 0, -13.766904831, 1),
    ("N4_existing_fitting_wall_host", "North", "Bath 4", "16275500", 1, 23.415433884, 1),
    ("NLPW_existing_feature_plane", "North", "Powder 2", "18798112", 1, 21.188171387, 1),
    ("S2_vanity_backing_wall", "South", "Bath 2", "12590818", 0, -7.442304611, 1),
    ("S3_vanity_backing_wall", "South", "Bath 3", "10870528", 0, -1.225654602, -1),
    ("S4_shared_wet_and_vanity_plane", "South", "Bath 4", "16428814", 0, -1.320904613, -1),
]
selected = []
for label, unit, room_name, object_id, axis, coordinate, sign in targets:
    room = next(row for row in reports[unit]["rooms"] if row["name"] == room_name)
    wall = next(row for row in room["surfaces"] if object_id in row["object"])
    polygons = [polygon for polygon in wall["polygons"]
                if polygon["worldNormal"][axis]*sign > .99999
                and max(abs(v[axis]-coordinate) for v in polygon["worldVertices"]) < .00002]
    assert polygons, label
    selected.append({"id": label, "unit": unit, "room": room_name, "object": wall["object"], "data": wall["data"],
                     "axis": "XYZ"[axis], "planeCoordinateMetres": coordinate, "normalSign": sign,
                     "originalPolygonIndices": [polygon["index"] for polygon in polygons],
                     "originalPolygonBoundsMetres": bounds([v for polygon in polygons for v in polygon["worldVertices"]]),
                     "materialSlots": sorted({polygon["materialSlot"] for polygon in polygons}),
                     "assignedMaterialNames": sorted({polygon["material"] for polygon in polygons if polygon["material"]}),
                     "originalPolygons": [{key: value for key, value in polygon.items() if key != "searchClippedVertices"} for polygon in polygons],
                     "acceptedFinishExtent": False,
                     "qualification": "Exact original source polygons selected by plane and facing direction. Their full bounds can extend beyond the room or above its finished ceiling; an accepted finish mask is still required."})
by_id = {row["id"]: row for row in selected}
niche = {"floorReferenceZMetres": 5.283199787139893,
         "backYMetres": by_id["N2_niche_back"]["planeCoordinateMetres"],
         "frontYMetres": by_id["N2_copper_back_wall"]["planeCoordinateMetres"],
         "sillZMetres": by_id["N2_niche_sill"]["planeCoordinateMetres"],
         "headZMetres": by_id["N2_niche_head"]["planeCoordinateMetres"]}
niche["modeledDepthMillimetres"] = (niche["backYMetres"]-niche["frontYMetres"])*1000
niche["modeledClearHeightMillimetres"] = (niche["headZMetres"]-niche["sillZMetres"])*1000
niche["modeledSillAboveFloorMillimetres"] = (niche["sillZMetres"]-niche["floorReferenceZMetres"])*1000
niche["qualification"] = "Native model geometry, not field dimensions or a tested waterproofing/slope detail. Back extends into adjoining host limits; do not treat its full width as a measured visible opening."
result = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "READ_ONLY_FINISH_SCOPE_TARGETS_NOT_ACCEPTED",
          "builderSha256": sha(Path(__file__)), "originalProbeArchive": {"path": str(archive), "sha256": sha(archive)},
          "inputs": [{"unit": unit, "path": str(EVIDENCE/f"{unit}-room-face-probe.json"),
                      "sha256": sha(EVIDENCE/f"{unit}-room-face-probe.json"), "sourceBlendSha256": report["sourceSha256"]} for unit, report in reports.items()],
          "targets": selected, "northBath2Niche": niche,
          "qualificationCorrection": "The immutable r01 ray receipt described glass as omitted too broadly. Separate non-wall objects were omitted; integrated glass in the North Bath 3 shower host was included and correctly labeled in its raw hits. It is not a tile candidate. Camera rays can pass through omitted mirrors/openings to a reverse wall face.",
          "sceneOpened": False, "sceneSaved": False, "rendered": False}
destination = EVIDENCE / "finish-scope-targets.json"
assert not destination.exists()
destination.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"status": result["status"], "targetPlanes": len(selected), "probeArchiveHashMatched": True,
                  "northBath2Niche": niche, "sceneOpened": False}, ensure_ascii=False))
