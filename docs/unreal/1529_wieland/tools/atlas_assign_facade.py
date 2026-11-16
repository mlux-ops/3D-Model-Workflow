"""Apply a separately imported source-backed facade copy to its existing actor.

Work on an existing actor rather than introducing a second coincident shell.
Original asset survives for easy rollback. This module does not do any renders.
"""
import unreal

def apply(actor_path, expected_old_mesh, copied_mesh_path):
    editor=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actor=next((a for a in editor.get_all_level_actors()
                if a.get_path_name()==actor_path),None)
    mesh=unreal.load_asset(copied_mesh_path)
    if actor is None or mesh is None:
        raise RuntimeError("Required actor or copied mesh missing")
    comps=actor.get_components_by_class(unreal.StaticMeshComponent)
    if len(comps)!=1:
        raise RuntimeError("Expected exactly one component, found "+str(len(comps)))
    comp=comps[0]
    previous=comp.get_editor_property("static_mesh")
    if previous is None or previous.get_path_name()!=expected_old_mesh:
        raise RuntimeError("Original mesh identity mismatch; refusing change: "+
                           (previous.get_path_name() if previous else "None"))
    materials=[comp.get_material(i) for i in range(comp.get_num_materials())]
    material_slots=mesh.get_editor_property("static_materials")
    if len(materials)!=len(material_slots):
        raise RuntimeError("New mesh material slots mismatch: %d vs %d" %
                           (len(material_slots),len(materials)))
    old_level=actor.get_level().get_outermost().get_name()
    changed=comp.set_static_mesh(mesh)
    if not changed:
        raise RuntimeError("Component refused copied mesh")
    for i,mat in enumerate(materials):
        if mat:comp.set_material(i,mat)
    if comp.get_editor_property("static_mesh").get_path_name()!=copied_mesh_path:
        raise RuntimeError("Component readback did not match new asset")
    # Save only the loaded actor's named sublevel; never a global Save All.
    saved=unreal.EditorAssetLibrary.save_asset(old_level,only_if_is_dirty=False)
    if not saved:
        raise RuntimeError("Named sublevel save failed: "+old_level)
    return {"actor":actor.get_actor_label(False),"old":expected_old_mesh,
            "new":copied_mesh_path,"sublevel_saved":old_level,
            "saved":bool(saved),"materials_preserved":len(materials)}
