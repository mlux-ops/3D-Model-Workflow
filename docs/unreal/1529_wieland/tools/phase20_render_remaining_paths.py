"""Sequentially render the six owner videos after Grade Level is inspected.

Keeps each native Movie Render Graph job independent and records the result.
Never modifies the owner's path geometry, deletes files or saves unrelated assets.
"""
import asyncio
import datetime
import json
from pathlib import Path

import nearby_owner_video as video
import wieland_paths

ROOT = Path(__file__).resolve().parent.parent
DELIVERY = ROOT / "delivery"
RECEIPT = DELIVERY / "remaining_owner_paths_receipt.json"
ORDER = (
    "Roof Deck", "Basement Tour", "First Floor",
    "Second Floor", "Third Floor", "Fourth Floor",
)
STATE = {}
TASK = None


async def run():
    try:
        STATE["started"] = datetime.datetime.now().astimezone().isoformat()
        manifest = json.loads((DELIVERY / "owner_paths_manifest_r3.json").read_text(encoding="utf-8"))
        request = json.loads((ROOT / "owner_review/paths/RENDER_REQUEST").read_text(encoding="utf-8"))
        if set(manifest["order"]) != set(request["names"]) or len(manifest["paths"]) != 7:
            raise RuntimeError("Owner request changed after scheduling: abort")
        if video.status().get("active"):
            raise RuntimeError("Another owner video was already running")
        rows = []
        STATE["rows"] = rows
        for name in ORDER:
            mp4 = DELIVERY / "video_paths" / (wieland_paths.safe_name(name) + ".mp4")
            if mp4.exists():
                raise RuntimeError("Existing owner MP4 must not be overwritten: " + str(mp4))
            start = video.start(name)
            row = {"name": name, "queued": start, "started": datetime.datetime.now().astimezone().isoformat()}
            rows.append(row)
            STATE.update(current=name, done=len(rows)-1, latest=row)
            while video.status().get("active"):
                await asyncio.sleep(2.0)
            aggfile = DELIVERY / "owner_videos_result.json"
            agg = json.loads(aggfile.read_text(encoding="utf-8")) if aggfile.exists() else {}
            outcomes = [x for x in agg.get("results", []) if x.get("name") == name]
            row.update(outcomes=outcomes, completed=datetime.datetime.now().astimezone().isoformat())
            STATE.update(done=len(rows), latest=row)
            DELIVERY.mkdir(exist_ok=True, parents=True)
            RECEIPT.write_text(json.dumps(STATE, indent=2, default=str),
                               encoding="utf-8")
        STATE.update(active=False, finished=datetime.datetime.now().astimezone().isoformat())
    except Exception as exc:
        STATE.update(active=False, error=repr(exc), failed_at=STATE.get("current"))
    finally:
        RECEIPT.parent.mkdir(exist_ok=True, parents=True)
        RECEIPT.write_text(json.dumps(STATE, indent=2, default=str), encoding="utf-8")


def start():
    global TASK
    if STATE.get("active"):
        raise RuntimeError("Remaining owner-video sequence already active")
    STATE.clear()
    STATE.update(active=True, current=None, done=0, total=len(ORDER))
    TASK = asyncio.create_task(run())
    return dict(STATE)


def status():
    return dict(STATE)
