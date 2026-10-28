"""Print the last route reply from logs/exec_log.jsonl as JSON (first N chars). Usage: python -I last_reply.py [N]"""
import json
import os
import sys

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "logs", "exec_log.jsonl")
lines = open(LOG, encoding="utf-8").read().splitlines()
r = json.loads(lines[-1])
r = r.get("reply", r)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
print(json.dumps(r, indent=1)[:n])
