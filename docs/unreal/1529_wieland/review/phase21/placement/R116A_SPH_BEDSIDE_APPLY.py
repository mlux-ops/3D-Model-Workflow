from pathlib import Path
import runpy
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\placement')
runpy.run_path(str(ROOT/'R116_COMMON_NATIVE_BEDSIDE_STYLING.py'),init_globals={'CONFIG':{'unit':'SouthPenthouse','batch':'R116A_SPH'}})
