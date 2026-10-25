"""Post a kitchen script to the kitchen-tools exec route in the open Revit and print the reply.

Usage: python -I run_in_revit.py <script.py> [json-args]
The script path is resolved to an absolute path with forward slashes so no shell escaping is needed.
Exit code: 0 when the route reports ok, 1 when the script raised, 2 when the route is unreachable.
Each reply is also appended to ../../logs/exec_log.jsonl beside the script folder.
"""
import json
import os
import sys
import time
import urllib.request

ROUTE = "http://localhost:48884/kitchen-tools/exec"
HERE = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "logs"))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    script = os.path.abspath(sys.argv[1]).replace("\\", "/")
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    body = json.dumps({"path": script, "args": args}).encode("utf-8")
    req = urllib.request.Request(ROUTE, data=body, headers={"Content-Type": "application/json"}, method="POST")
    started = time.time()
    try:
        with urllib.request.urlopen(req, timeout=1800) as resp:
            text = resp.read().decode("utf-8", "replace")
            status = resp.status
    except urllib.error.HTTPError as err:
        text = err.read().decode("utf-8", "replace")
        status = err.code
    except Exception as err:  # route down
        print("ROUTE_UNREACHABLE: %s" % err)
        return 2
    elapsed = round(time.time() - started, 1)
    try:
        data = json.loads(text)
    except ValueError:
        data = {"raw": text}
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(os.path.join(LOG_DIR, "exec_log.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "script": script, "args": args,
                             "status": status, "elapsed_s": elapsed, "reply": data}) + "\n")
    print("HTTP %s in %ss" % (status, elapsed))
    print(json.dumps(data, indent=2)[:60000])
    return 0 if data.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
