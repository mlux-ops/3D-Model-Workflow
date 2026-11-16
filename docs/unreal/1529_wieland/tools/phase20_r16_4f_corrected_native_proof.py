"""Prime only: native source camera 4F proof after R16 4-inch aperture axis fix.
Render original South R14 sequence frames [3300,3481) in new H: archive.
Do not alter source route, camera, original PNG, R14 film, actor geometry, or door state.
"""
import datetime,hashlib,json,os,time,shutil
from pathlib import Path
import unreal
import wieland_paths as wp
ROOT=Path(wp.DOCS)
OUT=ROOT/"review/phase20/prime_r07_native/R16_SOUTH4F_CORRECTED_NATIVE_SHORT_PROOF.json"
SOURCE=ROOT/"owner_review/paths/South Penthouse R14 Third Fourth Roof Focus Corrected.json"
EXPECTED_SHA="19058e66512a1bd11992ac7d85ff3075e34aa420bf65f3392d33f5961e50e85c"
SEQ="/Game/Wieland1529/Delivery/Paths/SEQ_Path_South_Penthouse_R14_Third_Fourth_Roof_Focus_Corrected_19058e66"
FOLDER=Path("H:/Wieland1529_Phase20_FrameArchive/South_R16_SourceR14_Ceiling4inCorrected_Frames3300_3480")
FIRST,LAST=3300,3481
STATE={}

def dump(obj):
    tmp=OUT.with_suffix(".new")
    tmp.write_text(json.dumps(obj,indent=2,default=str)+"\n",encoding="utf-8")
    os.replace(str(tmp),str(OUT))

def frame_ids(folder):
    ids=[]
    for file in folder.glob("frame.*.png"):
        s=file.stem.split(".")[-1]
        if s.isdecimal():ids.append(int(s))
    return sorted(ids)

def run():
    if OUT.exists() or FOLDER.exists():raise RuntimeError("Protected R16 native output exists")
    if wp.rendering() or wp.status().get("active") or STATE.get("active"):
        raise RuntimeError("Editor renderer already active")
    if shutil.disk_usage("H:/").free < 10*2**30:raise RuntimeError("H: below 10 GiB free")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest()!=EXPECTED_SHA:
        raise RuntimeError("Original South R14 source hash drift")
    p=wp.load(str(SOURCE))
    frames,summary=wp.plan(p)
    if len(frames)!=5215:raise RuntimeError("Expected original 5215-frame South route")
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    if w.get_path_name().split(".")[0]!="/Game/Wieland1529/L_Site_M4":
        raise RuntimeError("Wrong open editor world")
    seq=unreal.EditorAssetLibrary.load_asset(SEQ)
    if not isinstance(seq,unreal.LevelSequence) or int(seq.get_playback_end())!=5215:
        raise RuntimeError("South R14 original sequence missing or mismatched")
    report={"schema":"W1529.Phase20.R16.Native4FApertureProof.v1",
            "status":"STARTED","started_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "source_route_sha256":EXPECTED_SHA,"original_sequence":SEQ,
            "actual_frames_start_inclusive":FIRST,"actual_frames_end_exclusive":LAST,
            "native_frame_folder":str(FOLDER),
            "purpose":"Test 4-inch ceiling aperture correction in actual South R14 4F source camera",
            "source_route_xyz_timing_unchanged":True,
            "original_R14_frames_not_touched":True,"original_IES_and_pointlights_not_touched":True,
            "owner_release":False}
    dump(report)
    try:
        render=wp.start_render(p,seq,str(FOLDER),start_frame=FIRST,end_frame=LAST)
    except Exception as exc:
        report["status"]="FAILED_TO_START_HOLD";report["error"]=repr(exc);dump(report)
        raise
    STATE.update(active=True,render=render,started=time.time(),report=report)
    def tick(_dt):
        if not STATE.get("active"):return
        if wp.rendering() or time.time()-STATE["started"]<5:return
        rec=STATE["report"]
        try:
            saved=wp.end_render(STATE["render"])
            nums=frame_ids(FOLDER)
            if nums!=list(range(FIRST,LAST)):
                raise RuntimeError("Native 4F output incomplete "+str(len(nums)))
            rec["status"]="R16_NATIVE_4F_CLIP_COMPLETE_PENDING_VISUAL_REVIEW"
            rec["actual_pngs"]=len(nums)
            rec["settings_restored"]=saved
        except Exception as exc:
            rec["status"]="R16_NATIVE_4F_CLIP_FAILED_HOLD"
            rec["error"]=repr(exc)
            try:rec["settings_restored"]=wp.end_render(STATE["render"])
            except Exception as rescue:rec["settings_restore_error"]=repr(rescue)
        rec["finished_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
        dump(rec)
        STATE["active"]=False
        if STATE.get("tick_handle") is not None:
            unreal.unregister_slate_post_tick_callback(STATE["tick_handle"])
            STATE["tick_handle"]=None
        unreal.log("R16_NATIVE_4F_SOURCE_CLIP_FINISHED "+json.dumps({"status":rec["status"],"frames":rec.get("actual_pngs",0)}))
    STATE["tick_handle"]=unreal.register_slate_post_tick_callback(tick)
    report["status"]="RENDERING_R16_SOURCE_FOURTH_FLOOR";dump(report)
    return report

if __name__=="__main__":run()
