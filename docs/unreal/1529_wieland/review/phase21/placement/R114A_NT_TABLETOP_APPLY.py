from pathlib import Path
import runpy
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\placement')
runpy.run_path(str(ROOT/'R114_COMMON_SOURCE_TABLE_STYLING_NATIVE_APPLY.py'),init_globals={'CONFIG':{'unit':'NorthTriplex','batch':'R114A_NT','receipts':['R39A_NT_DINING_FIRST_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R39B_NT_LIVING_MID_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R39C_NT_LIVING_FINISH_ACTUAL_NATIVE_FURNISHING_RECEIPT.json','R39D_NT_REMAINING_ACTUAL_NATIVE_FURNISHING_RECEIPT.json']}})
