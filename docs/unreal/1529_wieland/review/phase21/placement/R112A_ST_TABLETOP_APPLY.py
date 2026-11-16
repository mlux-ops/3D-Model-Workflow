from pathlib import Path
import runpy
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\placement')
runpy.run_path(str(ROOT/'R112_COMMON_SOURCE_TABLE_STYLING_NATIVE_APPLY.py'),init_globals={'CONFIG':{'unit':'SouthTriplex','batch':'R112A_ST','receipts':['R42A_ST_DINING_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R42B_ST_LIVING_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R42C_ST_REMAINING_ACTUAL_NATIVE_FURNISHING_RECEIPT.json']}})
