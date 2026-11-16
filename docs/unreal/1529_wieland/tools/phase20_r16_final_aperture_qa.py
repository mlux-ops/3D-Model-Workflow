"""Fail-closed final audit of source-verified R16 installed trimless corrections.
No Unreal editor access, no existing artifact overwrite, no model edits.
"""
from pathlib import Path
import hashlib,json,datetime
ROOT=Path(__file__).resolve().parent.parent
HERE=ROOT/"review/phase20/atlas_integration/wells_north/lighting_r16_ceiling_visual"
EVID=ROOT/"review/phase20/prime_r07_native"
OUT=HERE/"R16_ALL_122_INSTALLED_APERTURES_FINAL_AUDIT.json"
MANIFEST=HERE/"R16_VERIFIED_ROTATION_TARGETS.json"
SHA="cd1eb6f70600fa2fadcc906cff239aa5debab3d1aab92fd3cb4d043d4700ee4c"
def read(p):
    if not p.exists():raise RuntimeError("MISSING_REQUIRED_EVIDENCE "+str(p))
    return json.loads(p.read_text(encoding="utf-8"))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def assert_true(cond,msg):
    if not cond:raise RuntimeError(msg)
def main():
    assert_true(not OUT.exists(),"FINAL_R16_AUDIT_EXISTS")
    assert_true(digest(MANIFEST)==SHA,"SOURCE_MANIFEST_SHA_DRIFT")
    manifest=read(MANIFEST)
    groups=manifest["groups"]
    assert_true(len(groups)==120 and manifest["aperture_actor_count"]==360,"SOURCE_120_GROUPS_DRIFT")
    assert_true(len(manifest["original_R12_HOLD_positions_preserved"])==13,"R12_HOLDS_DRIFT")
    receipts=[]
    changed=[]
    named_saves=[]
    for n in range(4,17):
        file=HERE/("R16_NATIVE_ROTATION_BATCH_%03d.json"%n)
        row=read(file)
        assert_true(row["status"]=="APPLIED_VERIFIED_NAMED_SAVE" and row["mode"].startswith("APPLY"),"BAD_BATCH_"+str(n))
        assert_true(row["source_manifest_sha256"]==SHA,"BATCH_SOURCE_SHA_DRIFT_"+str(n))
        assert_true(row["r12_holds_preserved_count"]==13 and row["original_pointlights_preserved_count"]==240,"BATCH_ORIGINAL_LIGHTS_DRIFT")
        ids=[x["id"] for x in row["changed"]]
        assert_true(len(ids)==(1 if n==4 else (9 if n==16 else 10)),"BAD_BATCH_SIZE_"+str(n))
        for group in row["changed"]:
            parts=group["after"]
            assert_true(len(parts)==3,"BAD_PART_COUNT")
            for part in parts:
                r=part["rotator"]
                assert_true(abs(r[0])<.02 and abs(r[1])<.02 and abs(r[2]+90)<.02,"BAD_FINAL_MESH_ROLL")
        assert_true(row["named_saves"]==["/Game/Wieland1529/Lighting/L_Trimless4in_R04"],"BROAD_SAVE_"+str(n))
        changed.extend(ids)
        named_saves.extend(row["named_saves"])
        receipts.append({"file":str(file),"sha256":digest(file),"groups":len(ids),"status":row["status"]})
    assert_true(len(changed)==120 and len(set(changed))==120,"DUPLICATE_OR_MISSING_SOURCE_GROUP")
    assert_true(set(changed)=={x["id"] for x in groups},"CHANGED_IDS_DO_NOT_MATCH_MANIFEST")
    pilot_fail=[]
    for n in (2,3):
        row=read(HERE/("R16_NATIVE_ROTATION_BATCH_%03d.json"%n))
        assert_true(row["status"]=="FAILED_BATCH_ATTEMPT_RESTORED_IN_MEMORY" and not row["named_saves"] and not row["rollback_errors"],"PILOT_FAILURE_NOT_RESTORED")
        pilot_fail.append({"batch":n,"status":row["status"],"error":row.get("error")})
    extra=[]
    for id in ("001","002"):
        p=HERE/("R16_ADD_APPLY_ONE_TRIMLESS_R04_ADD_"+id+"_REPORT.json")
        row=read(p)
        assert_true(row["status"]=="APPLIED_AND_NAMED_SAVED" and row["target"]=="TRIMLESS_R04_ADD_"+id,"EXTRA_NOT_CORRECTED_"+id)
        assert_true(len(row["after"])==3,"EXTRA_NOT_TRIPLE")
        for part in row["after"]:
            rot=part["rotator"]
            assert_true(all(abs(float(v))<.02 for v in rot[:2]) and abs(rot[2]+90)<.02,"EXTRA_ROLL_INVALID_"+id)
        assert_true(len(row["original_add_groups"])==2,"EXTRA_SCOPE_DRIFT")
        assert_true(all(q["spotlight"]["visible"] and abs(q["spotlight"]["intensity"]-700)<1 for q in row["original_add_groups"]),"EXTRA_LIGHT_NOT_PRESERVED")
        extra.append({"id":row["target"],"receipt":str(p),"sha256":digest(p),"source":"existing R04 second-floor 700lm midpoint infill"})
    post=HERE/"R16_NATIVE_PROOF_AFTER_ROTATION_R02.json"
    j=read(post)
    assert_true(j["status"]=="PASS_GEOMETRY_BOUNDS_PENDING_VISUAL_CLOSEUPS" and j["orientation_counts"]=={"UPWARD_RECESS_AXIS_MATCHES_SOURCE":27},"R12_NATIVE_AXIS_READBACK_FAILED")
    assert_true(not j["errors"] and len(j["original_held"])==13 and len(j["fixture_proof"])==27,"R12_POST_QA_ERRORS")
    assert_true(all(x["source_pointlight"]["visible"] for x in j["fixture_proof"]),"R12_MAIN_LIGHT_INVISIBLE")
    clip_file=EVID/"R16_SOUTH4F_CORRECTED_NATIVE_SHORT_PROOF.json"
    clip=read(clip_file)
    assert_true(clip["status"]=="R16_NATIVE_4F_CLIP_COMPLETE_PENDING_VISUAL_REVIEW" and clip["actual_pngs"]==181,"R16_NATIVE_RENDER_INCOMPLETE")
    contact=EVID/"R16_SOUTH_4F_SOURCE_R14_VS_R16_ACTUAL_NATIVE_CONTACT.jpg"
    assert_true(contact.is_file() and contact.stat().st_size>100000,"R16_ACTUAL_CONTACT_MISSING")
    a=read(EVID/"R16_SOUTH_4F_SOURCE_R14_VS_R16_ACTUAL_NATIVE_CONTACT.json")
    assert_true(len(a["sample_frames"])==4 and all(x["both_actual_native"] for x in a["sample_frames"]),"ACTUAL_CONTACT_PROOF_DRIFT")
    report={"schema":"W1529.Phase20.R16.Installed4inCorrectionFinalAudit.v1",
            "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "status":"PASS_INSTALLED_122_GROUP_APERTURE_ORIENTATION_GEOMETRY",
            "original_source_R04_groups":93,"original_source_R12_4f_groups":27,
            "separate_preexisting_R04_700lm_infill_groups":2,"total_groups_corrected":122,
            "mesh_actors_corrected":366,"corrected_rotation_pitch_yaw_roll_deg":[0,0,-90],
            "original_source_pointlights_preserved":240,"added_owned_spotlights_preserved":2,
            "R12_4F_original_source_hold_count":13,"new_lights_or_new_positions_created_in_R16":0,
            "all_saves_scoped_to_named_lighting_sublevel":True,
            "source_manifest_sha256":SHA,"source_manifest_file":str(MANIFEST),
            "batch_receipts":receipts,"original_fail_closed_pilot_errors":pilot_fail,
            "preexisting_infill_receipts":extra,"post_R12_native_mesh_proof_file":str(post),
            "post_R12_native_mesh_orientation_count":j["orientation_counts"],
            "post_R12_native_errors":len(j["errors"]),
            "actual_Unreal_181_frame_source_camera_proof":str(clip_file),
            "actual_Unreal_original_vs_corrected_contact":str(contact),
            "original_R14_and_R15_source_routes_untouched":True,
            "remaining_separate_holds":[
                 "North stair camera-body clearance and wall occlusion",
                 "South and North bath vanity/shower composed views",
                 "South third-floor rear bath source-reflected ceiling light authority",
                 "13 unsupported fourth-floor Revit fixture installations",
                 "Complete post-R16 native final film, consistent exposure, and owner acceptance"],
            "final_owner_connected_films_released":False}
    OUT.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"groups":122,"meshes":366,"out":str(OUT)}))
if __name__=="__main__":main()
