"""R18B read-only native actor-level proof for streamed duplicate interiors."""
import unreal,os,json,datetime,collections,hashlib
from pathlib import Path
HERE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery')
OUT=HERE/'R18B_NATIVE_LOADED_COPY_ACTOR_PROOF.json'
if OUT.exists():raise RuntimeError('R18B already exists')
MASTER='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if w.get_path_name().split('.')[0]!=MASTER:raise RuntimeError('wrong loaded map: '+w.get_path_name())
actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
counts=collections.Counter()
sample={}
for a in actors:
 p=a.get_path_name()
 l=p.split(':PersistentLevel.')[0] if ':PersistentLevel.' in p else p.rsplit('.',1)[0]
 counts[l]+=1
 if l not in sample:sample[l]={'actor':p,'label':a.get_actor_label()}
UNITS=('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')
copy_map={u:'/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_'+u+'_P21.L_W1529_'+u+'_P21' for u in UNITS}
original=['/Game/Wieland1529/Interiors/Levels/L_W1529_'+u+'.L_W1529_'+u for u in UNITS]
expected={u:counts.get(p,0) for u,p in copy_map.items()}
origcounts={name:counts.get(name,0) for name in original}
reg=unreal.AssetRegistryHelpers.get_asset_registry();opt=unreal.AssetRegistryDependencyOptions()
for key in [x for x in dir(opt) if x.startswith('include_')]:
 try:opt.set_editor_property(key,True)
 except Exception:pass
deps=[str(x) for x in reg.get_dependencies(MASTER,opt)]
missing=[unit for unit,num in expected.items() if num<100]
origloaded=[key for key,num in origcounts.items() if num>0]
expected_deps=[p.split('.')[0] for p in copy_map.values()]
status='PASS_ALL_FOUR_COPY_LEVELS_LOADED' if not missing and not origloaded and all(d in deps for d in expected_deps) else 'HOLD_LOADED_ACTOR_IDENTITY'
result={'status':status,'pid':os.getpid(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'world':w.get_path_name(),'actors_total':len(actors),'level_actor_counts':dict(counts),'copy_actor_counts':expected,'original_actor_counts':origcounts,'missing_copy_actors':missing,'loaded_originals':origloaded,'root_dependencies':deps,'sample_actor_by_level':sample,'dirty_maps':[str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()],'native_asset_saves':0,'focus_changes':0}
OUT.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print('P21_R18B_READBACK '+json.dumps({'pid':result['pid'],'status':status,'total':result['actors_total'],'copy_actor_counts':expected,'loaded_originals':origloaded,'receipt':str(OUT)}))
if status!='PASS_ALL_FOUR_COPY_LEVELS_LOADED':raise RuntimeError(status)
