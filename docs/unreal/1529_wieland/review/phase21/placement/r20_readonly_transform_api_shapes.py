import unreal,json
from pathlib import Path
p=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\existing_removal\native_r13\R13_UNMODIFIED_LIVE_COPY_FURNITURE_BEFORE.json')
d=json.loads(p.read_text())
a={v.get_path_name():v for v in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
for row in d['entries']:
 if row['label'].startswith('Furniture_Bed_'):
  x=a[row['copy_path']]
  loc=x.get_actor_location();rot=x.get_actor_rotation();bounds=x.get_actor_bounds(False)
  print('P21_BOUNDS_TYPES',type(loc).__name__,str(loc),type(rot).__name__,str(rot),type(bounds).__name__,[(type(z).__name__,str(z)) for z in bounds])
  break
