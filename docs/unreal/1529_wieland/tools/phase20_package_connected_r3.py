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

NAMES=("Basement First Second Smooth R01","Third Fourth Roof Smooth R01")
NAME="1529_Wieland_UE5.9_Delivery_2026-11-15_r3_Connected"

def files():
    out=[
      (DOCS+"/delivery/DELIVERY_NOTES_2026-11-15_r3.md","DELIVERY_NOTES.md"),
      (DOCS+"/owner_review/paths/RENDER_HOW.md","RENDER_HOW.md"),
      (P.D_ROOT+"/"+P.EARLIER+"/LICENCES.csv","LICENCES.csv"),
      (R2+"/landmarks.csv","skyline/landmarks_sheet_vs_model.csv"),
      (DOCS+"/delivery/OWNER_CONNECTED_23FPS_VIDEO_PLAYER.html","video_paths/PLAYER.html"),
      (DOCS+"/delivery/connected_routes_build_R01.json","video_paths/ROUTE_BUILD_RECEIPT.json"),
      (DOCS+"/delivery/connected_videos_23fps_status.json","video_paths/RENDER_STATUS.json"),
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
          (delivery,"video_paths/"+stem+".mp4"),
          (converted,"video_paths/"+stem+".json"),
          (source,"video_paths/native_receipts/"+stem+".json")
        ])
    return out

P.files=files

if __name__=="__main__":
    sys.exit(P.main([sys.argv[0],NAME]+sys.argv[1:]))
