"""Run read-only room probes one at a time; preserve logs and source files."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
attempt = sys.argv[1] if len(sys.argv) > 1 else "r01"
units = sys.argv[2:] or ["North", "South"]
assert attempt.replace("-", "").isalnum()
assert all(unit in ("North", "South") for unit in units)
for unit in units:
    output = ROOT / "evidence/r01" / f"{unit}-room-face-probe.json"
    log = ROOT / "evidence/r01" / f"{unit}-room-face-probe-{attempt}.log"
    assert not output.exists() and not log.exists()
    command = ["E:/Games/Blender/blender.exe", "--background", "--factory-startup", "--disable-autoexec", "--threads", "4",
               str(ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend"),
               "--python-exit-code", "1", "--python", str(ROOT / "scripts/inspect_room_faces.py"), "--", unit]
    print("START_ROOM_FACE_PROBE " + unit, flush=True)
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    assert result.returncode == 0, f"Read-only probe failed ({result.returncode}); inspect {log}"
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.startswith("ROOM_FACE_PROBE_PASS"):
            print(line, flush=True)
print("SEQUENTIAL_ROOM_FACE_PROBES_COMPLETE", flush=True)
