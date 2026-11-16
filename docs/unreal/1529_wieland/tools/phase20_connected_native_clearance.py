"""One-shot UE5.9 read-only clearance check for copied connected stair routes.

Run only after the existing native Movie Render Graph queue is idle. This does
not start rendering, create sequences, change assets, or save levels. Unlike
historical Phase19 check_sight(), it includes stair camera-eye line traces.
The result is not sufficient for stair visual acceptance: native film frames
must still visibly match the modeled treads and landings.
"""
import datetime
import importlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, "/")
DOCS = HERE.rsplit("/", 1)[0]
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def run(names):
    import wieland_paths as wp
    # Never reload a module while its Slate tick owns an active sequence queue.
    state = wp.status()
    if state.get("active") or wp.rendering():
        raise RuntimeError("Unreal connected video queue is still active; refuse clearance probe")
    wp = importlib.reload(wp)
    receipts = []
    for name in names:
        source = DOCS + "/owner_review/paths/" + name + ".json"
        if not os.path.isfile(source):
            raise RuntimeError("Selected candidate does not exist: " + source)
        p = wp.load(source)
        if p["name"] != name:
            raise RuntimeError("Candidate filename and route name disagree: " + source)
        frames, summary = wp.plan(p)
        start = time.monotonic()
        problems = wp.check_sight(p, frames, include_stairs=True)
        receipts.append({"name": name, "path": source,
                         "path_sha256": wp.checksum(source),
                         "frames_planned": summary["frames"],
                         "stair_segments": summary["segments"].count("stair"),
                         "include_stairs": True,
                         "refusal_count": len(problems),
                         "refusals": problems[:40],
                         "trace_elapsed_seconds": round(time.monotonic() - start, 2)})
    dest = DOCS + "/delivery/connected_native_clearance_candidate_R02.json"
    if os.path.exists(dest):
        raise RuntimeError("Refuse to overwrite existing clearance receipt; issue next revision")
    with open(dest, "w", encoding="utf-8") as stream:
        json.dump({"time": datetime.datetime.now().isoformat(timespec="seconds"),
                   "scene": "/Game/Wieland1529/L_Site_M4",
                   "read_only": True, "no_render_started": True,
                   "routes": receipts,
                   "visual_acceptance": False,
                   "note": "Clearance traces are necessary, not sufficient. Review rendered stair frames."},
                  stream, indent=2)
    return {"receipt": dest,
            "results": [{"name": r["name"], "refusals": r["refusal_count"],
                         "frames": r["frames_planned"]} for r in receipts]}
