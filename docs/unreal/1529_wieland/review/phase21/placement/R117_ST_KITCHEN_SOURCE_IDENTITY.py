"""Bounded kitchen-scope scene source lookup only; not a QA/performance campaign."""
import unreal,json,os
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
items=[]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
 lab=a.get_actor_label();lo=lab.lower()
 if any(k in lo for k in ('countertop','island','kitchen','refrigerator','range','cooktop','oven','dishwasher','appliances','stove')):
  c,e=a.get_actor_bounds(False)
  items.append({'label':lab[:90],'x':int(c.x),'y':int(c.y),'z':int(c.z),'ex':int(e.x),'ey':int(e.y),'ez':int(e.z)})
print('P21_KITCHEN_IDENTITY '+json.dumps({'pid':os.getpid(),'world':w.get_path_name(),'total':len(items),'actors':items[:160]}))
