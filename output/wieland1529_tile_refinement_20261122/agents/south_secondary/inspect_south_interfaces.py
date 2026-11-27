"""Extract existing South room face records without opening or editing a model."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
ROOT = Path(__file__).resolve().parent
VIS = ROOT.parent / "visualization" / "evidence" / "r01"
files = ["finish-scope-targets.json", "South-room-face-probe.json"]
sources = {}
for name in files:
    raw = (VIS / name).read_bytes()
    sources[name] = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "data": json.loads(raw)}
targets = [row for row in sources[files[0]]["data"]["targets"] if row.get("unit") == "South" and row.get("room") in ("Bath 2", "Bath 3")]
probe = sources[files[1]]["data"]
rooms = [row for row in probe.get("rooms", []) if row.get("name") in ("Bath 2", "Bath 3")]
static_summaries = []
for room in rooms:
    named = room.get("freshNamedStaticObjects", [])
    summary = {"room": room["name"], "container_type": type(named).__name__, "count": len(named)}
    if isinstance(named, list):
        summary["first_record_keys"] = list(named[0]) if named and isinstance(named[0], dict) else []
        summary["names"] = [r.get("name", r.get("object", "unnamed")) for r in named if isinstance(r,dict)]
        summary["records"] = named
    elif isinstance(named, dict):
        summary["record_keys"] = list(named)
    static_summaries.append(summary)
observations = []
for room in rooms:
    target_row = next(t for t in targets if t["room"] == room["name"])
    plane = target_row["planeCoordinateMetres"]
    sign = target_row["normalSign"]
    for item in room.get("freshNamedStaticObjects", []):
        bounds = item.get("worldBounds")
        if not bounds:
            continue
        if item.get("kind") in ("vanity", "toilet", "basin"):
            near_x = bounds[0][0] if sign > 0 else bounds[0][1]
            observations.append({"room":room["name"], "object":item["name"], "kind":item["kind"], "signed_aabb_gap_to_v_plane_mm":sign*(near_x-plane)*1000, "qualification":"Bounding-box relationship to an infinite source plane; not an evaluated contact/clearance or construction test."})
        if item.get("kind") == "tub":
            observations.append({"room":room["name"], "object":item["name"], "kind":"tub", "aabb_size_inches":[(b-a)/0.0254 for a,b in bounds], "qualification":"Recorded object name and source bounding box are not a verified installed product or finished tub junction."})
payload = {
    "generated_utc": datetime.now(timezone.utc).isoformat(),
    "status": "READ_ONLY_SOURCE_SUBSET_NOT_ACCEPTED_FINISH_EXTENTS",
    "sources": {name: {"path": str(VIS/name), "sha256": r["sha256"], "bytes": r["bytes"]} for name,r in sources.items()},
    "source_blend_sha256": probe.get("sourceSha256"),
    "targets": targets,
    "static_records": static_summaries,
    "derived_observations": observations,
    "limits": "Original host polygons and search envelopes are not approved room boundaries, field measurements, assembly clearances or tile cuts.",
}
target = ROOT / "evidence" / "south-face-subset-r03.json"
target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
print(json.dumps({
    "subset": str(target),
    "target_count": len(targets),
    "probe_top_keys": list(probe),
    "room_keys": {r["name"]:list(r) for r in rooms},
    "derived_observations": observations,
    "targets": [{k:t.get(k) for k in ["id","room","object","axis","planeCoordinateMetres","normalSign","originalPolygonBoundsMetres","materialSlots","acceptedFinishExtent"]} for t in targets]
}, indent=2))

