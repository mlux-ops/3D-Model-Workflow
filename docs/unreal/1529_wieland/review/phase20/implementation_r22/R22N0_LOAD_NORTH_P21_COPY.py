from pathlib import Path
import runpy
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery')
runpy.run_path(str(ROOT/'R52_COMMON_LOW_MEMORY_REOPEN_FURNISHED_COPY.py'),init_globals={'CONFIG':{'unit':'NorthTriplex','id':'R22N0_NORTH_PATH_NATIVE'}})
