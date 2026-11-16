"""Prepare exact owner video workload without using the Unreal editor."""
import hashlib
import json
from pathlib import Path

import wieland_paths

ROOT = Path(__file__).resolve().parent.parent
PATHS = ROOT / "owner_review" / "paths"
OUTPUT = ROOT / "delivery" / "owner_paths_manifest_r3.json"
ORDER = ("Grade Level", "Roof Deck", "Basement Tour", "First Floor",
         "Second Floor", "Third Floor", "Fourth Floor")


def main():
    request = json.loads((PATHS / "RENDER_REQUEST").read_text(encoding="utf-8"))
    if set(request["names"]) != set(ORDER) or len(request["names"]) != 7:
        raise RuntimeError("Requested owner path set changed; update owner journal")
    rows = []
    for name in ORDER:
        p = PATHS / (name + ".json")
        data = wieland_paths.load(str(p))
        frames, summary = wieland_paths.plan(data)
        rows.append({
            "name": name,
            "path": str(p),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "points": len(data["points"]),
            "fps": data["fps"],
            "resolution": data["resolution"],
            "planned_frames": len(frames),
            "planned_seconds": summary["seconds"],
            "walking_length_m": summary["length_m"],
            "owner_requested_at": request["requested_at"],
        })
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps({"order": list(ORDER), "paths": rows,
                                  "total_frames": sum(x["planned_frames"] for x in rows)},
                                 indent=2), encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT), "paths": rows,
                      "total_frames": sum(x["planned_frames"] for x in rows)},
                     indent=2))


if __name__ == "__main__":
    main()
