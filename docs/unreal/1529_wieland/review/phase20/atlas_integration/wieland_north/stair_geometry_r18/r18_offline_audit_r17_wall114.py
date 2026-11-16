"""Offline-only failure-mode analysis of executed 24-offset Wall114 native receipt.

Reads the saved native UE result and source files; does not invoke Unreal.
Writes an auditable diagnosis in a new R18 folder. Never modifies routes.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[4]
R17 = HERE.parent / "stair_geometry_r17/R17_WALL114_LOCAL_XY_NATIVE_PROOF_RESULT.json"
SOURCE = DOCS / "owner_review/paths/North Triplex R14 Basement Laundry Bath Stair Lighting Corrected.json"
OUT = HERE / "R18_R17_WALL114_NATIVE_FAILURE_AUDIT.json"
EXPECTED_SHA = {
    R17: None,  # recorded in report after reading current immutable receipt
    SOURCE: "8de00e849eb5de92aa65c83deee4122c556ea8d4ec4d779b202136406453555d",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bucket(hit):
    if not hit:
        return "none"
    actor = hit.get("actor") or "unknown"
    if "Riser_" in actor:
        return "stair_mesh_riser_label"
    if actor.startswith("Walls_"):
        return "wall"
    if actor.startswith("Floors_"):
        return "floor"
    return "other"


def inspect_candidate(item):
    samples = []
    for row in item["observed_station_hits"]:
        foot = row["support"]["foot_z_cm"]
        s = row["support"]["first_downward_hit"]
        normal = (s or {}).get("impact_normal")
        impact = (s or {}).get("impact_xyz_cm")
        gap = row["support"]["surface_delta_z_cm"]
        normal_gate = bool(normal is not None and normal[2] >= .6)
        z_gate = bool(gap is not None and abs(gap) <= 12.0)
        body = row["full_scene_body_first_hit"]
        masked = row["riser_masked_body_first_hit"]
        samples.append({
            "frame": row["frame"],
            "eye_xyz_cm": row["eye_xyz_cm"],
            "foot_z_cm": foot,
            "native_support_hit_actor": (s or {}).get("actor"),
            "native_support_actor_label_class": bucket(s),
            "native_support_surface_normal": normal,
            "native_support_surface_z_cm": impact[2] if impact else None,
            "native_surface_minus_foot_cm": gap,
            "native_support_pass": row["support"]["ok"],
            "native_z_tolerance_pass": z_gate,
            "native_surface_normal_pass": normal_gate,
            "full_capsule_first_hit": (body or {}).get("actor"),
            "riser_masked_capsule_first_hit": (masked or {}).get("actor"),
            "eye_up_hit": (row["eye_up_80cm_first_hit"] or {}).get("actor"),
            "failure_causes": (
                (["floor_no_down_hit"] if s is None else []) +
                (["floor_z_outside_plusminus_12cm"] if not z_gate else []) +
                (["down_hit_normal_not_upward"] if not normal_gate else []) +
                (["full_body_hit"] if body else []) +
                (["non_riser_body_hit"] if masked else []) +
                (["eye_up_hit"] if row["eye_up_80cm_first_hit"] else [])
            ),
        })
    return samples


def main():
    if OUT.exists():
        raise RuntimeError("HOLD: will not overwrite R18 audit")
    if sha(SOURCE) != EXPECTED_SHA[SOURCE]:
        raise RuntimeError("HOLD: source R14 bytes changed")
    raw = json.loads(R17.read_text(encoding="utf-8"))
    if raw.get("schema") != "phase20.north.r17.wall114_local_xy_native_screen.v1":
        raise RuntimeError("HOLD: unsupported native R17 result schema")
    if raw.get("stage1_candidate_count") != 24 or raw.get("stage1_masked_supported_count") != 0:
        raise RuntimeError("HOLD: R17 gate summary changed")
    candidates = []
    counts = Counter()
    per_dx = defaultdict(list)
    per_dy = defaultdict(list)
    for item in raw["stage1_station_tests"]:
        samples = inspect_candidate(item)
        why = Counter(cause for x in samples for cause in x["failure_causes"])
        status = {
            "dx_cm": item["dx_cm"],
            "dy_cm": item["dy_cm"],
            "offset_length_cm": item["xy_displacement_cm"],
            "support_ok_count": sum(x["native_support_pass"] for x in samples),
            "support_z_tolerance_ok_count": sum(x["native_z_tolerance_pass"] for x in samples),
            "support_normal_ok_count": sum(x["native_surface_normal_pass"] for x in samples),
            "non_riser_body_clear_count": sum(not x["riser_masked_capsule_first_hit"] for x in samples),
            "full_body_clear_count": sum(not x["full_capsule_first_hit"] for x in samples),
            "all_five_support_ok": all(x["native_support_pass"] for x in samples),
            "all_five_nonriser_clear": all(not x["riser_masked_capsule_first_hit"] for x in samples),
            "all_five_fullbody_clear": all(not x["full_capsule_first_hit"] for x in samples),
            "failure_reason_station_counts": dict(why),
            "station_samples": samples,
        }
        candidates.append(status)
        per_dx[item["dx_cm"]].append(status)
        per_dy[item["dy_cm"]].append(status)
        counts.update(why)
    matrix = []
    for dx in sorted(per_dx):
        for row in sorted(per_dx[dx], key=lambda a:a["dy_cm"]):
            matrix.append({
                "dx_cm": dx, "dy_cm":row["dy_cm"],
                "support_pass_5":row["support_ok_count"],
                "nonriser_clear_5":row["non_riser_body_clear_count"],
                "fullbody_clear_5":row["full_body_clear_count"],
                "surface_z_by_frame_cm":[s["native_support_surface_z_cm"] for s in row["station_samples"]],
                "foot_residual_by_frame_cm":[s["native_surface_minus_foot_cm"] for s in row["station_samples"]],
                "normal_z_by_frame":[(s["native_support_surface_normal"] or [None,None,None])[2] for s in row["station_samples"]],
                "support_actor_by_frame":[s["native_support_hit_actor"] for s in row["station_samples"]],
            })
    xsummary = {
        str(dx): {
            "candidates": len(rows),
            "total_critical_support_ok": sum(x["support_ok_count"] for x in rows),
            "total_critical_floor_z_ok": sum(x["support_z_tolerance_ok_count"] for x in rows),
            "total_critical_surface_normal_up_ok": sum(x["support_normal_ok_count"] for x in rows),
            "total_critical_nonriser_body_clear": sum(x["non_riser_body_clear_count"] for x in rows),
            "candidates_all_five_support_ok": sum(x["all_five_support_ok"] for x in rows),
            "candidates_all_five_nonriser_clear": sum(x["all_five_nonriser_clear"] for x in rows),
            "candidates_all_five_full_body_clear": sum(x["all_five_fullbody_clear"] for x in rows),
        } for dx,rows in sorted(per_dx.items())
    }
    report = {
        "schema":"phase20.north.r18.offline_native_r17_failure_audit.v1",
        "R17_source_result":str(R17),
        "R17_source_sha256":sha(R17),
        "R14_source_sha256":EXPECTED_SHA[SOURCE],
        "read_only_no_unreal_calls":True,
        "R17_probe_support_definition":"First blocking line hit from foot+75cm down to foot-65cm, require surface delta Z within +-12cm and normal_z>=0.6.",
        "R17_wall_bounds_aabb_center_cm":raw["wall_actor_origin_cm"],
        "R17_wall_bounds_aabb_extent_cm":raw["wall_actor_aabb_extent_cm"],
        "R17_wall_contact_world_cm":raw["observed_wall_impact_world_cm"],
        "R17_stage1_count":len(candidates),
        "R17_stage2_connected_count":len(raw.get("stage2_connected_variants",[])),
        "native_hit_failure_counts_over_all_station_rows":dict(counts),
        "per_dx_summary":xsummary,
        "offset_matrix":matrix,
        "candidates_full":candidates,
        "route_candidate_status":"HOLD_NO_FULL_BODY_AND_NATIVE_SUPPORT_CONTINUOUS_PASS",
    }
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "artifact":str(OUT),
        "R17_sha256":report["R17_source_sha256"],
        "candidate_count":len(candidates),
        "stage2_connected_count":report["R17_stage2_connected_count"],
        "reason_counts":dict(counts),
        "per_dx_summary":xsummary,
        "matrix":matrix,
    },indent=2))


if __name__ == "__main__":
    main()
