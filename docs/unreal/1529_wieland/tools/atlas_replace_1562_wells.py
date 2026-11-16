"""Copy-only 1562 Wells architecture: retain unrelated R15 grid triangles.

Assumes the three R15 copies and standalone Foxtrot GLB are imported into new
asset paths. Exact actor labels, original slot indices, and original assets
are kept reversible. No rendering, no Save All.
"""
import re
import unreal

ROOT="/Game/Wieland1529/Surroundings/NearbyDetail/AtlasRefinement"
R15="/Game/Wieland1529/Surroundings/L_Surroundings_R15"
P17="/Game/Wieland1529/Surroundings/L_Surroundings_P17"

COPIES={
 "R15_PART_opaque_xm06_yp02_part01":(
  ROOT+"/R15_PART_opaque_xm06_yp02_part01_WITHOUT_1562_COPY/StaticMeshes/SM_R15_xm06_yp02_O_ue_Without1562_R01"),
 "R15_PART_opaque_xm07_yp02_part01":(
  ROOT+"/R15_PART_opaque_xm07_yp02_part01_WITHOUT_1562_COPY/StaticMeshes/SM_R15_xm07_yp02_O_ue_Without1562_R01"),
 "R15_PART_glass_xm06_yp02_part01":(
  ROOT+"/R15_PART_glass_xm06_yp02_part01_WITHOUT_1562_COPY/StaticMeshes/SM_R15_xm06_yp02_G_ass_Without1562_R01")
}
NEW_1562=ROOT+"/P17RZ_777737_1562_Wells_Foxtrot_Architectural_REPLACEMENT/StaticMeshes/SM_1562Wells_F_rchitecture_R02"

def get_one(actors,label):
    matches=[a for a in actors if a.get_actor_label(False)==label]
    if len(matches)!=1:raise RuntimeError("Expected one actor "+label)
    c=matches[0].get_components_by_class(unreal.StaticMeshComponent)
    if len(c)!=1:raise RuntimeError("Expected one mesh component "+label)
    return matches[0],c[0]

def run():
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    pending=[]
    # Prepare all asset and material mappings before ANY scene mutation.
    for label,asset in COPIES.items():
        actor,component=get_one(actors,label)
        if actor.get_level().get_outermost().get_name()!=R15:
            raise RuntimeError("Unexpected R15 actor level "+label)
        oldmesh=component.get_editor_property("static_mesh")
        expected_suffix=label.removeprefix("R15_PART_")
        if oldmesh is None or expected_suffix not in oldmesh.get_path_name():
            raise RuntimeError("Unexpected source mesh for "+label)
        copied=unreal.load_asset(asset)
        if copied is None:raise RuntimeError("Not imported "+asset)
        original_materials=[component.get_material(i) for i in range(component.get_num_materials())]
        mapping=[]
        for entry in copied.get_editor_property("static_materials"):
            name=str(entry.get_editor_property("material_slot_name"))
            found=re.match(r"slot(\d+)__",name)
            if not found:raise RuntimeError("No original material index: "+name)
            oldidx=int(found.group(1))
            if oldidx>=len(original_materials):
                raise RuntimeError("Invalid source slot "+name)
            mapping.append(original_materials[oldidx])
        pending.append((label,component,copied,mapping))
    hidden,hiddencomp=get_one(actors,"R15_PART_glass_xm07_yp02_part01")
    if hidden.get_level().get_outermost().get_name()!=R15:
        raise RuntimeError("Fourth 1562 glass actor not R15")
    p17_actor,p17comp=get_one(actors,"P17Z_777737")
    if p17_actor.get_level().get_outermost().get_name()!=P17:
        raise RuntimeError("P17 1562 actor not in expected level")
    old_p17=p17comp.get_editor_property("static_mesh")
    if old_p17 is None or "P17RZ_777737" not in old_p17.get_path_name():
        raise RuntimeError("Unexpected P17 old mesh")
    new_p17=unreal.load_asset(NEW_1562)
    if new_p17 is None or len(new_p17.get_editor_property("static_materials"))!=6:
        raise RuntimeError("Standalone six-material Foxtrot asset not available")
    preserved_p17=[p17comp.get_material(i) for i in range(p17comp.get_num_materials())]
    if len(preserved_p17)!=3:raise RuntimeError("Original P17 must have 3 slots")
    masonry=unreal.load_asset("/Game/Wieland1529/Surroundings/NearbyDetail/Materials/MI_NDF_Wall_limestone_10_10_10")
    glass=unreal.load_asset("/Game/Wieland1529/Surroundings/NearbyDetail/Materials/MI_NDF_Glass")
    metal=unreal.load_asset("/Game/Wieland1529/Surroundings/NearbyDetail/Materials/MI_NDF_Metal")
    if not all((masonry,glass,metal)):raise RuntimeError("Missing nearby architectural materials")
    # Mutate only existing actors; shared R15 grid remains one shell excluding 1562.
    changed=[]
    for label,comp,mesh,mats in pending:
        if not comp.set_static_mesh(mesh):
            raise RuntimeError("Could not apply copied R15 mesh "+label)
        for i,material in enumerate(mats):
            if material:comp.set_material(i,material)
        changed.append(label)
    hiddencomp.set_visibility(False,False)
    if not p17comp.set_static_mesh(new_p17):
        raise RuntimeError("Could not swap separate Foxtrot asset")
    for i,material in enumerate([preserved_p17[0],preserved_p17[1],masonry,masonry,glass,metal]):
        p17comp.set_material(i,material)
    p17comp.set_visibility(True,False)
    # Save only the two named modified surroundings levels.
    sr=unreal.EditorAssetLibrary.save_asset(R15,only_if_is_dirty=False)
    sp=unreal.EditorAssetLibrary.save_asset(P17,only_if_is_dirty=False)
    if not sr or not sp:raise RuntimeError("Named level save failed")
    return {"copied_R15_parts":changed,"hidden_1562_glass_actor":hidden.get_actor_label(False),
            "active_foxtrot_actor":p17_actor.get_actor_label(False),
            "active_foxtrot_mesh":new_p17.get_path_name(),
            "R15_saved":sr,"P17_saved":sp}
