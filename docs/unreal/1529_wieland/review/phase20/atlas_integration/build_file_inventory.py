"""Create audited absolute-path SHA-256 manifest of this atlas integration run.

All source atlas images stay outside this directory. Inventory records output
metadata; it does not copy, transform, upload or access source imagery.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "FILES_WRITTEN.csv"
SOURCES = (
    ROOT,
    ROOT.parents[2] / "tools" / "atlas_pilot_capture.py",
    ROOT.parents[2] / "tools" / "atlas_compare_scene.py",
    ROOT.parents[2] / "tools" / "phase19_package_r3.py",
)
SKIP = {"FILES_WRITTEN.csv", ".DS_Store"}
DELIVERY = ROOT.parents[2] / "delivery"
FINAL_STILLS = ROOT.parents[2] / "review/phase20/final_extension"
DELIVERY_FILES = [
    DELIVERY / "OWNER_23FPS_VIDEO_PLAYER.html",
    DELIVERY / "OWNER_VIDEO_STATUS_20261115_23FPS.md",
    DELIVERY / "owner_videos_23fps_manifest.json",
    DELIVERY / "owner_videos_result.json",
    DELIVERY / "remaining_owner_paths_receipt.json",
    FINAL_STILLS / "OWNER_PHASE20_STILLS_20261115.jpg",
    FINAL_STILLS / "OWNER_D1_SKYLINE_20261115.jpg",
    FINAL_STILLS / "OWNER_D1S_SKYLINE_20261115.jpg",
    FINAL_STILLS / "OWNER_VIDEO_FRAMES_PREVIEW_WITH_THIRD_FLOOR_20261115.jpg",
]


def files():
    for source in SOURCES:
        if source.is_file():
            yield source
        elif source.is_dir():
            yield from source.rglob("*")
    for source in DELIVERY_FILES:
        if source.is_file():
            yield source
    manifest = DELIVERY / "owner_videos_23fps_manifest.json"
    if manifest.is_file():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for entry in data.get("completed", []):
            media = Path(entry["delivery_path"])
            if media.is_file():
                yield media
                companion = media.with_suffix(".json")
                if companion.is_file():
                    yield companion


def main():
    candidates = sorted(
        {p.resolve() for p in files() if p.is_file() and p.name not in SKIP
         and "__pycache__" not in p.parts and p.suffix.lower() != ".pyc"},
        key=lambda p: str(p).casefold()
    )
    with OUTPUT.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["absolute_path","bytes","sha256","category"])
        writer.writeheader()
        for p in candidates:
            sha = hashlib.sha256()
            with p.open("rb") as f:
                for chunk in iter(lambda: f.read(1024 * 1024), b""):
                    sha.update(chunk)
            writer.writerow({
                "absolute_path":str(p),
                "bytes":p.stat().st_size,
                "sha256":sha.hexdigest(),
                "category":p.parent.name,
            })
    print(json.dumps({"manifest":str(OUTPUT),"files":len(candidates),
                      "bytes":sum(p.stat().st_size for p in candidates)},indent=2))


if __name__ == "__main__":
    main()
