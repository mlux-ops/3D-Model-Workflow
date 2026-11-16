"""PRIME ONLY: Unreal 5.9 read-only 4F trimless orientation/ceiling proof.

Run in the *already open* /Game/Wieland1529/L_Site_M4 after native render idle.
Only reads live scene; only filesystem write is R16_NATIVE_PROOF_RESULT.json.
Does not set viewport, spawn/destroy/move actors, edit materials, or save levels.
Source SHAs and exact R12 27-installed / 13-HOLD identities are fail-closed.
"""
import hashlib
import json
import math
from pathlib import Path

import unreal

HERE = Path(__file__).resolve().parent
NORTH = HERE.parent
ROOT = HERE.parents[4]  # docs/unreal/1529_wieland (Path.parents[0] is wells_north)
R12 = NORTH / "lighting_r12_fourth_floor"
R04_GLB = NORTH / "lighting_r04" / "Trimless_4in_101p6mm_Aperture_R04.glb"
SCHEDULE = R12 / "fourth_floor_source_aperture_schedule_R12.json"
READBACK = R12 / "fourth_floor_native_applied_readback_R12_R02.json"
ROUTE = ROOT / "owner_review" / "paths" / "South Penthouse R14 Third Fourth Roof Focus Corrected.json"
OUTPUT = HERE / "R16_NATIVE_PROOF_RESULT.json"
MASTER = "/Game/Wieland1529/L_Site_M4"
R12_LEVEL = "/Game/Wieland1529/Lighting/L_Trimless4in_R04"
TAG = "W1529.Trimless4in.R12.FourthFloor"
SOURCE_TAG = "W1529.Trimless4in.R12.FourthFloor.SourceHidden"
EXPECTED_HASHES = {
    SCHEDULE: "32fbac1efc452499558abbb7d4209860ecbe8f04f8a61bb98a9fd4210a579ba2",
    R04_GLB: "2989f27967d8fac95c6463b5e4726d8cdf61c226342127d0629b97d336d161a0",
    READBACK: "ad73a723d4688890f1e91c4d266d67ed6e9b534a1e1afa12367feec517cc9230",
    ROUTE: "19058e66512a1bd11992ac7d85ff3075e34aa420bf65f3392d33f5961e50e85c",
    R12 / "fourth_floor_apply_batch_R12_001.json": "135e3ec998675c802fbdb75a69e4ee3e9ca048369c2131d4918bd7dae8ff6a54",
    R12 / "fourth_floor_apply_batch_R12_002.json": "79d50caaac67f10bfad975e6d8c5c98f1e427f539a6303ade3026df5883c042c",
    R12 / "fourth_floor_apply_batch_R12_003.json": "fde2eee41d9c37a698041240079a7fe0915e1f35c4d560f37c292810a47db473",
    R12 / "fourth_floor_R12_source_light_visibility_recovery_R01.json": "9936f58995089e4effc4d0c0021ed2741adb276d93f0e77685371534a8cffb9e",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def v3(v):
    return [round(float(v.x), 5), round(float(v.y), 5), round(float(v.z), 5)]


def v(a):
    return unreal.Vector(float(a[0]), float(a[1]), float(a[2]))


def level(a):
    return a.get_outer().get_outermost().get_name()


def try_property(obj, key):
    try:
        return obj.get_editor_property(key)
    except Exception:
        return None


def transform_point(t, p):
    # Unreal APIs differ across minor UE5 releases. A missing transform
    # method is a failed geometry proof; never substitute an assumed axis.
    if hasattr(unreal.MathLibrary, "transform_location"):
        return unreal.MathLibrary.transform_location(t, p)
    if hasattr(t, "transform_location"):
        return t.transform_location(p)
    raise RuntimeError("CANNOT_READ_COMPONENT_WORLD_TRANSFORM_LOCATION")


def mesh_data(actor):
    comp = actor.static_mesh_component
    mesh = try_property(comp, "static_mesh")
    if mesh is None:
        raise RuntimeError("MISSING_INSTALLED_STATIC_MESH")
    b = mesh.get_bounds()
    local = [[float(getattr(b.origin, axis)),float(getattr(b.box_extent, axis))]
             for axis in ("x","y","z")]
    lo = [ctr-ext for ctr,ext in local]
    hi = [ctr+ext for ctr,ext in local]
    corners = [unreal.Vector(x,y,z) for x in (lo[0],hi[0])
               for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
    transform = comp.get_world_transform()
    wcorners = [v3(transform_point(transform,q)) for q in corners]
    low = [min(p[i] for p in wcorners) for i in range(3)]
    high = [max(p[i] for p in wcorners) for i in range(3)]
    center = v3(transform_point(transform,b.origin))
    material_data = []
    slots = try_property(mesh,"static_materials") or []
    for i in range(len(slots)):
        slot = slots[i]
        mat = comp.get_material(i)
        base = mat
        try:
            if isinstance(mat,unreal.MaterialInstance):
                base = mat.get_base_material()
        except Exception:
            pass
        two_sided = try_property(base,"two_sided")
        material_data.append({
            "index":i,
            "slot_name":str(try_property(slot,"material_slot_name")),
            "actual_material":mat.get_path_name() if mat else None,
            "base_material":base.get_path_name() if base else None,
            "base_material_two_sided":bool(two_sided) if two_sided is not None else None,
        })
    rot = actor.get_actor_rotation()
    scale = actor.get_actor_scale3d()
    return {
        "actor_path":actor.get_path_name(),"label":actor.get_actor_label(),"owning_level":level(actor),
        "tags":[str(t) for t in actor.tags],"actor_location_cm":v3(actor.get_actor_location()),
        "actor_pitch_yaw_roll_deg":[round(float(rot.pitch),4),round(float(rot.yaw),4),round(float(rot.roll),4)],
        "actor_scale":v3(scale),"component_world_origin_cm":v3(transform_point(transform,unreal.Vector())),
        "mesh_asset":mesh.get_path_name(),
        "mesh_local_bounds_center_cm":v3(b.origin),"mesh_local_bounds_half_extent_cm":v3(b.box_extent),
        "mesh_local_dimensions_cm":[round(hi[i]-lo[i],5) for i in range(3)],
        "mesh_world_bounds_min_cm":low,"mesh_world_bounds_max_cm":high,
        "mesh_world_dimensions_cm":[round(high[i]-low[i],5) for i in range(3)],
        "mesh_world_bound_center_cm":center,
        "visible":bool(comp.is_visible()),
        "materials":material_data,
    }


def trace(w, start, finish, ignored):
    raw = unreal.SystemLibrary.line_trace_single(
        w,v(start),v(finish),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True,ignored,unreal.DrawDebugTrace.NONE,False)
    if raw is None:
        return {"hit":False}
    t = raw.to_tuple()
    if len(t) != 18:
        raise RuntimeError("HIT_RESULT_TUPLE_NOT_18")
    a = t[9]
    return {"hit":bool(t[0]),"initial_overlap":bool(t[1]),
            "actor_path":a.get_path_name() if isinstance(a,unreal.Actor) else None,
            "actor_label":a.get_actor_label() if isinstance(a,unreal.Actor) else None,
            "impact_cm":v3(t[5]),"normal":v3(t[7])}


def material_name_check(mesh_rows):
    expect = ["Dark_deep_conical_baffle","Plaster_flush_transition_4in","Warm_diffuser"]
    return [expect[i].lower() in mesh_rows[i]["mesh_asset"].lower() for i in range(3)]


def classify_recess(part):
    baffle, ring, diffuser = part
    a = ring["mesh_world_bound_center_cm"]
    b = diffuser["mesh_world_bound_center_cm"]
    delta = [round(b[i]-a[i],5) for i in range(3)]
    mag = math.sqrt(sum(t*t for t in delta))
    dims_ring = ring["mesh_world_dimensions_cm"]
    dims_diffuser = diffuser["mesh_world_dimensions_cm"]
    # Correct, source-authored orientation: ring horizontal and +Z diffuser
    # behind it by 3.0675cm. Horizontal/import-rotated/inverted are distinct.
    plane_horizontal = (abs(dims_ring[0]-10.52)<0.40 and abs(dims_ring[1]-10.52)<0.40
                        and dims_ring[2]<0.30 and dims_diffuser[2]<0.30)
    if abs(mag-3.0675)>0.6:
        label="HOLD_RECESS_AXIS_MAGNITUDE_NOT_SOURCE_MATCHED"
    elif plane_horizontal and delta[2]>2.4 and math.hypot(delta[0],delta[1])<0.5:
        label="UPWARD_RECESS_AXIS_MATCHES_SOURCE"
    elif plane_horizontal and delta[2]<-2.4 and math.hypot(delta[0],delta[1])<0.5:
        label="RECESS_AXIS_DOWNWARD_INVERTED"
    elif abs(delta[2])<0.6 and math.hypot(delta[0],delta[1])>2.4:
        label="RECESS_AXIS_SIDEWAYS_GLTF_IMPORT"
    else:
        label="HOLD_RECESS_AXIS_UNCLASSIFIED"
    return {"classification":label,"recess_vector_ring_to_diffuser_cm":delta,
            "recess_vector_magnitude_cm":round(mag,4),
            "ring_horizontal_axis_verified":plane_horizontal,
            "source_authored_recess_vector_expected_cm":[0,0,3.0675]}


def main():
    hashes = {}
    for path,expected in EXPECTED_HASHES.items():
        if not path.is_file():
            raise RuntimeError("R16_MISSING_PINNED_SOURCE:"+str(path))
        current = sha(path)
        if current != expected:
            raise RuntimeError("R16_PINNED_SOURCE_SHA_DRIFT:"+str(path))
        hashes[str(path)] = current
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    world_path = world.get_path_name().split(".")[0]
    if world_path != MASTER:
        raise RuntimeError("R16_WRONG_UNREAL_WORLD:"+world_path)
    items = json.loads(SCHEDULE.read_text(encoding="utf-8"))["placements"]
    readback = json.loads(READBACK.read_text(encoding="utf-8"))
    byid = {p["id"]:p for p in items}
    rows = {p["id"]:p for p in readback["results"]}
    accepted = [p for p in readback["results"] if p["status"]=="PASS_INSTALLED"]
    held = [p for p in readback["results"] if p["status"]=="PASS_ORIGINAL_HOLD"]
    if (len(byid)!=40 or len(accepted)!=27 or len(held)!=13 or len(rows)!=40 or
        readback.get("status")!="VERIFIED_27_INSTALLED_13_UNCHANGED" or
        readback.get("original_source_sha256")!=EXPECTED_HASHES[SCHEDULE]):
        raise RuntimeError("R16_READBACK_TARGET_COUNTS_OR_SOURCE_IDENTITY_CHANGED")
    ceiling_z = {}
    for name in ("001","002","003"):
        receipt = json.loads((R12 / ("fourth_floor_apply_batch_R12_"+name+".json")).read_text(encoding="utf-8"))
        for item in receipt["changed"]:
            key = item["id"]
            if key in ceiling_z:
                raise RuntimeError("DUPLICATE_APPLIED_SOURCE_IN_BATCH_RECEIPTS:"+key)
            ceiling_z[key]=float(item["aperture_underface_z_cm"])
    if set(ceiling_z) != {row["id"] for row in accepted}:
        raise RuntimeError("R16_BATCH_APPLIED_COUNT_DISAGREES_WITH_R02")

    live = {a.get_path_name():a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}
    result = {"schema":"w1529.r16.native_readonly_4f_mesh_camera_proof.v1",
              "mode":"READ_ONLY_NO_EDITOR_MUTATIONS", "world":world_path,
              "hash_gates":hashes,"verified_27_from_saved_R12_R02":len(accepted),
              "held_13_from_saved_R12_R02":len(held),"fixture_proof":[],"original_held":[],
              "camera_proof_stations":[],"errors":[],
              "policy":"Do not apply any asset rotation, Z translation or material change until live three-component bound/axis and occlusion proof is reviewed"}

    for row in accepted:
        item=byid[row["id"]]
        label_prefix=row["id"].replace("TRIMLESS_R04_","TRIMLESS_R12_")
        errs=[]; meshes=[]
        actor_objects=[]
        if len(row["aperture_actors"])!=3:
            errs.append("NOT_THREE_APERTURE_ACTORS")
        for i,path in enumerate(row["aperture_actors"]):
            a=live.get(path)
            actor_objects.append(a)
            if a is None or not isinstance(a,unreal.StaticMeshActor):
                errs.append("MISSING_R12_ACTOR_"+str(i));continue
            if a.get_actor_label()!=label_prefix+"_G%02d"%i or level(a)!=R12_LEVEL:
                errs.append("R12_ACTOR_LABEL_OR_OWNING_LEVEL_DRIFT_"+str(i))
            if not {TAG,row["id"]}.issubset({str(t) for t in a.tags}):
                errs.append("R12_ACTOR_TAG_DRIFT_"+str(i))
            try:
                meshes.append(mesh_data(a))
            except Exception as exc:
                errs.append("R12_MESH_READ_FAILURE_%s:%s"%(i,exc))
        expected_loc=item["source_emitter_location_cm"]
        for a in actor_objects:
            if a is not None:
                p=v3(a.get_actor_location())
                if abs(p[0]-expected_loc[0])>0.20 or abs(p[1]-expected_loc[1])>0.20:
                    errs.append("R12_ACTOR_XY_DIFFERS_FROM_SOURCE")
                if abs(p[2]-(ceiling_z[row["id"]]-0.8))>0.20:
                    errs.append("R12_ACTOR_Z_DIFFERS_FROM_UNDERSIDE_MINUS_0P8CM")
        source=live.get(item["source_fixture_actor"])
        main=live.get(item["main_source"]["actor_path"])
        dummy=live.get(item["dummy_source"]["actor_path"])
        if source is None or not isinstance(source,unreal.StaticMeshActor):
            errs.append("ORIGINAL_SOURCE_ACTOR_MISSING")
        elif source.static_mesh_component.is_visible() or SOURCE_TAG not in {str(t) for t in source.tags}:
            errs.append("ORIGINAL_27_SOURCE_MESH_NOT_HIDDEN_AS_VERIFIED")
        light = None
        if main is None or not isinstance(main,unreal.PointLight):
            errs.append("REAL_SOURCE_MAIN_POINTLIGHT_MISSING")
        else:
            c=main.light_component
            p=v3(c.get_world_location())
            light={"main_path":main.get_path_name(),"main_xyz_cm":p,
                   "main_z_above_ceiling_underside_cm":round(p[2]-ceiling_z[row["id"]],4),
                   "visible":bool(try_property(c,"visible")),
                   "intensity":float(try_property(c,"intensity")),
                   "temperature_k":float(try_property(c,"temperature")),
                   "ies_texture":str(try_property(c,"ies_texture"))}
            if not light["visible"]:
                errs.append("SOURCE_MAIN_LIGHT_NOT_VISIBLE_AFTER_R01_REPAIR")
            if abs(light["temperature_k"]-3000)>1 or "IES_GENERIC_downlight_60deg" not in light["ies_texture"]:
                errs.append("SOURCE_MAIN_PHOTOMETRY_DRIFT")
        if dummy is None or not isinstance(dummy,unreal.PointLight):
            errs.append("ORIGINAL_DUMMY_LIGHT_MISSING")
        else:
            if light is not None:
                light["dummy_xyz_cm"]=v3(dummy.light_component.get_world_location())
                light["dummy_visible"]=bool(try_property(dummy.light_component,"visible"))
        if len(meshes)==3:
            if not all(material_name_check(meshes)):
                errs.append("R12_MESH_PART_ORDER_OR_IMPORT_ASSET_DRIFT")
            orientation=classify_recess(meshes)
            if orientation["classification"]!="UPWARD_RECESS_AXIS_MATCHES_SOURCE":
                errs.append(orientation["classification"])
        else:
            orientation={"classification":"HOLD_INCOMPLETE_MESH_BOUND_DATA"}
        # The ring must be flush. Its lowest world bound cannot extend >1.2cm
        # below the measured ceiling; otherwise there is a visible stand-off.
        ring_bottom=meshes[1]["mesh_world_bounds_min_cm"][2] if len(meshes)==3 else None
        if ring_bottom is not None and ring_bottom < ceiling_z[row["id"]]-1.2:
            errs.append("RING_MESH_PROJECTS_MORE_THAN_1P2CM_BELOW_CEILING")
        target={"id":row["id"],"unit":item["unit"],
                "ceiling_proof_underface_z_cm":ceiling_z[row["id"]],
                "expected_actor_z_cm":round(ceiling_z[row["id"]]-0.8,4),
                "source_pointlight":light,"source_fixture":item["source_fixture_actor"],
                "mesh_parts":meshes,"mesh_orientation":orientation,
                "ring_bottom_below_underface_cm":round(ceiling_z[row["id"]]-ring_bottom,4) if ring_bottom is not None else None,
                "errors":errs}
        result["fixture_proof"].append(target)
        result["errors"].extend(row["id"]+":"+str(x) for x in errs)

    for row in held:
        item=byid[row["id"]]
        source=live.get(item["source_fixture_actor"])
        errors=[]
        if source is None or not isinstance(source,unreal.StaticMeshActor):
            errors.append("HELD_SOURCE_ACTOR_MISSING")
        elif not source.static_mesh_component.is_visible() or SOURCE_TAG in {str(t) for t in source.tags}:
            errors.append("HELD_ORIGINAL_SOURCE_VISIBILITY_DRIFT")
        result["original_held"].append({"id":row["id"],"source":item["source_fixture_actor"],
                                         "source_visible":source.static_mesh_component.is_visible() if source else None,
                                         "errors":errors})
        result["errors"].extend(row["id"]+":"+str(e) for e in errors)

    # Close-up stations: no camera actor/viewport mutation. One exact R12
    # target in each geometry zone; verify LOS toward the ceiling from a
    # camera 30-45 cm below the aperture. Fixed exposure recommended for
    # comparability; values are capture settings, not measured brightness.
    for suffix in ("SouthPenthouse_4_084","SouthPenthouse_4_094","SouthPenthouse_4_100","NorthPenthouse_4_005"):
        match=next((q for q in result["fixture_proof"] if q["id"].endswith(suffix)),None)
        if match is None:continue
        item=byid[match["id"]]
        x,y,_=item["source_emitter_location_cm"]
        cz=match["ceiling_proof_underface_z_cm"]
        target=[x,y,cz-0.9]
        actor_objects=[live.get(p) for p in rows[match["id"]]["aperture_actors"]]
        source=live.get(item["source_fixture_actor"])
        ignored=[q for q in actor_objects+[source] if q is not None]
        for label,dx,dy in (("camera_xplus",35.0,0.0),("camera_yplus",0.0,35.0)):
            eye=[x+dx,y+dy,cz-35.0]
            try:
                ray=trace(world,eye,target,ignored)
            except Exception as exc:
                ray={"error":str(exc)}
            clear=not ray.get("hit",False) and not ray.get("error")
            look_rot=unreal.MathLibrary.find_look_at_rotation(v(eye),v(target))
            result["camera_proof_stations"].append({
                "id":match["id"],"station":label,"xyz_cm":eye,"look_target_xyz_cm":target,
                "pitch_yaw_roll_deg":[float(look_rot.pitch),float(look_rot.yaw),float(look_rot.roll)],
                "field_of_view_deg":45.0,"capture_exposure":"MANUAL_FIXED_EV100_10_candidate; use identical settings before/after",
                "line_of_sight_readonly_ray":ray,
                "station_clear_to_4in_face":clear,
                "capture_gate":"HOLD_OCCLUDED_OR_UNTESTED" if not clear else "READY_FOR_PRIME_FIXED_EXPOSURE_CLOSEUP",
                "note":"No camera or renderer state changed by this script. Prime captures native stills if LOS is clear."})

    # Independent native roof collision test at four exact known source IDs.
    roof=[]
    for id_suffix in ("SouthPenthouse_4_084","SouthPenthouse_4_094","SouthPenthouse_4_100","NorthPenthouse_4_005"):
        match=next((q for q in result["fixture_proof"] if q["id"].endswith(id_suffix)),None)
        if match is None:continue
        item=byid[match["id"]]
        x,y,_=item["source_emitter_location_cm"]
        z=match["ceiling_proof_underface_z_cm"]
        ignored=[live.get(p) for p in rows[match["id"]]["aperture_actors"]]
        ignored.append(live.get(item["source_fixture_actor"]))
        ignored=[q for q in ignored if q is not None]
        try:
            ceiling_hit=trace(world,[x,y,z-20],[x,y,z+6],ignored)
            inner=trace(world,[x,y,z+2.507],[x,y,z-30],ignored)
        except Exception as exc:
            ceiling_hit={"error":str(exc)};inner={"error":str(exc)}
        roof.append({"id":match["id"],"expected_roof_underface_z_cm":z,
                     "centerline_from_room_up_with_R12_meshes_ignored":ceiling_hit,
                     "from_source_main_pointlight_down_with_R12_meshes_ignored":inner,
                     "interpretation":"A hit on the shared roof deck at exact XY supports solid collision, not proof of a rendered hole. Confirm visibility/masking in a fixed-exposure still."})
    result["roof_occlusion_tests"]=roof
    categories={}
    for r in result["fixture_proof"]:
        label=r["mesh_orientation"]["classification"]
        categories[label]=categories.get(label,0)+1
    result["orientation_counts"]=categories
    result["status"]="FAIL_CLOSED_NATIVE_APERTURE_MISMATCH" if result["errors"] else "PASS_GEOMETRY_BOUNDS_PENDING_VISUAL_CLOSEUPS"
    OUTPUT.write_text(json.dumps(result,indent=2,default=str)+"\n",encoding="utf-8")
    print(json.dumps({"result":str(OUTPUT),"status":result["status"],
                      "examined":len(result["fixture_proof"]),"holds_preserved":len(result["original_held"]),
                      "orientation_counts":categories,"error_count":len(result["errors"]),
                      "camera_stations":len(result["camera_proof_stations"]),
                      "roof_occlusion_tests":len(roof)},indent=2))
    return result


if __name__ == "__main__":
    main()
