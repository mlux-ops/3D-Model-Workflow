"""Regenerate 1448 archived facade into owned output and recover exact patch face ranges.

Uses existing builder strictly with OUT redirected to this worker folder. This verifies
that all non-front facade triangles can be carried byte-for-byte from the actual NDF mesh.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
sys.path.insert(0, str(DOCS / "tools"))
import nearby_facade_build as builder

ARCHIVE = Path("E:/Wieland1529_site_data/phase20/nearby_detail/meshes_facade/NDF_785705.json")
OWNED_OUT = HERE / "rebuild_control"
builder.OUT = OWNED_OUT
state = {"mesh": None, "boundaries": []}
original_mesh = builder.Mesh


class TrackingMesh(original_mesh):
    def __init__(self, pivot):
        super().__init__(pivot)
        state["mesh"] = self


builder.Mesh = TrackingMesh
ctx = builder.Context()
orig_exposed = ctx.exposed


def tracked_exposed(bid, xy, outward, pivot):
    state["boundaries"].append({
        "start_triangle": len(state["mesh"].t),
        "bid": bid,
        "world_xy": [float(x) for x in xy],
        "normal_outward_xy": [float(x) for x in outward],
    })
    return orig_exposed(bid, xy, outward, pivot)


ctx.exposed = tracked_exposed
record = builder.build(ctx, "785705")
generated = OWNED_OUT / "NDF_785705.json"
same = generated.read_bytes() == ARCHIVE.read_bytes()
ends = [b["start_triangle"] for b in state["boundaries"][1:]] + [record["triangles"]]
for i, (boundary, end) in enumerate(zip(state["boundaries"], ends)):
    boundary.update({
        "index": i,
        "end_triangle_exclusive": end,
        "face_count": end - boundary["start_triangle"],
        "plan_patch": record["patches"][i],
    })
summary = {
    "archived_sha256": hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
    "reproduced_sha256": hashlib.sha256(generated.read_bytes()).hexdigest(),
    "exact_bytes_equal": same,
    "group_count": len(state["boundaries"]),
    "nonwall_retained_count": record["preserved_nonwall_triangles"],
    "groups": state["boundaries"],
}
(HERE / "group_face_ranges_1448.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps({"equal": same, "group_count": len(state["boundaries"]),
                  "front_groups": [
                      {k: b[k] for k in ("index", "start_triangle", "end_triangle_exclusive", "face_count", "normal_outward_xy")}
                      for b in state["boundaries"] if b["plan_patch"]["street_facing"] and b["plan_patch"]["width_cm"] > 500
                  ]}, indent=2))
if not same:
    raise SystemExit("The reproduced builder output differs from the archived facade; unsafe to replace a recorded face span.")
