"""Stage exact r01 copies and audit sequentially; all writes stay in visualization."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BLENDER = Path("E:/Games/Blender/blender.exe")

def sha(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()

def out_path(relative):
    path = (ROOT / relative).resolve()
    if ROOT not in path.parents:
        raise ValueError("Write outside visualization folder")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

def main():
    assert BLENDER.is_file()
    sources = json.loads((ROOT / "evidence/r01/baseline-sources.json").read_text(encoding="utf-8"))
    selected = sys.argv[1:]
    if selected:
        assert all(unit in ("North", "South") for unit in selected)
        sources = [row for row in sources if row["unit"] in selected]
    stage_receipts = []
    for row in sources:
        unit = row["unit"]
        source = Path(row["path"])
        destination = out_path("models/baseline/r01/" + source.name)
        assert sha(source) == row["sha256"]
        created = not destination.exists()
        if created:
            shutil.copyfile(source, destination)
        assert sha(destination) == row["sha256"], "Staged bytes differ"
        stage_receipts.append({**row, "stagedPath": str(destination), "createdNow": created, "hashMatch": True})
        print("STAGED " + json.dumps({"unit": unit, "bytes": destination.stat().st_size, "hashMatch": True}), flush=True)
    stage_name = "-".join(row["unit"] for row in sources)
    receipt_path = out_path(f"evidence/r01/staging-{stage_name}.json")
    assert not receipt_path.exists(), "Preserve staging receipt"
    receipt_path.write_text(json.dumps({"dateUtc": datetime.now(timezone.utc).isoformat(), "sources": stage_receipts}, indent=2), encoding="utf-8")
    for row in stage_receipts:
        unit = row["unit"]
        report = ROOT / "evidence/r01" / f"{unit}-native-baseline.json"
        assert not report.exists(), "Audit already exists; do not replay"
        log = out_path(f"evidence/r01/{unit}-native-audit.log")
        assert not log.exists(), "Preserve prior log; use a corrected revision for retry"
        command = [str(BLENDER), "--background", "--factory-startup", "--disable-autoexec", "--threads", "4",
                   row["stagedPath"], "--python-exit-code", "1", "--python", str(ROOT / "scripts/inspect_native.py"), "--", unit]
        print("START_NATIVE_AUDIT " + unit, flush=True)
        with log.open("w", encoding="utf-8") as stream:
            completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        assert completed.returncode == 0, f"Native audit failed ({completed.returncode}); inspect {log} before retry"
        assert report.exists(), "No native audit receipt"
        summary = json.loads((ROOT / "evidence/r01" / f"{unit}-native-summary.json").read_text(encoding="utf-8"))
        assert sha(Path(row["path"])) == row["sha256"]
        assert sha(Path(row["stagedPath"])) == row["sha256"]
        print(json.dumps(summary), flush=True)
    print("SEQUENTIAL_NATIVE_INVENTORY_COMPLETE", flush=True)

if __name__ == "__main__":
    main()
