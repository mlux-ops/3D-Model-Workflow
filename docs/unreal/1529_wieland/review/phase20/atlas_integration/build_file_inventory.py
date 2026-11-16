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


def files():
    for source in SOURCES:
        if source.is_file():
            yield source
        elif source.is_dir():
            yield from source.rglob("*")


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
