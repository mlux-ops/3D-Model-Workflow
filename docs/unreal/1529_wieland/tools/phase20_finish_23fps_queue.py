"""Convert remaining owner-video masters as their native sidecars arrive.

Run concurrently with the already-started Unreal video scheduler; this program
never touches the editor or changes an owner's path. Finish after both remaining
renderable paths have matching 23fps MP4s, or record a concrete refusal.
"""
import datetime
import json
import time
from pathlib import Path

from phase20_convert_owner_23fps import (
    ORDER, VIDEOS, MANIFEST, convert_one,
)
from phase20_build_video_player import main as build_player

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "delivery" / "owner_23fps_queue_status.json"
TARGETS = ("Third Floor", "Fourth Floor")


def now():
    return datetime.datetime.now().astimezone().isoformat()


def write_status(state):
    LOG.write_text(json.dumps(state, indent=2), encoding="utf-8")


def update_manifest():
    original = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    found = {entry["name"]: entry for entry in original.get("completed", [])}
    for name in ORDER:
        from wieland_paths import safe_name
        path = VIDEOS / (safe_name(name) + "_23fps.json")
        if path.exists():
            meta = json.loads(path.read_text(encoding="utf-8"))
            found[name] = meta
    ordered = [found[x] for x in ORDER if x in found]
    MANIFEST.write_text(json.dumps({
        "target_fps": 23,
        "resolution": [1920, 1080],
        "completed": ordered,
        "pending": [x for x in ORDER if x not in found],
    }, indent=2), encoding="utf-8")
    build_player()
    return list(found)


def main():
    state = {
        "started": now(),
        "active": True,
        "target_paths": list(TARGETS),
        "completed": [],
        "last_action": "monitoring native source receipts",
    }
    write_status(state)
    try:
        # The source render runs serially in the editor. Poll its filesystem
        # receipts at a modest cadence without invoking editor tools.
        deadline = time.monotonic() + 1800
        while time.monotonic() < deadline:
            for name in TARGETS:
                if name in state["completed"]:
                    continue
                from wieland_paths import safe_name
                sidecar = VIDEOS / (safe_name(name) + ".json")
                source = VIDEOS / (safe_name(name) + ".mp4")
                if sidecar.is_file() and source.is_file() and source.stat().st_size > 0:
                    state["last_action"] = "converting " + name
                    write_status(state)
                    result = convert_one(name)
                    if result:
                        state["completed"].append(name)
                        update_manifest()
                        state["last_action"] = "23fps delivery complete: " + name
                        print(state["last_action"], flush=True)
                        write_status(state)
            if len(state["completed"]) == len(TARGETS):
                state["active"] = False
                state["finished"] = now()
                state["last_action"] = "all renderable owner videos converted"
                write_status(state)
                print(state["last_action"], flush=True)
                return
            time.sleep(10)
        state.update(active=False, error="Native video source did not finish within monitoring window")
        write_status(state)
        raise RuntimeError(state["error"])
    except Exception as exc:
        state.update(active=False, error=repr(exc), ended=now())
        write_status(state)
        raise


if __name__ == "__main__":
    main()
