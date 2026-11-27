"""Copy-only R08 route splicer. Never edits the R07 input.

Requires a PASS_CANDIDATE_ONLY native read-only probe for the exact source SHA.
Preserves original source points byte-for-byte as JSON values and preserves
all non-point fields including look_sequence. Rejects schemas with implicit
point-index dependencies; the prime must resolve those manually.
"""
import copy
import hashlib
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CONFIG = HERE / "R08_PROBE_CONFIG.json"
PROOF = HERE / "R08_NATIVE_PROBE.json"
OUT = HERE / "Third_Fourth_Roof_R08_Upper_Stair_Connectors.json"
AUDIT = HERE / "R08_CANDIDATE_AUDIT.json"


def as_xyz(point):
    if not isinstance(point, list) or len(point) != 3 or any(
        not isinstance(v, (int, float)) or isinstance(v, bool) or
        not math.isfinite(float(v)) for v in point
    ):
        raise ValueError("Source points must be plain [x,y,z] triplets; schema requires manual review.")
    return [float(v) for v in point]


def indexed_reference_present(item, path="root"):
    """Fail closed if inserting points would shift externally referenced route indices."""
    if isinstance(item, dict):
        for key, value in item.items():
            k = key.lower().replace("-", "_")
            if k in (
                "point_index", "waypoint_index", "path_index", "route_index",
                "station_index", "from_point", "to_point", "start_point",
                "end_point", "at_point", "keyframe_index"
            ):
                return path + "." + key
            found = indexed_reference_present(value, path + "." + key)
            if found:
                return found
    elif isinstance(item, list):
        for ix, value in enumerate(item):
            found = indexed_reference_present(value, path + "[" + str(ix) + "]")
            if found:
                return found
    return None


def build():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    if not PROOF.exists():
        raise RuntimeError("HOLD: R08 native corridor probe has not run; source unavailable.")
    proof = json.loads(PROOF.read_text(encoding="utf-8"))
    if proof.get("status") != "PASS_CANDIDATE_ONLY":
        raise RuntimeError("HOLD: Native evidence contains unverified connector(s).")
    src = Path(cfg["source_route"])
    raw = src.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if proof.get("source_sha256") != digest or proof.get("source_route") != cfg["source_route"]:
        raise RuntimeError("HOLD: R07 route changed since native probe or config points elsewhere.")
    original = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(original, dict) or not isinstance(original.get("points"), list):
        raise RuntimeError("HOLD: Source lacks expected top-level points array.")
    before = original["points"]
    for p in before:
        as_xyz(p)
    index_used = indexed_reference_present({k: v for k, v in original.items() if k != "points"})
    if index_used:
        raise RuntimeError("HOLD: Route metadata indexes point positions: " + index_used)
    if OUT.exists():
        raise RuntimeError("HOLD: R08 candidate already exists; refuse replacement.")
    edges = {(v["from_index"], v["to_index"]): v for v in cfg["segments"]}
    verified = {tuple(v["edge"]): v for v in proof["segments"]}
    if set(edges) != set(verified):
        raise RuntimeError("HOLD: Probe edges differ from task config.")
    result = copy.deepcopy(original)
    additions = []
    # Descending insertion keeps original edge indices intact during the splice.
    for edge in sorted(edges, reverse=True):
        i, j = edge
        v = verified[edge]
        if j != i + 1 or v.get("status") != "PASS_CANDIDATE_ONLY":
            raise RuntimeError("HOLD: Connector is not consecutive or not native validated.")
        nodes = v.get("candidate_nodes_xyz_cm", [])
        if len(nodes) < 4 or any(len(p) != 3 for p in nodes):
            raise RuntimeError("HOLD: Native probe contains no usable measured corridor nodes.")
        if any(math.dist(as_xyz(a), as_xyz(b)) > 1.0 for a, b in (
            (nodes[0], before[i]), (nodes[-1], before[j])
        )):
            raise RuntimeError("HOLD: Native endpoints differ from R07 positions.")
        interior = [as_xyz(p) for p in nodes[1:-1]]
        if any(math.dist(a, b) > 22.5 for a, b in zip(nodes[:-1], nodes[1:])):
            raise RuntimeError("HOLD: Native corridor has an unresolved large station interval.")
        result["points"][j:j] = interior
        additions.append({"original_edge": [i, j], "inserted_after_original_index": i,
                          "count": len(interior),
                          "first_inserted_xyz_cm": interior[0],
                          "last_inserted_xyz_cm": interior[-1]})
    # All original records must remain an exact ordered subsequence.
    cursor = 0
    for p in result["points"]:
        if cursor < len(before) and p == before[cursor]:
            cursor += 1
    if cursor != len(before):
        raise RuntimeError("HOLD: The R08 point sequence does not preserve every R07 original.")
    for key in original:
        if key != "points" and result[key] != original[key]:
            raise RuntimeError("HOLD: Source metadata, including look_sequence, has changed: " + key)
    # An explicit no-overwrite create prevents concurrent workers from losing evidence.
    with OUT.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    audit = {
        "status": "R08_CANDIDATE_CREATED_NATIVE_PASS_VISUAL_QA_PENDING",
        "source_route": str(src), "source_sha256": digest,
        "candidate_route": str(OUT),
        "source_points": len(before), "candidate_points": len(result["points"]),
        "preserved_metadata": sorted(k for k in original if k != "points"),
        "original_point_values_preserved": True,
        "insertions": sorted(additions, key=lambda a: a["original_edge"][0]),
        "restrictions": "Requires prime visual QA, stair-direction and bathroom-framing review"
    }
    AUDIT.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    return audit


if __name__ == "__main__":
    try:
        print(json.dumps(build(), indent=2))
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        print(str(exc))
        sys.exit(2)
