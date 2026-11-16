"""Actual camera-matched source R14 versus R16 geometry rendering (read-only).
Source R14 original and native R16 images are never modified.
"""
import json,datetime
from pathlib import Path
from PIL import Image,ImageDraw,ImageStat
ROOT=Path(__file__).resolve().parent.parent
ORIG=Path("H:/Wieland1529_Phase20_FrameArchive/South_Penthouse_R14_Third_Fourth_Roof_Focus_Corrected_19058e66")
NEW=Path("H:/Wieland1529_Phase20_FrameArchive/South_R16_SourceR14_Ceiling4inCorrected_Frames3300_3480")
OUT=ROOT/"review/phase20/prime_r07_native"
FRAMES=(3320,3362,3400,3466)
PIC=OUT/"R16_SOUTH_4F_SOURCE_R14_VS_R16_ACTUAL_NATIVE_CONTACT.jpg"
REC=OUT/"R16_SOUTH_4F_SOURCE_R14_VS_R16_ACTUAL_NATIVE_CONTACT.json"
W,H=576,324
def image_sample(path):
    with Image.open(path) as im:
        if im.size!=(1920,1080):raise RuntimeError("Unexpected camera source resolution")
        resized=im.convert("RGB").resize((W,H),Image.Resampling.LANCZOS)
        luma=round(ImageStat.Stat(im.convert("L").resize((128,72),Image.Resampling.BILINEAR)).mean[0],2)
    return resized,luma
def main():
    if PIC.exists() or REC.exists():raise RuntimeError("Protected R16 comparison already exists")
    receipt=OUT/"R16_SOUTH4F_CORRECTED_NATIVE_SHORT_PROOF.json"
    status=json.loads(receipt.read_text(encoding="utf8"))
    if status.get("status")!="R16_NATIVE_4F_CLIP_COMPLETE_PENDING_VISUAL_REVIEW" or status.get("actual_pngs")!=181:
        raise RuntimeError("Native Unreal full bounded proof not completed")
    canvas=Image.new("RGB",(2*W,4*(H+25)),(13,17,22))
    draw=ImageDraw.Draw(canvas)
    records=[]
    for i,n in enumerate(FRAMES):
        before,b_luma=image_sample(ORIG/("frame.%04d.png"%n))
        after,a_luma=image_sample(NEW/("frame.%04d.png"%n))
        y=i*(H+25)
        canvas.paste(before,(0,y+25))
        canvas.paste(after,(W,y+25))
        draw.text((8,y+5),f"R14 ORIGINAL FRAME {n}, luma {b_luma}",fill=(235,238,242))
        draw.text((W+8,y+5),f"R16 4in ORIENTATION FIX {n}, luma {a_luma}",fill=(235,238,242))
        records.append({"frame":n,"r14_luma":b_luma,"r16_luma":a_luma,"both_actual_native":True})
    canvas.save(PIC,quality=94)
    REC.write_text(json.dumps({"schema":"W1529.Phase20.R16.SourceCameraActual4FContact",
        "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status":"ACTUAL_NATIVE_CONTACT_PENDING_ROOMWIDE_ACCEPTANCE",
        "unchanged_original_R14_frames":True,
        "original_R14_archive":str(ORIG),"R16_source_camera_archive":str(NEW),
        "sample_frames":records,"contact_image":str(PIC),
        "owner_film_release_approved":False},indent=2),encoding="utf8")
    print(json.dumps({"comparison":str(PIC),"frames":len(FRAMES)}))
if __name__=="__main__":main()
