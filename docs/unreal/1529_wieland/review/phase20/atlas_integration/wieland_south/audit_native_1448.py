"""Read-only quantitative audit of existing NDF_785705 native-derived offline meshes.

Output is written exclusively into the accompanying wieland_south worker folder.
The live Unreal Editor is never contacted. Source meshes/receipts are never modified.
"""
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
DATA = Path("E:/Wieland1529_site_data/phase20/nearby_detail")
SOURCE = DATA / "meshes_clean/ND_785705.json"
MESH = DATA / "meshes_facade/NDF_785705.json"
MESH_RECORD = DATA / "meshes_facade/NDF_785705.record.json"
PHASE = DOCS / "review/phase20/nearby_detail"
BID = "785705"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def get_receipt():
    for line in (PHASE / "importfacade_records.jsonl").read_text(encoding="utf8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("county_id") == BID:
            return row
    raise ValueError("No matching saved native import receipt")


source = json.loads(SOURCE.read_text(encoding="utf8"))
mesh = json.loads(MESH.read_text(encoding="utf8"))
record = json.loads(MESH_RECORD.read_text(encoding="utf8"))
receipt = get_receipt()
assert mesh["name"] == "NDF_785705"
assert record["county_id"] == BID and receipt["county_id"] == BID
assert source["pivot"] == mesh["pivot"]
vertices = np.asarray(mesh["vertices"], dtype=np.float64)
tris = np.asarray(mesh["triangles"], dtype=np.int64)
mats = np.asarray(mesh["tri_mat"], dtype=np.int64)
svertices = np.asarray(source["vertices"], dtype=np.float64)
stris = np.asarray(source["triangles"], dtype=np.int64)
smats = np.asarray(source["tri_mat"], dtype=np.int64)
assert len(tris) == len(mats) == receipt["triangles"]
assert abs(vertices[:, 2].max() - svertices[:, 2].max()) < .00001
assert len(record["opening_ray_probes"]) == record["windows"] + record["doors"]


def quantized(t, digits=3):
    return tuple(round(float(x), digits) for x in t)


glass_pairs = []
glass_indices = np.where(mats == 3)[0]
assert len(glass_indices) % 2 == 0
for a, b in zip(glass_indices[::2], glass_indices[1::2]):
    assert b == a + 1, "Expected consecutive 2-triangle glazing quad"
    p = np.concatenate((vertices[tris[a]], vertices[tris[b]]))
    cr = np.cross(p[1] - p[0], p[2] - p[0])
    normal = cr / np.linalg.norm(cr)
    # Four corners of each rectangle duplicate across triangles.
    unique = np.unique(np.round(p, 6), axis=0)
    assert len(unique) == 4, "Expected four corner glazing rectangle"
    z0, z1 = float(p[:, 2].min()), float(p[:, 2].max())
    xy = p[:, :2]
    # Width projected perpendicular to horizontal face normal.
    tangent = np.array([-normal[1], normal[0]])
    projections = xy @ tangent
    width_cm = float(projections.max() - projections.min())
    # A real semicircular head would require variable top Z across the width.
    top_points = unique[np.isclose(unique[:, 2], z1, atol=1e-5)]
    glass_pairs.append({
        "triangle_pair": [int(a), int(b)],
        "normal_xy": quantized(normal[:2]),
        "plane_coordinate_cm": round(float(unique[0, :2] @ normal[:2]), 3),
        "center_local_cm": quantized(unique.mean(axis=0)),
        "width_cm": round(width_cm, 3),
        "sill_local_z_cm": round(z0, 3),
        "head_local_z_cm": round(z1, 3),
        "top_corner_count": len(top_points),
        "closed_rectangle": len(unique) == 4 and len(top_points) == 2,
    })

assert len(glass_pairs) == 37, f"Expected 37 generated glass rectangles, got {len(glass_pairs)}"
assert all(row["closed_rectangle"] for row in glass_pairs)

planes = defaultdict(list)
for g in glass_pairs:
    key = (g["normal_xy"], round(g["plane_coordinate_cm"], 1))
    planes[key].append(g)
groups = []
for key, items in sorted(planes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
    levels = defaultdict(list)
    for item in items:
        levels[(round(item["sill_local_z_cm"], 1), round(item["head_local_z_cm"], 1))].append(item)
    rows = []
    for (lo, hi), windows in sorted(levels.items()):
        rows.append({
            "sill_local_cm": lo,
            "head_local_cm": hi,
            "openings": len(windows),
            "widths_cm": sorted({round(w["width_cm"], 1) for w in windows}),
        })
    groups.append({
        "normal_xy": key[0],
        "glazing_plane_cm": key[1],
        "openings": len(items),
        "rows": rows,
    })

outside = {
    "source": {
        "name": source.get("name"),
        "mesh_path": str(SOURCE),
        "sha256": digest(SOURCE),
        "vertex_count": len(svertices),
        "triangle_count": len(stris),
        "triangles_by_material_index": dict(sorted(Counter(int(x) for x in smats).items())),
        "pivot_cm": source["pivot"],
        "local_xyz_min_cm": quantized(svertices.min(axis=0)),
        "local_xyz_max_cm": quantized(svertices.max(axis=0)),
    },
    "imported_facade": {
        "mesh_path": str(MESH),
        "sha256": digest(MESH),
        "record_path": str(MESH_RECORD),
        "record_sha256": digest(MESH_RECORD),
        "asset": receipt["asset"],
        "actor": receipt["actor"],
        "nanite": receipt["nanite"],
        "uv_channels": receipt["uv_channels"],
        "import_receipt_initial_visible": receipt["visible"],
        "triangles": len(tris),
        "vertices": len(vertices),
        "triangles_by_material_index": dict(sorted(Counter(int(x) for x in mats).items())),
        "local_xyz_min_cm": quantized(vertices.min(axis=0)),
        "local_xyz_max_cm": quantized(vertices.max(axis=0)),
        "materials_in_slot_order": receipt["materials"],
        "windows_recorded": record["windows"],
        "doors_recorded": record["doors"],
        "generated_rectangular_glazing_quads": len(glass_pairs),
        "true_semicircular_glazed_heads": 0,
        "true_arched_reveal_edges": 0,
        "true_arched_pale_stone_voussoir_profiles": 0,
        "measured_top_cm": record["measured_top_cm"],
        "output_top_cm": record["output_top_cm"],
        "storeys": record["storeys"],
        "storey_basis": record["storeys_source"],
        "procedural_floor_height_cm": record["floor_height_cm"],
        "recess_depth_mm": record["recess_depth_mm"],
        "frame_width_mm": record["frame_width_mm"],
        "roof_nonwall_triangles_preserved": record["preserved_nonwall_triangles"],
        "party_wall_patches_without_openings": record["party_wall_patches_without_openings"],
        "openings_rejected_source_intersections": record["openings_rejected_thin_or_overlapping_source_wall"],
        "flat_rectangular_glazing_plane_groups": groups,
        "all_opening_rectangles_local": glass_pairs,
        "source_facade_patch_summary": record["patches"],
    },
    "comparison_and_limits": {
        "photo_observed_lower_arched_bays": 3,
        "photo_arch_shape": "three tall semicircular-head lower residential windows, pale stone surrounds; recessed elevated right-side entry and guard/fence",
        "native_arches_present": False,
        "verdict": "REVISION_REQUIRED_ON_COPY",
        "why": "All 37 generated glazing openings consist of two triangles with only four rectangle corners and two flat top corners; builder cuts shapely.box, adds straight lintels, no arch interpolation. Recorded imported facade has no stone arch geometry.",
        "native_import_geometry_pass_only": "Roof/top unchanged and glass recess QC passes, but photographic match of arches never tested",
        "source_dimensions_basis": "Measured source ND_785705 pivot and height, never photo-scaled; source geometry used as limits",
    }
}
(HERE / "audit_1448_native_evidence.json").write_text(json.dumps(outside, indent=2) + "\n", encoding="utf-8")
print(json.dumps({
    "source_bbox": outside["source"]["local_xyz_min_cm"], "source_max": outside["source"]["local_xyz_max_cm"],
    "source_tris": outside["source"]["triangle_count"],
    "facade_tris": len(tris), "facade_material_counts": outside["imported_facade"]["triangles_by_material_index"],
    "glass_rectangles": len(glass_pairs), "glazing_planes": groups,
    "facade_patch_street": [p for p in record["patches"] if p["street_facing"]], 
}, indent=2))
