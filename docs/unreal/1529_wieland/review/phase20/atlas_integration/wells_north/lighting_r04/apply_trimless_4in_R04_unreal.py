"""UE 5.9 in-editor bounded R04.2 apply, invoked by prime after renderer idle.

Creates L_Trimless4in_R04. Source Revit fixture meshes and their two original
photometric lights stay in the project; only source fixture component visibility
changes after its new copied aperture meshes are successfully spawned. Nothing
is reimported into the source Datasmith mesh/materials.

Invocation from Unreal Python console:
exec(compile(open(r'E:/Claude/3D-Model-Workflow/.claude/worktrees/1529-wieland-scene-plan-e84a03/docs/unreal/1529_wieland/review/phase20/atlas_integration/wells_north/lighting_r04/apply_trimless_4in_R04_unreal.py', encoding='utf-8').read(), 'apply_trimless_4in_R04_unreal.py', 'exec'))
"""
import json
import os
import traceback
from collections import defaultdict

import unreal

BASE = "E:/Claude/3D-Model-Workflow/.claude/worktrees/1529-wieland-scene-plan-e84a03/docs/unreal/1529_wieland/review/phase20/atlas_integration/wells_north/lighting_r04"
LAYOUT = BASE + "/trimless_4in_layout_R04.json"
GLB = BASE + "/Trimless_4in_101p6mm_Aperture_R04.glb"
RECEIPT = BASE + "/trimless_4in_apply_result_R04.json"
MASTER = "/Game/Wieland1529/L_Site_M4"
LIGHT_LEVEL = "/Game/Wieland1529/Lighting/L_Trimless4in_R04"
ASSET_DIR = "/Game/Wieland1529/Lighting/Trimless4in_R04"
TAG = "W1529.Trimless4in.R04"
FOLDER = "W1529_Lighting/Trimless4in_R04"
TAG_SOURCE_HIDDEN = "W1529.Trimless4in.R04.OriginalMeshHidden"
BATCH_LIMIT = 20  # Re-run same invocation until all source fixture batches finish.
SCRIPT_REVISION = "R04.3_SHARED_SHELL_STRUCTURAL_UNDERSIDES"
MAX_CEILING_OFFSET_CM = 35.0  # Original published offset gate, unchanged.
MIN_FLOOR_THICKNESS_CM = 1.0
MAX_FLOOR_THICKNESS_CM = 60.0
SHARED_STRUCTURAL_LEVEL = "/Game/Wieland1529/Interiors/Levels/L_W1529_Shell"
UNIT_SOURCE_LEVELS = {
    "NorthPenthouse": "/Game/Wieland1529/Interiors/Levels/L_W1529_NorthPenthouse",
    "SouthPenthouse": "/Game/Wieland1529/Interiors/Levels/L_W1529_SouthPenthouse",
    "NorthTriplex": "/Game/Wieland1529/Interiors/Levels/L_W1529_NorthTriplex",
    "SouthTriplex": "/Game/Wieland1529/Interiors/Levels/L_W1529_SouthTriplex",
}


def current_world():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def actors():
    return list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors())


def level_path(a):
    return a.get_outer().get_outermost().get_name()


def level_paths():
    return [lvl.get_outermost().get_name() for lvl in unreal.EditorLevelUtils.get_levels(current_world())]


def make_current(path):
    target = path.rsplit("/", 1)[-1]
    ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).set_current_level_by_name(target)
    if not ok:
        raise RuntimeError("Could not make current level: " + path)


def save_selected(path):
    make_current(path)
    ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    if not ok:
        raise RuntimeError("Named level save failed: " + path)
    return path


