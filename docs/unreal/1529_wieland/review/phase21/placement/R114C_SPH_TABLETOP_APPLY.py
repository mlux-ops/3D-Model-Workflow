from pathlib import Path
import runpy
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\placement')
runpy.run_path(str(ROOT/'R114_COMMON_SOURCE_TABLE_STYLING_NATIVE_APPLY.py'),init_globals={'CONFIG':{'unit':'SouthPenthouse','batch':'R114C_SPH','receipts':['R48A_SPH_INTERIOR_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R48B_SPH_DINING_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R48C_SPH_ROOF_ACTUAL_NATIVE_FURNISHING_RECEIPT.json']}})
