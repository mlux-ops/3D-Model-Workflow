"""r3 delivery variant for the owner's revised two continuous 23-fps tours.

Preserves the original seven-route r3 builder and historical original videos.
Release is blocked until *both* connected routes have native 30fps master
and source-verified 23fps MP4, with the intended roof tree hidden.
"""
import glob
import hashlib
import json
import os
import sys

HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
import phase19_package_r3 as previous
from phase19_package_r3 import P, DOCS, R2, MEDIA, sha256_file, assert_mp4
from wieland_paths import safe_name

NAMES=("R05 North Triplex Basement First Second Bathroom Focus",
       "Third Fourth Roof Smooth R06 Bathroom Focus")
NAME="1529_Wieland_UE5.9_Delivery_2026-11-15_r3_Connected"

def require_stair_acceptance():
    """A route's walk-only collision check cannot certify the stair sequences."""
    receipt=DOCS+"/delivery/connected_stair_acceptance.json"
    if not os.path.isfile(receipt):
        raise RuntimeError("Missing explicit four-stair visual acceptance receipt; no connected r3 release")
    with open(receipt,encoding="utf-8") as stream:
        accepted=json.load(stream)
    expected={"Basement to First","First to Second","Third to Fourth","Fourth to Roof"}
    if accepted.get("accepted") is not True:
        raise RuntimeError("Four-stair visual review is not accepted; connected r3 remains HOLD")
    records=accepted.get("transitions",[])
    if {x.get("transition") for x in records}!=expected or len(records)!=4:
        raise RuntimeError("Require four individually recorded stair transitions")
    if any(x.get("accepted") is not True or not x.get("evidence") for x in records):
        raise RuntimeError("A stair transition lacks acceptance or rendered-frame evidence")
    selected=accepted.get("route_sha256",{})
    for name in NAMES:
        source=DOCS+"/owner_review/paths/"+name+".json"
        if selected.get(name)!=sha256_file(source):
            raise RuntimeError("Visual acceptance has different route SHA-256: "+name)
    return receipt

def files():
    stair_receipt=require_stair_acceptance()
    out=[
      (stair_receipt,"video_paths/STAIR_ACCEPTANCE.json"),
      (DOCS+"/delivery/DELIVERY_NOTES_2026-11-15_r3_CONNECTED.md","DELIVERY_NOTES.md"),
      (DOCS+"/owner_review/paths/RENDER_HOW.md","RENDER_HOW.md"),
      (P.D_ROOT+"/"+P.EARLIER+"/LICENCES.csv","LICENCES.csv"),
      (R2+"/landmarks.csv","skyline/landmarks_sheet_vs_model.csv"),
      (DOCS+"/delivery/OWNER_FINAL_R05_R06_23FPS_VIDEO_PLAYER.html","PLAYER.html"),
      (DOCS+"/delivery/final_R05_R06_23fps_status.json","video_paths/RENDER_STATUS.json"),
      (DOCS+"/review/phase20/atlas_integration/wells_north/lighting_r04/trimless_4in_layout_R04.json","scene/trimless_4in_layout.json"),
      (DOCS+"/review/phase20/atlas_integration/wells_north/lighting_r04/trimless_4in_apply_batch_007.json","scene/trimless_4in_apply_receipt.json"),
      (DOCS+"/review/phase20/atlas_integration/evidence_qa/basement_paths_r04/R04_Basement_Unit_Routes_Manifest.json","scene/basement_mirror_provenance.json"),
    ]
    for view in P.VIEWS:
        out.append((MEDIA+"/stills/%s_realtime.0000.png"%view,"stills/%s_realtime.png"%view))
        out.append((MEDIA+"/stills/compare_%s_realtime.jpg"%view,"comparison/r2_vs_r3_%s.jpg"%view))
    out.append((MEDIA+"/stills/D1_pathtraced.0000.png","stills/D1_pathtraced.png"))
    out.append((MEDIA+"/stills/compare_D1_pathtraced.jpg","comparison/r2_vs_r3_D1_pathtraced.jpg"))
    for deck in ("D1S","D1"):
        out.append((MEDIA+"/panorama/%s_panorama_sheet_r2.png"%deck,"skyline/%s_skyline_27_landmarks.png"%deck))
        out.append((MEDIA+"/panorama/%s_panorama_sheet_r2_labels.json"%deck,"skyline/%s_skyline_labels.json"%deck))
        out.append((MEDIA+"/panorama/%s_landmark_crops_r2.png"%deck,"skyline/%s_landmark_closeups.png"%deck))
        out.append((MEDIA+"/panorama/compare_%s_r1_r2.jpg"%deck,"comparison/skyline_r2_vs_r3_%s.jpg"%deck))

    tree_receipt=DOCS+"/delivery/connected_tree_removal_R01.json"
    if not os.path.isfile(tree_receipt):
        raise RuntimeError("Missing native tree-removal save receipt")
    out.append((tree_receipt,"scene/roof_tree_removed.json"))
    for name in NAMES:
        stem=safe_name(name)
        base=DOCS+"/delivery/video_paths/"+stem
        path=DOCS+"/owner_review/paths/"+name+".json"
        native=base+".mp4"
        source=base+".json"
        delivery=base+"_23fps.mp4"
        converted=base+"_23fps.json"
        if not all(os.path.isfile(x) for x in (path,native,source,delivery,converted)):
            raise RuntimeError("Connected tour has not finished: "+name)
        with open(source,encoding="utf-8") as stream:orig=json.load(stream)
        with open(converted,encoding="utf-8") as stream:conv=json.load(stream)
        digest=sha256_file(path)
        count=orig.get("frames")
        if (orig.get("name")!=name or orig.get("path_sha256")!=digest
            or orig.get("planned_frames")!=count or orig.get("frames_rendered")!=count
            or orig.get("fps")!=30 or orig.get("resolution")!=[1920,1080]):
            raise RuntimeError("Native connected render receipt/route identity mismatch: "+name)
        assert_mp4(native,count,30)
        if (conv.get("name")!=name or conv.get("source_path_sha256")!=digest
            or conv.get("source_sha256")!=sha256_file(native)
            or conv.get("sha256")!=sha256_file(delivery)
            or conv.get("fps")!=23 or conv.get("resolution")!=[1920,1080]
            or conv.get("source_frames")!=count
            or abs(conv.get("duration_seconds",0)-count/30)>1/23+0.002):
            raise RuntimeError("Connected 23fps delivery checksum or duration mismatch: "+name)
        assert_mp4(delivery,conv["frames"],23)
        out.extend([
          (path,"video_paths/sources/"+stem+".json"),
          (native,"video_paths/native_30fps/"+stem+".mp4"),
          (delivery,"video_paths/"+stem+"_23fps.mp4"),
          (converted,"video_paths/"+stem+"_23fps.json"),
          (source,"video_paths/native_receipts/"+stem+".json")
        ])
    return out

P.files=files
# Never mark r2 superseded on a mounted sync drive before the connected
# package's actual Google Drive files have been verified independently.
P.superseded_note=lambda folder,name: "pending remote Google Drive verification; earlier r2 retained"

if __name__=="__main__":
    sys.exit(P.main([sys.argv[0],NAME]+sys.argv[1:]))