def get_mesh_assets():
    """Import only the private procedural GLB into a new project-owned asset folder."""
    existing = []
    if unreal.EditorAssetLibrary.does_directory_exist(ASSET_DIR):
        for path in unreal.EditorAssetLibrary.list_assets(ASSET_DIR, recursive=True, include_folder=False):
            asset = unreal.EditorAssetLibrary.load_asset(path)
            if isinstance(asset, unreal.StaticMesh):
                existing.append(asset)
    if existing:
        if len(existing)==1:
            if len(existing[0].get_editor_property("static_materials"))<3:
                raise RuntimeError("Existing combined trimless mesh lacks expected flush/baffle/diffuser slots")
        return sorted(existing, key=lambda a:a.get_name())
    unreal.EditorAssetLibrary.make_directory(ASSET_DIR)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", GLB)
    task.set_editor_property("destination_path", ASSET_DIR)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", False)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    meshes = []
    for path in unreal.EditorAssetLibrary.list_assets(ASSET_DIR, recursive=True, include_folder=False):
        item = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(item, unreal.StaticMesh):
            meshes.append(item)
    if not meshes:
        raise RuntimeError("GLB import produced no StaticMesh aperture asset")
    if len(meshes)==1:
        sections=meshes[0].get_editor_property("static_materials")
        if len(sections)<3:
            raise RuntimeError("One combined GLB mesh lacks the three flush/baffle/diffuser material sections")
    elif len(meshes)==2:
        sections=sum(len(m.get_editor_property("static_materials")) for m in meshes)
        if sections<3:
            raise RuntimeError("Two-mesh GLB import lacks the three expected appearance materials")
    return sorted(meshes, key=lambda m:m.get_name())


def mesh_scale(meshes):
    """GLB is metres. Unreal normally imports metres-to-cm; correct once if needed."""
    # Flush annular ring outer diameter is exactly 10.52cm; others are smaller.
    candidates = []
    for m in meshes:
        try:
            b = m.get_bounds()
            xy = max(float(b.box_extent.x) * 2, float(b.box_extent.y) * 2)
            if 0.01 < xy < 200.0:
                candidates.append(xy)
        except Exception:
            continue
    if not candidates:
        raise RuntimeError("Cannot read glTF static mesh bounds; scale of the 101.6mm aperture unverified")
    imported_diameter = max(candidates)
    factor = 10.52 / imported_diameter
    if not 0.5 <= factor <= 200:
        raise RuntimeError("Unexpected import metre scale " + str(imported_diameter))
    return factor, imported_diameter


def ensure_level():
    if LIGHT_LEVEL not in level_paths():
        if unreal.EditorAssetLibrary.does_asset_exist(LIGHT_LEVEL):
            created = unreal.EditorLevelUtils.add_level_to_world(
                current_world(), LIGHT_LEVEL, unreal.LevelStreamingAlwaysLoaded)
        else:
            created = unreal.EditorLevelUtils.create_new_streaming_level(
                unreal.LevelStreamingAlwaysLoaded, LIGHT_LEVEL, False)
        if created is None or LIGHT_LEVEL not in level_paths():
            raise RuntimeError("Could not create or stream the dedicated R04 lighting level")
    make_current(LIGHT_LEVEL)


def existing_by_path():
    return {a.get_path_name():a for a in actors()}


def generated_tags(a):
    return set(str(t) for t in a.tags)


def write_receipt(data):
    batch=1
    while os.path.exists(BASE + "/trimless_4in_apply_batch_%03d.json" % batch):
        batch+=1
    data["batch_number"]=batch
    name=BASE + "/trimless_4in_apply_batch_%03d.json" % batch
    with open(name,"w",encoding="utf-8") as output:
        json.dump(data,output,indent=2)
    with open(RECEIPT,"w",encoding="utf-8") as output:
        json.dump(data,output,indent=2)
    return name


def hit_ceiling_for_addition(item):
    """Verify exact physical ceiling at the interpolated position before new light."""
    x,y,z=item["location_cm"]
    hit=unreal.SystemLibrary.line_trace_single(
        current_world(),unreal.Vector(x,y,z-45),unreal.Vector(x,y,z+45),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],
        unreal.DrawDebugTrace.NONE,False)
    if hit is None:
        return None
    actor=None
    loc=None
    for piece in hit.to_tuple():
        if actor is None and isinstance(piece,unreal.Actor):
            actor=piece
        if loc is None and isinstance(piece,unreal.Vector):
            loc=piece
    if actor is None or loc is None or not actor.get_actor_label().startswith("Ceilings_"):
        return None
    if abs(loc.z-z)>45:
        return None
    return loc.z


