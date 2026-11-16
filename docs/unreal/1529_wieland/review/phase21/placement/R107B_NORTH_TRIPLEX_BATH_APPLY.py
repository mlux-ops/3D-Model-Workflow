from pathlib import Path
import runpy
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\placement')
runpy.run_path(str(ROOT/'R107_COMMON_NATIVE_SOURCE_BATH_SOAP_APPLY.py'),init_globals={'CONFIG':{'unit':'NorthTriplex','id':'R107B_NT','source_id':'R106B_NT'}})
