import os,json,unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
a=unreal.load_asset('/Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished')
registry=unreal.AssetRegistryHelpers.get_asset_registry()
print('P21_READONLY_API_INFO '+json.dumps({'pid':os.getpid(),'world':w.get_path_name(),'asset':a.get_class().get_name() if a else None,'asset_stream_methods':[s for s in dir(a) if 'stream' in s.lower()] if a else [],'registry_dependencies_methods':[s for s in dir(registry) if 'dependen' in s.lower()],'dirty_methods':[s for s in dir(unreal.EditorLoadingAndSavingUtils) if 'dirty' in s.lower()],'world_methods':[s for s in dir(w) if 'stream' in s.lower()]}))