def hit_field(hit, name):
    """Read the ACTUALLY VERIFIED UE 5.9 HitResult tuple, never named attrs.

    Prime inspected native UE 5.9: length 18; 0=blocking, 1=overlap,
    4=location, 5=impact_point, 6=normal, 7=impact_normal,
    9=actor, 10=component. Named properties are unavailable and raise.
    """
    if hit is None:
        return None
    tuple_offsets={
        "initial_overlap":1,"start_penetrating":1,
        "location":4,"impact_point":5,
        "normal":6,"impact_normal":7,
        "hit_actor":9,"actor":9,"hit_component":10,
    }
    index=tuple_offsets.get(name)
    if index is None:
        return None
    parts=hit.to_tuple()
    if len(parts)!=18:
        raise RuntimeError("Unrecognized UE HitResult tuple length: "+str(len(parts)))
    return parts[index]


def hit_actor(hit):
    actor=hit_field(hit,"hit_actor")
    if isinstance(actor,unreal.Actor):
        return actor
    actor=hit_field(hit,"actor")
    if isinstance(actor,unreal.Actor):
        return actor
    if hit is not None:
        for value in hit.to_tuple():
            if isinstance(value,unreal.Actor):
                return value
    return None


def hit_point(hit):
    # ImpactPoint is the actual contact on the physical surface, never the
    # imported actor's transform origin or an arbitrary tuple vector.
    point=hit_field(hit,"impact_point")
    if not isinstance(point,unreal.Vector):
        point=hit_field(hit,"location")
    return point if isinstance(point,unreal.Vector) else None


def hit_normal(hit):
    value=hit_field(hit,"impact_normal")
    if not isinstance(value,unreal.Vector):
        value=hit_field(hit,"normal")
    return value if isinstance(value,unreal.Vector) else None


def trace(start,end,ignored):
    return unreal.SystemLibrary.line_trace_single(
        current_world(),unreal.Vector(*start),unreal.Vector(*end),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,ignored,
        unreal.DrawDebugTrace.NONE,False)


