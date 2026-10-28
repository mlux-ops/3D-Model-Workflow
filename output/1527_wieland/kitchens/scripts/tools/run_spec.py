"""Run a kitchen script with args built from a JSON spec file: python -I run_spec.py <script.py> <spec.json> [dry_run 0|1] [extra-json]"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
script, spec_path = sys.argv[1], sys.argv[2]
dry = sys.argv[3] != "0" if len(sys.argv) > 3 else True
extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
a = {"dry_run": dry, "spec": json.load(open(spec_path, encoding="utf-8"))}
a.update(extra)
sys.exit(subprocess.call([sys.executable, "-I", os.path.join(HERE, "run_here.py"), script, json.dumps(a)]))
