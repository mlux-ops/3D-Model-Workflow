"""Print a bounded review of the already captured current interface inputs."""
from pathlib import Path
import json

own = Path(__file__).resolve().parent
data = json.loads((own / "evidence" / "coordination_r07" / "Bath4-current-interface-summary.json").read_text(encoding="utf-8"))
rows = []
for part in data["selectedParts"]:
    contacts = [{"host": c["object"], "axis": c["axis"], "face_m": c["planeCoordinateMetres"], "min_offset_mm": c["signedRangeMetres"][0]*1000, "rear_bounds_m": c["nearestVertexBounds"]} for c in part["sourcePlaneContacts"]]
    rows.append({"part": part["object"].split(" | ")[-1], "sku": part["sku"], "world_bounds_m": part["worldBounds"], "contact_candidates": contacts, "down_ray": next((r["hit"] for r in part["architectureRays"] if r["direction"] == [0, 0, -1]), None)})
print(json.dumps({"parts": rows, "qualification": data["qualification"]}, indent=2))