def preflight_existing_ceiling(item,source):
    """Classify physical ceiling or structural floor UNDERSIDE at saved XY.

    A Floors_* actor is only usable if it is an overhead slab in the source
    unit, entered from below with a down-facing normal, with a distinct top face
    above it and unobstructed space for the flush aperture underneath.
    """
    x,y,z=item["location_cm"]
    hit=trace((x,y,z-45),(x,y,z+45),[source])
    if hit is None:
        return None,"NO_CEILING_TRACE_HIT"
    actor=hit_actor(hit)
    point=hit_point(hit)
    if actor is None or point is None:
        return None,"HIT_MISSING_ACTOR_OR_NATIVE_IMPACT_POINT"
    label=actor.get_actor_label()
    source_level=level_path(source)
    hit_level=level_path(actor)
    if source_level!=UNIT_SOURCE_LEVELS.get(item.get("unit")):
        return None,"SOURCE_UNIT_LEVEL_MISMATCH:"+source_level
    shared_floor=(label.startswith("Floors_")
                  and hit_level==SHARED_STRUCTURAL_LEVEL)
    # The Shell sublevel legitimately owns structural slab and roof-deck
    # undersides spanning all four unit sublevels. Other unit-owned actor
    # hits remain prohibited; only actual Floors_* may use this exception.
    if hit_level!=source_level and not shared_floor:
        return None,"CROSS_UNIT_OR_UNRECOGNIZED_STACK_HIT:"+label
    delta=float(point.z)-z
    if abs(delta)>MAX_CEILING_OFFSET_CM:
        return None,"CEILING_OFFSET_GT_35CM:"+label
    overlapping=hit_field(hit,"initial_overlap")
    if overlapping is None:
        overlapping=hit_field(hit,"start_penetrating")
    if overlapping is True:
        return None,"TRACE_BEGINS_INSIDE_SOLID:"+label
    normal=hit_normal(hit)
    if normal is None:
        return None,"HIT_SURFACE_NORMAL_UNAVAILABLE:"+label
    if float(normal.z)>-0.85:
        return None,"NOT_DOWN_FACING_UNDERSIDE:"+label

    kind=None
    top_gap=None
    if label.startswith("Ceilings_"):
        kind="CEILING_GWB_UNDERSIDE"
    elif label.startswith("Floors_"):
        if item.get("floor")=="R" and "ROOF_DECK" in label.upper():
            return None,"ROOF_EXPOSED_DECK_NO_COVER_PROOF:"+label
        # Reverse trace must hit the SAME physical slab's upper face ABOVE
        # the underside. A coincident top/underside or different object is HOLD.
        upper=trace((x,y,point.z+75),(x,y,point.z+0.25),[source])
        top_actor=hit_actor(upper)
        top_point=hit_point(upper)
        top_normal=hit_normal(upper)
        if (top_actor is None or top_point is None or top_normal is None):
            return None,"FLOOR_TOP_FACE_UNVERIFIED:"+label
        if top_actor.get_path_name()!=actor.get_path_name():
            return None,"FLOOR_TOP_OTHER_OBJECT:"+label
        top_gap=float(top_point.z)-float(point.z)
        if not (MIN_FLOOR_THICKNESS_CM<=top_gap<=MAX_FLOOR_THICKNESS_CM):
            return None,"FLOOR_TOP_COINCIDENT_OR_WRONG_THICKNESS:"+label
        if float(top_normal.z)<0.85:
            return None,"FLOOR_REVERSE_HIT_NOT_TOP_FACE:"+label
        kind=("FLOOR_VERIFIED_SHARED_SHELL_UNDERSIDE" if shared_floor
              else "FLOOR_VERIFIED_UNIT_STRUCTURAL_UNDERSIDE")
    else:
        return None,"HIT_NOT_CEILING_OR_OVERHEAD_SLAB:"+label

    # Verify free space directly below the precise aperture plane. This
    # rejects a position clipped by other ceilings, soffits or equipment.
    clear=trace((x,y,point.z-0.85),(x,y,point.z-10.85),[source,actor])
    if clear is not None:
        clear_actor=hit_actor(clear)
        blocker=clear_actor.get_actor_label() if clear_actor is not None else "UNIDENTIFIED"
        return None,"APERTURE_DOWNWARD_CLEARANCE_BLOCKED:"+blocker

    return {
        "classification":kind,
        "ceiling_z_cm":round(float(point.z),3),
        "source_level":source_level,
        "hit_level":hit_level,
        "ownership":"SHARED_STRUCTURAL_SHELL" if shared_floor else "SAME_UNIT_LEVEL",
        "hit_normal_z":round(float(normal.z),3),
        "verified_floor_thickness_cm":round(top_gap,2) if top_gap is not None else None,
        "original_light_to_ceiling_delta_cm":round(delta,2),
        "final_aperture_plane_delta_cm":-0.8,
        "ceiling_actor":actor.get_path_name(),
    },None


