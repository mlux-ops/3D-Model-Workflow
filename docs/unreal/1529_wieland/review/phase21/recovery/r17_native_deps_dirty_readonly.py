import os,json,unreal
master='/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished'
reg=unreal.AssetRegistryHelpers.get_asset_registry()
opt=unreal.AssetRegistryDependencyOptions()
fields=[x for x in dir(opt) if x.startswith('include_')]
for key in fields:
    try: opt.set_editor_property(key,True)
    except Exception:pass
try:
    dep=[str(x) for x in reg.get_dependencies(master,opt)]
except Exception as e:
    dep=['DEPENDENCY_API_ERROR '+repr(e)]
try:
    dirty=[p.get_path_name() if hasattr(p,'get_path_name') else str(p) for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
except Exception as e: dirty=['DIRTY_API_ERROR '+repr(e)]
print('P21_READONLY_DEPENDENCIES '+json.dumps({'pid':os.getpid(),'options':fields,'dependency_count':len(dep),'dependencies':dep,'dirty_maps':dirty}))
