"""Run the two bounded read-only probes sequentially and retain their exact logs."""
from pathlib import Path
from datetime import datetime, timezone
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evidence/interfaces_r01"
OUTPUT.mkdir(exist_ok=True)
units = sys.argv[1:] or ["North", "South"]
assert all(unit in ("North", "South") for unit in units)
for unit in units:
    log = OUTPUT / f"{unit}-interface-probe.log"
    assert not log.exists() and not (OUTPUT / f"{unit}-interface-probe.json").exists()
    command = ["E:/Games/Blender/blender.exe", "--background", "--factory-startup", "--disable-autoexec", "--threads", "4",
               str(ROOT / "models/baseline/r01" / f"Wieland-{unit}-Bathrooms-r01.blend"),
               "--python-exit-code", "1", "--python", str(ROOT / "scripts/inspect_finish_interfaces.py"), "--", unit]
    print("START_READ_ONLY_INTERFACES " + unit, flush=True)
    with log.open("w", encoding="utf-8") as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if result.returncode:
        with (ROOT / "EVIDENCE_ERRORS.md").open("a", encoding="utf-8") as stream:
            stream.write("\n- Read-only interface probe for "+unit+" exited "+str(result.returncode)+" at "+datetime.now(timezone.utc).isoformat()+". Cause not yet diagnosed; exact log: evidence/interfaces_r01/"+log.name+". No retry was performed. Status: unresolved pending log inspection; this script requests no save or render.\n")
        print("INTERFACE_PROBE_FAILED " + unit + " " + str(log), flush=True)
        sys.exit(result.returncode)
    for line in log.read_text(encoding="utf-8").splitlines():
        if line.startswith("INTERFACE_"):
            print(line, flush=True)
print("SEQUENTIAL_INTERFACE_PROBES_COMPLETE", flush=True)
