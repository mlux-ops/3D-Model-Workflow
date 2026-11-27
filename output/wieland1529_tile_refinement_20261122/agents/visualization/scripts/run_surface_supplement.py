"""Run bounded supplemental read-only probes serially, never render or save a scene."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BLENDER = "E:/Games/Blender/blender.exe"
attempt = sys.argv[1] if len(sys.argv) > 1 else "r01"
assert attempt.replace("-", "").isalnum()
units = sys.argv[2:] or ["North", "South"]
assert all(unit in ("North", "South") for unit in units)
for unit in units:
    log = (ROOT / "evidence/r01" / f"{unit}-surface-supplement-{attempt}.log").resolve()
    assert ROOT in log.parents and not log.exists()
    command = [BLENDER, "--background", "--factory-startup", "--disable-autoexec", "--threads", "4",
               str(ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend"),
               "--python-exit-code", "1", "--python", str(ROOT / "scripts/inspect_surface_supplement.py"), "--", unit]
    print("START_SURFACE_SUPPLEMENT " + unit, flush=True)
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    assert result.returncode == 0, f"Supplement failed ({result.returncode}); inspect {log}"
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.startswith("SURFACE_SUPPLEMENT_PASS"):
            print(line, flush=True)
print("SEQUENTIAL_SURFACE_SUPPLEMENT_COMPLETE", flush=True)
