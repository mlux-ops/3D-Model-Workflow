"""READ-ONLY Unreal 5.9 upper-stair gap probe.

Never changes actors, levels, cameras, route sources or render queues. It reads an
explicit R07 source route and a previously measured Phase11 path. It writes
only R08_NATIVE_PROBE.json alongside this script. Run with an existing editor
session after setting source_route in R08_PROBE_CONFIG.json.

PASS_CANDIDATE_ONLY means a proposed corridor was traced through that live
level; it is not proof of natural camera framing or cinematic acceptance.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PHASE11 = HERE.parents[3] / "phase11" / "paths"
CONFIG = HERE / "R08_PROBE_CONFIG.json"
OUTPUT = HERE / "R08_NATIVE_PROBE.json"


def vector_of_point(item):
    if isinstance(item, (list, tuple)) and len(item) >= 3:
        try:
            return [float(item[0]), float(item[1]), float(item[2])]
        except (TypeError, ValueError):
            pass
    if isinstance(item, dict):
        for key in ("loc", "location", "eye", "pos", "position", "xyz", "at"):
            if key in item:
                try:
                    return vector_of_point(item[key])
                except ValueError:
                    continue
        if all(key in item for key in ("x", "y", "z")):
            try:
                return [float(item["x"]), float(item["y"]), float(item["z"])]
            except (TypeError, ValueError):
                pass
    raise ValueError("Unrecognized route point schema; no coordinates inferred: " + repr(item)[:200])


def horizontal(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def hit_actor_and_location(unreal, hit):
    if hit is None:
        return None, None
    data = hit.to_tuple() if hasattr(hit, "to_tuple") else (
        hit if isinstance(hit, tuple) else (hit,)
    )
    actor, point = None, None
    for obj in data:
        if actor is None and isinstance(obj, unreal.Actor):
            actor = obj
        if point is None and isinstance(obj, unreal.Vector):
            point = obj
    return (actor.get_actor_label() if actor else "unidentified_hit"), point


def support_samples(ref, cfg):
    return [
        row for row in ref["samples"]
        if cfg["reference_way_min"] <= row.get("way", -1) <= cfg["reference_way_max"]
        and row.get("floor") is not None
        and abs(row["floor"] - cfg["reference_floor_z_cm"]) <= 15
    ]


def choose_reference_chain(samples, a, b, cfg):
    """Use consecutive, native-probed Phase11 4F samples only, in either direction."""
    m = cfg["max_anchor_offset_cm"]
    starts = [(horizontal(a, (s["x"], s["y"])), i) for i, s in enumerate(samples)]
    ends = [(horizontal(b, (s["x"], s["y"])), i) for i, s in enumerate(samples)]
    starts = sorted(v for v in starts if v[0] <= m)[:12]
    ends = sorted(v for v in ends if v[0] <= m)[:12]
    choices = []
    for da, i in starts:
        for db, j in ends:
            if i == j:
                continue
            selected = samples[min(i, j):max(i, j) + 1]
            if any(
                abs(selected[k + 1]["d"] - selected[k]["d"]) > 22.0
                or horizontal(
                    (selected[k]["x"], selected[k]["y"]),
                    (selected[k + 1]["x"], selected[k + 1]["y"])
                ) > 22.0
                for k in range(len(selected) - 1)
            ):
                continue
            length = sum(horizontal(
                (selected[k]["x"], selected[k]["y"]),
                (selected[k + 1]["x"], selected[k + 1]["y"])
            ) for k in range(len(selected) - 1)) + da + db
            if length > cfg["max_reference_detour_ratio"] * horizontal(a, b):
                continue
            choices.append((length + 4.0 * (da + db), i, j, length, da, db))
    if not choices:
        return None
    _, i, j, length, da, db = min(choices)
    chain = samples[min(i, j):max(i, j) + 1]
    if j < i:
        chain = list(reversed(chain))
    return {"samples": chain, "length_cm": round(length, 1),
            "anchor_offsets_cm": [round(da, 1), round(db, 1)],
            "way_indices": [chain[0]["way"], chain[-1]["way"]],
            "reference_d_cm": [chain[0]["d"], chain[-1]["d"]]}


def probe_polyline(unreal, world, nodes, cfg):
    vis = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
    no_debug = unreal.DrawDebugTrace.NONE
    floor_errors, hits = [], []
    max_step = 0.0
    for n, pt in enumerate(nodes):
        eye = unreal.Vector(*pt)
        floor_hit = unreal.SystemLibrary.line_trace_single(
            world, unreal.Vector(eye.x, eye.y, eye.z + 40.0),
            unreal.Vector(eye.x, eye.y, eye.z - 290.0),
            vis, True, [], no_debug, False
        )
        floor_label, floor_loc = hit_actor_and_location(unreal, floor_hit)
        floor_z = None if floor_loc is None else float(floor_loc.z)
        if floor_z is None or abs(floor_z - cfg["reference_floor_z_cm"]) > 15.0:
            floor_errors.append({"station": n, "loc": pt,
                                 "floor_z": floor_z, "on": floor_label})
    for n, (a, b) in enumerate(zip(nodes[:-1], nodes[1:])):
        step = math.dist(a, b)
        max_step = max(max_step, step)
        if step > cfg["sample_step_cm"] * 2.25:
            hits.append({"station": n, "error": "UNSAMPLED_ROUTE_STEP", "step_cm": round(step, 1)})
        hit = unreal.SystemLibrary.sphere_trace_single(
            world, unreal.Vector(*a), unreal.Vector(*b),
            cfg["sphere_radius_cm"], vis, True, [], no_debug, False
        )
        actor, at = hit_actor_and_location(unreal, hit)
        if actor:
            hits.append({"station": n, "actor": actor, "at": (
                [round(at.x, 1), round(at.y, 1), round(at.z, 1)] if at else None
            )})
    return {"floor_error_count": len(floor_errors),
            "floor_errors": floor_errors[:30],
            "sphere_hit_count": len(hits), "sphere_hits": hits[:30],
            "largest_step_cm": round(max_step, 1)}


def run():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    path = cfg.get("source_route", "")
    result = {"status": "HOLD", "source_route": path,
              "read_only_editor": True, "segments": [],
              "evidence": [str(PHASE11 / "penthouse_probe.json"),
                           str(PHASE11 / "stairs.json")]}
    if not path or not Path(path).is_file():
        result["reason"] = "Explicit R07 source_route is not available; no segment positions guessed."
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        return result
    src_bytes = Path(path).read_bytes()
    source = json.loads(src_bytes.decode("utf-8-sig"))
    if not isinstance(source, dict) or not isinstance(source.get("points"), list):
        result["reason"] = "Source JSON lacks a single points array; check schema before use."
        OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        return result
    result["source_sha256"] = hashlib.sha256(src_bytes).hexdigest()
    result["points_count"] = len(source["points"])
    probe = json.loads((PHASE11 / "penthouse_probe.json").read_text(encoding="utf-8"))
    ref = support_samples(probe, cfg)
    # Unreal import and traces occur only after an explicit valid source exists.
    import unreal
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if not world:
        raise RuntimeError("Unreal editor world unavailable; no route validated")
    for edge in cfg["segments"]:
        i, j = edge["from_index"], edge["to_index"]
        item = {"name": edge["name"], "edge": [i, j], "status": "HOLD"}
        try:
            a = vector_of_point(source["points"][i])
            b = vector_of_point(source["points"][j])
        except (IndexError, ValueError) as error:
            item["reason"] = "Route endpoint extraction failed: " + str(error)
            result["segments"].append(item)
            continue
        gap = horizontal(a, b)
        item.update({"from": a, "to": b, "horizontal_gap_cm": round(gap, 1)})
        if j != i + 1 or abs(gap - edge["expected_horizontal_gap_cm"]) > 15.0:
            item["reason"] = "Unexpected R07 index/length; source revision differs from task evidence."
        elif any(abs(z - cfg["expected_camera_z_cm"]) > 25.0 for z in (a[2], b[2])):
            item["reason"] = "Expected 4F Z=1339 cm not found at both endpoints."
        else:
            chain = choose_reference_chain(ref, a, b, cfg)
            if chain is None:
                item["reason"] = "Endpoints cannot both join a contiguous measured same-floor Phase11 corridor."
            else:
                points = [a] + [
                    [float(p["x"]), float(p["y"]),
                     round(a[2] + (b[2] - a[2]) * t / max(1, len(chain["samples"]) - 1), 2)]
                    for t, p in enumerate(chain["samples"])
                ] + [b]
                check = probe_polyline(unreal, world, points, cfg)
                item.update({"phase11_chain": {k: v for k, v in chain.items() if k != "samples"},
                             "native_probe": check, "candidate_nodes_xyz_cm": points})
                if check["floor_error_count"] == 0 and check["sphere_hit_count"] == 0:
                    item["status"] = "PASS_CANDIDATE_ONLY"
                else:
                    item["reason"] = "Live native floor or swept-sphere probe failed; review hits."
        result["segments"].append(item)
    if len(result["segments"]) == len(cfg["segments"]) and all(
        v["status"] == "PASS_CANDIDATE_ONLY" for v in result["segments"]
    ):
        result["status"] = "PASS_CANDIDATE_ONLY"
    else:
        result["reason"] = "At least one connector lacks current native walkability proof."
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return {"status": result["status"],
            "segments": [{"edge": x["edge"], "status": x["status"],
                          "reason": x.get("reason", "")} for x in result["segments"]],
            "report": str(OUTPUT)}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