def apply():
    manifest = json.load(open(LAYOUT, encoding="utf-8"))
    report = {
        "layout": LAYOUT, "light_level":LIGHT_LEVEL,
        "script_revision":SCRIPT_REVISION,
        "status":"STARTED", "source_fixture_actor_changes":[],
        "added_aperture_actors":[], "skipped":[], "holds":[],
        "source_emitter_changes":0, "new_light_actors":0,
        "added_spacing_lights":[], "added_spacing_apertures":[],
        "targeted_saves":[],
    }
    wp = current_world().get_path_name().split(".")[0]
    if wp != MASTER:
        raise RuntimeError("Open the target working scene first: " + MASTER + "; currently " + wp)
    if not os.path.isfile(GLB):
        raise RuntimeError("Missing procedural 4in aperture GLB: " + GLB)
    if manifest["aperture_mm"] != 101.6:
        raise RuntimeError("Wrong layout aperture; expected 101.6 mm")
    # Resolve exact source actors and pointlights before any mutation.
    original = existing_by_path()
    existing_labels={a.get_actor_label() for a in original.values()
                     if TAG in generated_tags(a)}
    ready = []
    for item in manifest["placements"]:
        if item["status"] != "READY_SOURCE_RETROFIT":
            report["holds"].append({"id":item["id"],"reason":item["status"]})
            continue
        source = original.get(item["source_fixture_actor"])
        matched = [original.get(path) for path in item["existing_emitter_actors"]]
        if source is None or len(matched) != 2 or any(m is None or not isinstance(m, unreal.PointLight) for m in matched):
            report["holds"].append({"id":item["id"],"reason":"RUNTIME_SOURCE_ACTOR_OR_EMITTER_MISSING"})
            continue
        if source.get_class().get_name() != "StaticMeshActor":
            report["holds"].append({"id":item["id"],"reason":"RUNTIME_SOURCE_CLASS_MISMATCH"})
            continue
        original_position=source.get_actor_location()
        if (abs(float(original_position.x)-item["location_cm"][0])>1.0 or
                abs(float(original_position.y)-item["location_cm"][1])>1.0):
            report["holds"].append({"id":item["id"],"reason":"RUNTIME_SOURCE_POSITION_DRIFT"})
            continue
        # Batch 001 already produced 6 correct source retrofits, each with
        # three real imported geometry actors. Do not retrace, respawn or
        # change their hidden originals. Any incomplete set is an explicit HOLD.
        names=[item["id"]+"_G%02d"%index for index in range(3)]
        present=sum(name in existing_labels for name in names)
        was_hidden=not source.static_mesh_component.is_visible()
        if present==3 and was_hidden:
            report["skipped"].append({"id":item["id"],"reason":"ALREADY_APPLIED_BATCH1_PRESERVED"})
            continue
        if present or was_hidden:
            report["holds"].append({"id":item["id"],"reason":
                "PARTIAL_PREEXISTING_APERTURE_OR_SOURCE_HIDDEN",
                "aperture_meshes_present":present,"source_mesh_hidden":was_hidden})
            continue
        ready.append((item,source,matched))
    # Complete a read-only geometric contact pass for every eligible fixture
    # BEFORE importing or spawning. A missing/uncertain ceiling leaves its
    # source fixture and source lights untouched.
    supported=[]
    report["ceiling_preflight"]=[]
    report["ceiling_preflight_classification"]=[]
    for item,source,matched in ready:
        contact,error=preflight_existing_ceiling(item,source)
        report["ceiling_preflight_classification"].append({
            "id":item["id"],
            "result":contact["classification"] if contact else error,
            "accepted":bool(contact),
            "hit_actor":contact["ceiling_actor"] if contact else None,
            "hit_z_cm":contact["ceiling_z_cm"] if contact else None,
        })
        if error:
            report["holds"].append({"id":item["id"],"reason":error})
            continue
        report["ceiling_preflight"].append({"id":item["id"],**contact})
        supported.append((item,source,matched,contact))
    counts={}
    for item in report["ceiling_preflight_classification"]:
        reason=item["result"].split(":",1)[0]
        counts[reason]=counts.get(reason,0)+1
    report["ceiling_contact_counts"]=counts
    if not supported:
        report["status"]="HOLD_NO_VERIFIED_SOURCE_CEILING_CONTACT"
        report["source_retrofit_pending_after_batch"]=len(ready)
        report["already_applied_preserved"]=sum(s["reason"]=="ALREADY_APPLIED_BATCH1_PRESERVED" for s in report["skipped"])
        report["batch_receipt"]=write_receipt(report)
        return report
    meshes=get_mesh_assets()
    factor, imported_diameter=mesh_scale(meshes)
    report["imported_meshes"]=[m.get_path_name() for m in meshes]
    report["imported_glb_max_outer_diameter_cm"]=round(imported_diameter,4)
    report["aperture_uniform_actor_scale"]=round(factor,5)
    ensure_level()
    existed={a.get_actor_label() for a in actors() if TAG in generated_tags(a)}
    touched=set()
    subsystem=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    attempted=0
    for item,source,matched,contact in supported:
        source_path=level_path(source)
        prefix=item["id"]
        names=[prefix+"_G%02d"%k for k in range(len(meshes))]
        if all(n in existed for n in names):
            report["skipped"].append({"id":prefix,"reason":"ALREADY_APPLIED"})
            continue
        # Partial older runs require prime reconciliation, not blind duplication.
        if any(n in existed for n in names):
            report["holds"].append({"id":prefix,"reason":"PARTIAL_PREEXISTING_R04_APERTURE"})
            continue
        # Already-hidden source with missing replacement is an interrupted old
        # operation; preserve it for prime reconciliation, never hide twice.
        if not source.static_mesh_component.is_visible():
            report["holds"].append({"id":prefix,"reason":"ORIGINAL_SOURCE_MESH_ALREADY_HIDDEN_WITHOUT_COMPLETE_R04"})
            continue
        if attempted>=BATCH_LIMIT:
            continue
        attempted+=1
        make_current(LIGHT_LEVEL)
        created=[]
        original_was_visible=source.static_mesh_component.is_visible()
        try:
            x,y,_=item["location_cm"]
            loc=unreal.Vector(x,y,contact["ceiling_z_cm"]-0.8)
            for index,mesh in enumerate(meshes):
                actor=subsystem.spawn_actor_from_class(unreal.StaticMeshActor,loc,unreal.Rotator())
                if actor is None:
                    raise RuntimeError("StaticMeshActor spawn failed for " + prefix)
                created.append(actor)
                actor.set_actor_label(names[index])
                actor.tags=[unreal.Name(TAG),unreal.Name(prefix)]
                actor.set_folder_path(FOLDER)
                actor.static_mesh_component.set_static_mesh(mesh)
                actor.set_actor_scale3d(unreal.Vector(factor,factor,factor))
            # Source originals remain in source levels with source asset unchanged.
            # Preserve their state via per-component visibility only after all 3 spawn.
            component=source.static_mesh_component
            component.modify()
            component.set_visibility(False,True)
            source.modify()
            tags=[unreal.Name(str(t)) for t in source.tags]
            if TAG_SOURCE_HIDDEN not in [str(t) for t in tags]:
                tags.append(unreal.Name(TAG_SOURCE_HIDDEN))
            source.tags=tags
            touched.add(source_path)
            report["source_fixture_actor_changes"].append(source.get_path_name())
            report["added_aperture_actors"].extend(a.get_path_name() for a in created)
        except Exception as ex:
            # Failed insert must never leave the old source can invisible.
            try:
                source.static_mesh_component.set_visibility(original_was_visible,True)
            except Exception:
                report["holds"].append({"id":prefix,"reason":"SOURCE_VISIBILITY_RESTORE_FAILED"})
            for a in created:
                try: subsystem.destroy_actor(a)
                except Exception: pass
            report["holds"].append({"id":prefix,"reason":"SPAWN_OR_HIDE_FAILED:"+str(ex)})
            # Original source remains if spawning fails; if failure came after hide,
            # prime should inspect this one source actor before attempting recovery.
    # Leave new photometric midpoint candidates until the source-can retrofit
    # has finished in its bounded batches.
    now={a.get_actor_label() for a in actors() if TAG in generated_tags(a)}
    remaining=sum(1 for item,_,_,_ in supported
                  if not all(item["id"]+"_G%02d"%k in now for k in range(len(meshes))))
    report["source_retrofit_pending_after_batch"]=remaining
    report["batch_limit"]=BATCH_LIMIT
    report["already_applied_preserved"]=sum(s["reason"]=="ALREADY_APPLIED_BATCH1_PRESERVED" for s in report["skipped"])
    for item in (manifest.get("additions",[]) if remaining==0 else []):
        prefix=item["id"]
        names=[prefix+"_G%02d"%k for k in range(len(meshes))]
        light_name=prefix+"_700lm_Spot"
        live=actors()
        labels={a.get_actor_label() for a in live if TAG in generated_tags(a)}
        if all(name in labels for name in names+[light_name]):
            report["skipped"].append({"id":prefix,"reason":"SPACING_INSERT_ALREADY_PRESENT"})
            continue
        if any(name in labels for name in names+[light_name]):
            report["holds"].append({"id":prefix,"reason":"PARTIAL_SPACING_INSERT_EXISTS"})
            continue
        # Reject every existing PointLight / SpotLight within 95cm in plan and
        # 90cm in elevation. This includes non-can lighting families.
        x,y,z=item["location_cm"]
        existing_near=[]
        for a in live:
            if not isinstance(a,(unreal.PointLight,unreal.SpotLight)):
                continue
            loc=a.get_actor_location()
            if (abs(loc.z-z)<90 and
                (loc.x-x)**2+(loc.y-y)**2 < 95**2):
                existing_near.append(a.get_actor_label())
        if existing_near:
            report["holds"].append({"id":prefix,"reason":"EXISTING_LIGHT_WITHIN_95CM",
                                    "actors":existing_near})
            continue
        ceiling_z=hit_ceiling_for_addition(item)
        if ceiling_z is None:
            report["holds"].append({"id":prefix,"reason":"NO_VERIFIED_CEILING_CONTACT"})
            continue
        make_current(LIGHT_LEVEL)
        created=[]
        try:
            position=unreal.Vector(x,y,ceiling_z-0.8)
            for index,mesh in enumerate(meshes):
                actor=subsystem.spawn_actor_from_class(unreal.StaticMeshActor,position,unreal.Rotator())
                if actor is None: raise RuntimeError("Cannot spawn midpoint aperture")
                created.append(actor)
                actor.set_actor_label(names[index])
                actor.tags=[unreal.Name(TAG),unreal.Name(prefix)]
                actor.set_folder_path(FOLDER)
                actor.static_mesh_component.set_static_mesh(mesh)
                actor.set_actor_scale3d(unreal.Vector(factor,factor,factor))
            spot=subsystem.spawn_actor_from_class(
                unreal.SpotLight,unreal.Vector(x,y,ceiling_z-4.0),
                unreal.Rotator(pitch=-90.0,yaw=0.0,roll=0.0))
            if spot is None: raise RuntimeError("Cannot spawn new 700lm spot")
            created.append(spot)
            spot.set_actor_label(light_name)
            spot.tags=[unreal.Name(TAG),unreal.Name(prefix)]
            spot.set_folder_path(FOLDER)
            c=spot.light_component
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_editor_property("intensity_units",unreal.LightUnits.LUMENS)
            c.set_editor_property("intensity",float(item["photometry"]["lumens"]))
            c.set_editor_property("use_temperature",True)
            c.set_editor_property("temperature",float(item["photometry"]["color_temperature_k"]))
            c.set_editor_property("inner_cone_angle",25.0)
            c.set_editor_property("outer_cone_angle",35.0)
            c.set_editor_property("attenuation_radius",float(item["photometry"]["attenuation_radius_cm"]))
            c.set_editor_property("source_radius",3.0)
            c.set_editor_property("cast_shadows",True)
            report["added_spacing_apertures"].extend(a.get_path_name() for a in created if isinstance(a,unreal.StaticMeshActor))
            report["added_spacing_lights"].append(spot.get_path_name())
            report["new_light_actors"]+=1
        except Exception as ex:
            for a in created:
                try:subsystem.destroy_actor(a)
                except Exception:pass
            report["holds"].append({"id":prefix,"reason":"SPACING_INSERT_FAILED:"+str(ex)})
    # Each explicit map, including new lighting sublevel, is saved by name.
    # Never Save All, never save Datasmith or production levels.
    for path in sorted(touched | {LIGHT_LEVEL}):
        report["targeted_saves"].append(save_selected(path))
    if touched:
        report["targeted_saves"].append(save_selected(MASTER))
    make_current(MASTER)
    report["status"]=("MORE_BATCHES" if remaining else
                     ("COMPLETED_WITH_HOLDS" if report["holds"] else "COMPLETED"))
    report["added_aperture_count"]=len(report["added_aperture_actors"])
    report["added_aperture_count"]+=len(report["added_spacing_apertures"])
    report["retrofitted_source_fixtures"]=len(report["source_fixture_actor_changes"])
    report["batch_receipt"]=write_receipt(report)
    unreal.log("TRIMLESS_R04 "+json.dumps({k:report[k] for k in [
        "status","retrofitted_source_fixtures","added_aperture_count",
        "source_emitter_changes","new_light_actors","targeted_saves",
        "source_retrofit_pending_after_batch"]}))
    return report


if __name__=="__main__":
    apply()
else:
    # Unreal's Python console often executes source with __name__ == __main__.
    apply()
