"""Run mirror_kitchen.py for one kitchen set from sets.json.

Usage: python -I run_mirror.py <101|401> [--apply]
Without --apply the Revit-side script rolls back (dry run). Prints a compact summary and saves the full
reply under ../../logs/mirror_<set>_<dryrun|apply>_<timestamp>.json.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, ".."))
LOGS = os.path.normpath(os.path.join(HERE, "..", "..", "logs"))


def main():
    key = sys.argv[1]
    apply = "--apply" in sys.argv
    sets = json.load(open(os.path.join(SCRIPTS, "sets.json"), encoding="utf-8"))[key]
    args = {"copy_ids": sets["copy_ids"], "delete_ids": sets["delete_ids"], "plane_x": sets["plane_x"],
            "dry_run": not apply, "label": sets["label"]}
    out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_in_revit.py"),
                          os.path.join(SCRIPTS, "mirror_kitchen.py"), json.dumps(args)],
                         capture_output=True, text=True, encoding="utf-8")
    text = out.stdout
    stamp = time.strftime("%Y%m%d_%H%M%S")
    os.makedirs(LOGS, exist_ok=True)
    path = os.path.join(LOGS, "mirror_%s_%s_%s.json" % (key, "apply" if apply else "dryrun", stamp))
    open(path, "w", encoding="utf-8").write(text + "\n" + out.stderr)
    try:
        d = json.loads(text[text.find("{"):])
    except ValueError:
        print(text[:3000]); print(out.stderr[:2000]); return 1
    print("saved", path)
    print("ok:", d.get("ok"))
    for line in d.get("log", []):
        print("  log:", line)
    if d.get("traceback"):
        print(d["traceback"][-3000:])
    r = d.get("result", {})
    if r:
        print("copied %s -> produced %s; deleted %s (failures %s); warnings %s -> %s" % (
            r.get("copied"), len(r.get("produced", [])), len(r.get("deleted", [])), len(r.get("delete_failures", [])),
            r.get("warnings_before"), r.get("warnings_after")))
        for e in r.get("produced_describe", []):
            print("   %s %-12s %-44s %s c=%s host=%s" % (e["id"], e["category"][:12], e["family"][:44],
                  "IP" if e["in_place"] else ("IMP" if e["import"] else "  "), e["centre"], e.get("host")))
        for f in r.get("delete_failures", []):
            print("   DELETE FAIL", f)
    return 0 if d.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
