"""Copy a kitchen script (plus kitchen_lib.py / sheet_lib.py) into the route's allowed folder, then post it.

The pyRevit route only executes .py files under the native-revit-workflow-8fafd0 worktree, while this
session edits the mystifying-shaw-2cf4d2 worktree. Usage: python -I run_here.py <script-name.py> [json-args]
Replies are also appended to logs/exec_log.jsonl by run_in_revit.
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, ".."))
DST = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0\output\1527_wieland\kitchens\scripts"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    name = os.path.basename(sys.argv[1])
    for fn in (name, "kitchen_lib.py", "sheet_lib.py", "fam_lib.py"):
        src = os.path.join(SRC, fn)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(DST, fn))
    cmd = [sys.executable, "-I", os.path.join(HERE, "run_in_revit.py"), os.path.join(DST, name)]
    if len(sys.argv) > 2:
        cmd.append(sys.argv[2])
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
