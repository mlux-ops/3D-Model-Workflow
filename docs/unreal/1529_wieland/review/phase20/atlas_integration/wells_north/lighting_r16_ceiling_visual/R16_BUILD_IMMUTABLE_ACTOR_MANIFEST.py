"""Build SHA-locked exact R04(93) + R12(27) rotation target manifest offline.

Only writes files in this worker's R16 folder; original receipts are immutable.
"""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
NORTH=HERE.parent
R04=NORTH/"lighting_r04"
R12=NORTH/"lighting_r12_fourth_floor"
OUT=HERE/"R16_VERIFIED_ROTATION_TARGETS.json"
SOURCES={
    R04/"trimless_4in_layout_R04.json":"a0995776cd3bd58bf888f98b09575c5a9bac7aaa1926c08f239690f6e88041a5",
    R04/"Trimless_4in_101p6mm_Aperture_R04.glb":"2989f27967d8fac95c6463b5e4726d8cdf61c226342127d0629b97d336d161a0",
    R04/"trimless_4in_apply_batch_001.json":"4f03ec80d95d9ba17380c79808dc812c3c5f7cb6cf4fa961e5ed065101ec56e3",
    R04/"trimless_4in_apply_batch_002.json":"ef2b942efeab8a0914ea24668614f29ff0c54e898d0f2dd73012a3b97507ceee",
    R04/"trimless_4in_apply_batch_003.json":"e4ede3ce4033b2fef6d63cb405caaeb93882ada6e478d3c74aba5739b16f4605",
    R04/"trimless_4in_apply_batch_004.json":"dd85fb0c0e20889d267b35537b31e965e0b752243fd074f915ccb07abed80463",
    R04/"trimless_4in_apply_batch_005.json":"2c11a9cbdb23b5ca4c6b14916a43cec6868db880d8d8aa995390677e20f25dac",
    R04/"trimless_4in_apply_batch_006.json":"11b7e0f2a2fe0c0f0ab78ca20ff4ed37d2c207d3eadfceb87374263dcca59842",
    R04/"trimless_4in_apply_batch_007.json":"5af90909b35285bc73a4b32ca90eadf08680214c72e2eac0717b403a4c919ba8",
    R12/"fourth_floor_source_aperture_schedule_R12.json":"32fbac1efc452499558abbb7d4209860ecbe8f04f8a61bb98a9fd4210a579ba2",
    R12/"fourth_floor_native_applied_readback_R12_R02.json":"ad73a723d4688890f1e91c4d266d67ed6e9b534a1e1afa12367feec517cc9230",
    R12/"fourth_floor_apply_batch_R12_001.json":"135e3ec998675c802fbdb75a69e4ee3e9ca048369c2131d4918bd7dae8ff6a54",
    R12/"fourth_floor_apply_batch_R12_002.json":"79d50caaac67f10bfad975e6d8c5c98f1e427f539a6303ade3026df5883c042c",
    R12/"fourth_floor_apply_batch_R12_003.json":"fde2eee41d9c37a698041240079a7fe0915e1f35c4d560f37c292810a47db473",
}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def j(p):
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    for p,expected in SOURCES.items():
        actual=digest(p)
        if actual!=expected:
            raise RuntimeError("IMMUTABLE_SOURCE_HASH_CHANGED:"+str(p)+" "+actual)
    r04layout=j(R04/"trimless_4in_layout_R04.json")
    lookup={p["source_fixture_actor"]:p for p in r04layout["placements"]}
    groups=[]
    for i in range(1,8):
        path=R04/("trimless_4in_apply_batch_%03d.json"%i)
        batch=j(path)
        sourcepaths=batch.get("source_fixture_actor_changes",[])
        added=batch.get("added_aperture_actors",[])
        ceilings={q["id"]:q["ceiling_z_cm"] for q in batch.get("ceiling_preflight",[])}
        if len(added)!=3*len(sourcepaths):
            raise RuntimeError("R04_TRIPLET_NOT_MATCHED_TO_CHANGED_SOURCE_"+str(i))
        for n,sp in enumerate(sourcepaths):
            if sp not in lookup:
                raise RuntimeError("R04_APPLIED_SOURCE_NOT_IN_ORIGINAL_LAYOUT:"+sp)
            src=lookup[sp]
            ident=src["id"]
            if ident not in ceilings:
                raise RuntimeError("R04_NO_NATIVE_CEILING_UNDERSIDE_IN_SOURCE_RECEIPT:"+ident)
            groups.append({
                "revision":"R04", "id":ident,"original_source_actor":sp,
                "unit":src["unit"],"floor":src["floor"],
                "original_fixture_xy_cm":src["location_cm"][:2],
                "aperture_underface_z_cm":ceilings[ident],
                "pointlight_paths":src["existing_emitter_actors"],
                "actor_paths":added[n*3:(n+1)*3],
                "actor_labels":[ident+"_G%02d"%k for k in range(3)],
                "required_tag":"W1529.Trimless4in.R04",
                "source_receipt":path.name,
            })
    if len(groups)!=93:
        raise RuntimeError("R04_EXPECTED_93_APPLIED_SOURCE_GROUPS_GOT_"+str(len(groups)))
    r12readback=j(R12/"fourth_floor_native_applied_readback_R12_R02.json")
    r12lookup={p["id"]:p for p in j(R12/"fourth_floor_source_aperture_schedule_R12.json")["placements"]}
    ceiling={}
    for i in range(1,4):
        batch=j(R12/("fourth_floor_apply_batch_R12_%03d.json"%i))
        for item in batch["changed"]:
            if item["id"] in ceiling:raise RuntimeError("R12_DUPLICATE_APPLIED_ID")
            ceiling[item["id"]]=item["aperture_underface_z_cm"]
    hold=[]
    for row in r12readback["results"]:
        src=r12lookup[row["id"]]
        if row["status"]=="PASS_ORIGINAL_HOLD":
            hold.append({"id":row["id"],"source_actor":src["source_fixture_actor"]})
            continue
        if row["status"]!="PASS_INSTALLED" or len(row["aperture_actors"])!=3 or row["id"] not in ceiling:
            raise RuntimeError("R12_UNEXPECTED_NATIVE_READBACK_STATUS:"+row["id"])
        ident=row["id"]
        groups.append({
            "revision":"R12","id":ident,"original_source_actor":src["source_fixture_actor"],
            "unit":src["unit"],"floor":src["floor"],
            "original_fixture_xy_cm":src["source_emitter_location_cm"][:2],
            "aperture_underface_z_cm":ceiling[ident],
            "pointlight_paths":[src["main_source"]["actor_path"],src["dummy_source"]["actor_path"]],
            "actor_paths":row["aperture_actors"],
            "actor_labels":[ident.replace("TRIMLESS_R04_","TRIMLESS_R12_")+"_G%02d"%k for k in range(3)],
            "required_tag":"W1529.Trimless4in.R12.FourthFloor",
            "source_receipt":"fourth_floor_native_applied_readback_R12_R02.json",
        })
    if len(groups)!=120 or len(hold)!=13:
        raise RuntimeError("R16_EXPECTED_120_GROUPS_13_HOLDS")
    allpaths=[p for g in groups for p in g["actor_paths"]]
    if len(allpaths)!=360 or len(set(allpaths))!=360:
        raise RuntimeError("R16_EXPECTED_360_UNIQUE_APERTURE_ACTOR_PATHS")
    ids=[g["id"] for g in groups]
    if len(set(ids))!=120:
        raise RuntimeError("R16_DUPLICATE_ORIGINAL_FIXTURE_IDS")
    for group in groups:
        if any("L_Trimless4in_R04.L_Trimless4in_R04:PersistentLevel.StaticMeshActor_" not in p
               for p in group["actor_paths"]):
            raise RuntimeError("R16_ACTOR_IN_UNEXPECTED_UNREAL_LEVEL:"+group["id"])
    report={
        "schema":"W1529.R16.SourceLocked4inAxisRotationTargets.v1",
        "source_sha256_by_file":{p.name:d for p,d in SOURCES.items()},
        "source_world":"/Game/Wieland1529/L_Site_M4",
        "target_level":"/Game/Wieland1529/Lighting/L_Trimless4in_R04",
        "original_source_groups_R04":93,"original_source_groups_R12":27,
        "original_R12_HOLD_positions_preserved":hold,
        "aperture_actor_count":360,
        "material_asset_order":["Dark_deep_conical_baffle","Plaster_flush_transition_4in","Warm_diffuser"],
        "groups":groups,
        "no_light_edits_authorized":True,
    }
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"out":str(OUT),"sha256":digest(OUT),"R04":93,"R12":27,
                      "aperture_actors":360,"original_R12_HOLD":len(hold)},indent=2))


if __name__=="__main__":
    main()
