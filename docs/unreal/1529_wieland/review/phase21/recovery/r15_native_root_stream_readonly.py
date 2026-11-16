"""Read-only Phase21 root asset streaming inspection, no world switch or saves."""
import json,hashlib,os,datetime,unreal
from pathlib import Path
ROOT=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery')
OUT=ROOT/'R15_NATIVE_ROOT_STREAM_ASSET_READONLY.json'
if OUT.exists():raise RuntimeError('R15 result already exists')
MASTER='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
WORLD=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
BEFORE=WORLD.get_path_name()
asset=unreal.load_asset(MASTER)
if not asset or not isinstance(asset,unreal.World):raise RuntimeError('Phase21 root is not readable as native World asset')
found=[]
for level in asset.get_editor_property('streaming_levels'):
    found.append({'class':level.get_class().get_name(),'stream_name':str(level.get_world_asset_package_f_name()),'path':level.get_path_name()})
want=['/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21' for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')]
actual=[x['stream_name'] for x in found]
orig=[x for x in actual if '/Game/Wieland1529/Interiors/Levels/L_W1529_'+'' in x and any(x.endswith('L_W1529_'+u) for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse'))]
no_originals=not orig
copies_all=all(x in actual for x in want)
world_after=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
r={'schema':'phase21.r15.root_loaded_asset_stream_readonly','pid':os.getpid(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'world_before':BEFORE,'world_after':world_after,'master':MASTER,'stream_count':len(found),'copies_all':copies_all,'original_interior_refs':orig,'no_original_interiors':no_originals,'streams':found,'scene_mutations':0,'asset_save_calls':0,'disposition':'PASS_COPIES_ONLY' if copies_all and no_originals else 'HOLD_REBUILD_ROOT_STREAM'}
OUT.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'pid':r['pid'],'root_streams':len(found),'copies_all':copies_all,'no_original_interiors':no_originals,'world_unchanged':BEFORE==world_after,'disposition':r['disposition'],'receipt':str(OUT)}))
