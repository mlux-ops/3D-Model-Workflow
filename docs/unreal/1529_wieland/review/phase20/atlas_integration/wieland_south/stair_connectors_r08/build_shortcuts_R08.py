"""R08 copy-only, source-verified upper stair shortcut builder.

Requires exact R07 file set in R08_PROBE_CONFIG.json/source_route.
Never mutates R07, Unreal actors or other workers' files.
Removes redundant R07 waypoint loops only after validating original indices
and the prime's live eye-ray endpoint coordinates.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CONF = HERE / "R08_PROBE_CONFIG.json"
PROOF = HERE / "R08_PRIME_NATIVE_EVIDENCE.json"
OUT = HERE / "Third_Fourth_Roof_R08_Upper_Stair_Connectors.json"
AUDIT = HERE / "R08_SHORTCUTS_AUDIT.json"


def xyz(value):
    if isinstance(value, list) and len(value) == 3 and all(
        isinstance(v, (int, float)) and not isinstance(v, bool)
        and math.isfinite(float(v)) for v in value
    ):
        return [float(v) for v in value]
    if isinstance(value, dict):
        for key in ("loc", "location", "position", "xyz"):
            if key in value:
                return xyz(value[key])
        if all(k in value for k in ("x_cm", "y_cm", "z_cm")):
            return xyz([value["x_cm"], value["y_cm"], value["z_cm"]])
        if all(k in value for k in ("x", "y", "z")):
            return xyz([value["x"], value["y"], value["z"]])
    raise ValueError("Source point has unexpected geometry schema: " + repr(value)[:140])


def indexed_metadata(obj, path="root"):
    if isinstance(obj, dict):
        for key, value in obj.items():
            low = key.lower()
            if low in {
                "point_index", "waypoint_index", "path_index", "route_index",
                "station_index", "from_point", "to_point", "start_point",
                "end_point", "at_point", "keyframe_index"
            }:
                return path + "." + key
            candidate = indexed_metadata(value, path + "." + key)
            if candidate:
                return candidate
    elif isinstance(obj, list):
        for j, value in enumerate(obj):
            candidate = indexed_metadata(value, path + "[" + str(j) + "]")
            if candidate:
                return candidate
    return None


def run():
    cfg = json.loads(CONF.read_text(encoding="utf-8"))
    proof = json.loads(PROOF.read_text(encoding="utf-8"))
    source_name = cfg.get("source_route", "")
    if not source_name:
        raise RuntimeError("HOLD: R07 source_route not assigned. Copy the exact source into the approved folder and set the config path.")
    source_path = Path(source_name)
    if not source_path.is_file():
        raise RuntimeError("HOLD: R07 source route file does not exist: " + source_name)
    source_bytes = source_path.read_bytes()
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    source = json.loads(source_bytes.decode("utf-8-sig"))
    if not isinstance(source, dict) or not isinstance(source.get("points"), list):
        raise RuntimeError("HOLD: Expected top-level points array; inspect source schema.")
    if len(source["points"]) < 368:
        raise RuntimeError("HOLD: Source has fewer than 368 points; source R07 revision is wrong.")
    references = indexed_metadata({k: v for k, v in source.items() if k != "points"})
    if references:
        raise RuntimeError("HOLD: Point-index metadata needs explicit remapping: " + references)
    result = copy.deepcopy(source)
    confirmed = []
    remove_all = set()
    for segment in proof["segments"]:
        if segment["preflight_native_clearance"] != "PASS_EYE_RAY":
            raise RuntimeError("HOLD: No native eye-ray clearance for " + segment["name"])
        fr = segment["keep_from_original_index"]
        to = segment["keep_to_original_index"]
        start = xyz(source["points"][fr])
        end = xyz(source["points"][to])
        expected_start = segment["from_xyz_cm"]
        expected_end = segment["to_xyz_cm"]
        differences = [math.dist(start, expected_start), math.dist(end, expected_end)]
        if max(differences) > 2.0:
            raise RuntimeError(
                "HOLD: R07 source endpoints mismatch prime native proof at "
                + segment["name"] + ": " + str(differences)
            )
        low, high = segment["remove_original_indices_inclusive"]
        if low != fr + 1 or high != to - 1:
            raise RuntimeError("HOLD: Removal range is not exactly between native-proof anchors")
        if any(j in remove_all for j in range(low, high + 1)):
            raise RuntimeError("HOLD: Overlapping removal ranges")
        remove_all.update(range(low, high + 1))
        confirmed.append({
            "segment": segment["name"],
            "original_anchor_indices": [fr, to],
            "removed_original_indices_inclusive": [low, high],
            "removed_count": high - low + 1,
            "new_horizontal_distance_cm": round(math.dist(start[:2], end[:2]), 2),
            "from_xyz_cm": start,
            "to_xyz_cm": end,
            "preflight_native_clearance": "PASS_EYE_RAY",
            "floor_support": "NOT_YET_VALIDATED"
        })
    result["points"] = [p for j, p in enumerate(source["points"]) if j not in remove_all]
    assert len(result["points"]) == len(source["points"]) - len(remove_all)
    assert all(result[k] == source[k] for k in source if k != "points")
    if OUT.exists():
        raise RuntimeError("HOLD: Candidate already exists; no overwrite permitted")
    with OUT.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    metadata = {
        "status": "ROUTE_CANDIDATE_WRITTEN_FLOOR_SUPPORT_AND_VISUAL_QA_PENDING",
        "original_route": str(source_path),
        "original_sha256": source_hash,
        "candidate": str(OUT),
        "original_points": len(source["points"]),
        "candidate_points": len(result["points"]),
        "removed_points": len(remove_all),
        "preserved_original_point_indices": [
            "0..220", "227..359", "367..end"
        ],
        "all_unremoved_point_values_unchanged": True,
        "all_non_points_metadata_unchanged": True,
        "look_sequence_preserved": source.get("look_sequence") == result.get("look_sequence"),
        "shortcuts": confirmed,
        "source_metadata_index_warning": "bathroom_focus_r04.beats[].source_point_index is retained verbatim; index 365 is stale vs current fourth-floor camera point 359. Inspect and reconcile separately. Current point 359 is preserved.",
        "validation_remaining": [
            "Floor support at new 220->227 and 359->367 transitions",
            "Full native camera path and bathroom look_sequence imagery",
            "Stair tread movement without camera clipping or reversed yaw"
        ]
    }
    AUDIT.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


if __name__ == "__main__":
    try:
        print(json.dumps(run(), indent=2))
    except (OSError, KeyError, ValueError, RuntimeError) as exc:
        print(str(exc))
        sys.exit(2)
