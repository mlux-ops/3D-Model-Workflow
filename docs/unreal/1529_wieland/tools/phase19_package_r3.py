"""Delivery revision r3 (2026-11-15): the owner's walking-path videos, the Phase 20 round-2 stills and panoramas,
and updated notes, on D: and on Google Drive, checked by size and SHA-256; r2 marked superseded in both places.

Usage: python -B phase19_package_r3.py [--dry-run]

Uses tools/phase19_package.py (copy, manifest, Drive read-back, no overwrite, no deletion) with this revision's
file list and superseded note.
"""
import glob
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import phase19_package as P  # noqa: E402
from wieland_paths import FFMPEG, safe_name

NAME = "1529_Wieland_UE5.9_Delivery_2026-11-15_r3"
P.EARLIER = "1529_Wieland_UE5.9_Delivery_2026-11-14_r2"
DOCS = P.DOCS
R2 = DOCS + "/review/phase20/round2"
MEDIA = DOCS + "/review/phase20/final_extension"

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as source:
        for chunk in iter(lambda:source.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def current_request():
    # The renderer archives the request after all requested videos finish.
    live = DOCS + '/owner_review/paths/RENDER_REQUEST'
    archived = sorted(glob.glob(DOCS + '/owner_review/paths/RENDER_REQUEST.done_*'))
    candidates = [live] if os.path.isfile(live) else archived[-1:]
    if len(candidates) != 1:
        raise RuntimeError('Require exactly one current or latest archived owner render request')
    with open(candidates[0], encoding='utf-8') as stream:
        return json.load(stream)


def assert_mp4(video, planned_frames, fps=30):
    # Decoder-backed frame count, independent of the renderer's JSON sidecar.
    probe = subprocess.run([FFMPEG + 'ffprobe.exe', '-v', 'error',
        '-count_frames', '-select_streams', 'v:0',
        '-show_entries', 'stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration',
        '-of', 'json', video], capture_output=True, text=True, check=True, timeout=600)
    streams = json.loads(probe.stdout).get('streams', [])
    if len(streams) != 1:
        raise RuntimeError('MP4 has no unique video stream: ' + video)
    s = streams[0]
    if (s.get('codec_name') != 'h264' or s.get('width') != 1920
        or s.get('height') != 1080 or s.get('avg_frame_rate') != '%s/1' % fps
        or int(s.get('nb_read_frames', -1)) != planned_frames
        or abs(float(s.get('duration', 0.0)) - planned_frames / fps) > 0.1):
        raise RuntimeError('MP4 decoded video format/frame mismatch: ' + video)


def files():
    out = [(DOCS + "/delivery/DELIVERY_NOTES_2026-11-15_r3.md", "DELIVERY_NOTES.md"),
           (DOCS + "/owner_review/paths/RENDER_HOW.md", "RENDER_HOW.md"),
           (P.D_ROOT + "/" + P.EARLIER + "/LICENCES.csv", "LICENCES.csv"),
           (R2 + "/landmarks.csv", "skyline/landmarks_sheet_vs_model.csv")]
    for v in P.VIEWS:
        out.append((MEDIA + "/stills/%s_realtime.0000.png" % v, "stills/%s_realtime.png" % v))
        out.append((MEDIA + "/stills/compare_%s_realtime.jpg" % v, "comparison/r2_vs_r3_%s.jpg" % v))
    out.append((MEDIA + "/stills/D1_pathtraced.0000.png", "stills/D1_pathtraced.png"))
    out.append((MEDIA + "/stills/compare_D1_pathtraced.jpg", "comparison/r2_vs_r3_D1_pathtraced.jpg"))
    for deck in ("D1S", "D1"):
        out.append((MEDIA + "/panorama/%s_panorama_sheet_r2.png" % deck, "skyline/%s_skyline_27_landmarks.png" % deck))
        out.append((MEDIA + "/panorama/%s_panorama_sheet_r2_labels.json" % deck, "skyline/%s_skyline_labels.json" % deck))
        out.append((MEDIA + "/panorama/%s_landmark_crops_r2.png" % deck, "skyline/%s_landmark_closeups.png" % deck))
        out.append((MEDIA + "/panorama/compare_%s_r1_r2.jpg" % deck, "comparison/skyline_r2_vs_r3_%s.jpg" % deck))
    result_file=DOCS+'/delivery/owner_videos_result.json'
    if not os.path.isfile(result_file):
        raise RuntimeError('Owner videos are not completed: missing '+result_file)
    with open(result_file,encoding='utf-8') as stream:results=json.load(stream)
    request = current_request()
    expected = request['names']
    if results.get('requested_at') != request.get('requested_at'):
        raise RuntimeError('Owner render results do not match request timestamp')
    if len(expected)!=7 or len(set(expected))!=7:
        raise RuntimeError('Owner render request does not have exactly seven unique paths')
    if results.get('requested_names')!=expected:
        raise RuntimeError('Video render results do not match owner request names/order')
    rows=results.get('results',[])
    if len(rows)!=7 or sorted(x.get('name','') for x in rows)!=sorted(expected):
        raise RuntimeError('r3 requires exactly one successful render result for each of seven requested paths')
    if any(row.get('refused') or row.get('error') or row.get('failed') for row in rows):
        raise RuntimeError('r3 cannot include refused, failed or incomplete owner path')
    delivery_manifest=DOCS+'/delivery/owner_videos_23fps_manifest.json'
    if not os.path.isfile(delivery_manifest):
        raise RuntimeError('Owner requested 23fps final videos: conversion manifest is missing')
    with open(delivery_manifest,encoding='utf-8') as stream:converted_manifest=json.load(stream)
    if converted_manifest.get('target_fps')!=23 or converted_manifest.get('resolution')!=[1920,1080]:
        raise RuntimeError('Delivery manifest does not specify 1080p constant 23fps')
    if converted_manifest.get('pending'):
        raise RuntimeError('r3 cannot ship until all seven 23fps videos have been converted')
    output_by_name={x['name']:x for x in converted_manifest.get('completed',[])}
    if len(output_by_name)!=7 or set(output_by_name)!=set(expected):
        raise RuntimeError('Converted 23fps deliveries do not contain exact seven owner paths')
    out.append((result_file,'video_paths/RENDER_RESULTS.json'))
    out.append((delivery_manifest,'video_paths/23FPS_DELIVERY_MANIFEST.json'))
    for result in rows:
        name=result['name']
        if name not in results['requested_names'] or name.startswith('_test_'):raise RuntimeError('Unexpected video '+name)
        filename=safe_name(name)
        sidecar=DOCS+'/delivery/video_paths/'+filename+'.json'
        video=DOCS+'/delivery/video_paths/'+filename+'.mp4'
        # Owner JSON uses its literal name with spaces; MP4 output is sanitized.
        path=DOCS+'/owner_review/paths/'+name+'.json'
        if not (os.path.isfile(sidecar) and os.path.isfile(video) and os.path.getsize(video)>0 and os.path.isfile(path)):
            raise RuntimeError('Missing owner video, metadata or saved path: '+name)
        with open(sidecar,encoding='utf-8') as stream:meta=json.load(stream)
        with open(path,'rb') as saved_path: digest=hashlib.sha256(saved_path.read()).hexdigest()
        if meta.get('name')!=name or meta.get('path_sha256')!=digest:
            raise RuntimeError('Video path checksum/identity mismatch: '+name)
        frame_count=meta.get('planned_frames')
        if not isinstance(frame_count,int) or frame_count<1 or any(meta.get(k)!=frame_count for k in ('frames','frames_rendered')):
            raise RuntimeError('Video frame count/plan mismatch: '+name)
        if meta.get('fps')!=30 or meta.get('resolution')!=[1920,1080]:
            raise RuntimeError('Video not at owner delivery format 1080p/30fps: '+name)
        if any(result.get(k) != meta.get(k) for k in ('name', 'frames', 'planned_frames', 'frames_rendered', 'path_sha256')):
            raise RuntimeError('Aggregated video outcome disagrees with sidecar: '+name)
        assert_mp4(video, frame_count)
        video_23=DOCS+'/delivery/video_paths/'+filename+'_23fps.mp4'
        sidecar_23=DOCS+'/delivery/video_paths/'+filename+'_23fps.json'
        if not (os.path.isfile(video_23) and os.path.isfile(sidecar_23)):
            raise RuntimeError('Final 23fps owner video/metadata missing: '+name)
        with open(sidecar_23,encoding='utf-8') as stream:converted=json.load(stream)
        if (converted.get('name')!=name or converted.get('fps')!=23
            or converted.get('resolution')!=[1920,1080]
            or converted.get('source_fps')!=30
            or converted.get('source_frames')!=frame_count
            or converted.get('source_path_sha256')!=digest
            or converted.get('source_sha256')!=sha256_file(video)
            or converted.get('sha256')!=sha256_file(video_23)
            or converted!=output_by_name[name]):
            raise RuntimeError('23fps delivery provenance or checksum mismatch: '+name)
        assert_mp4(video_23, converted['frames'], 23)
        if abs(converted['duration_seconds']-frame_count/30.0)>1/23+0.002:
            raise RuntimeError('23fps delivery changed walking-path duration: '+name)
        out.append((video_23,'video_paths/'+filename+'.mp4'))
        out.append((sidecar_23,'video_paths/'+filename+'.json'))
        out.append((sidecar,'video_paths/native_30fps_receipts/'+filename+'.json'))
    return out


def superseded_note(folder, name):
    receipt=DOCS+'/delivery/r3_drive_verified.json'
    if not os.path.exists(receipt):return 'pending cloud metadata verification'
    with open(receipt,encoding='utf-8') as stream:verified=json.load(stream)
    if verified.get('package')!=name or verified.get('verified') is not True:return 'pending cloud metadata verification'
    path = folder + "/SUPERSEDED.md"
    if os.path.exists(path):
        return "kept"
    text = ("# Superseded\n\nThis package (%s) is superseded by **%s** (same folder level), made on 2026-11-15.\n\n"
            "What the newer revision replaces: the stills of every station and design view and the skyline sheets (Phase 20 "
            "round 2: all 27 landmarks of the owner's sightline sheet present and labelled, nine of them added, the John "
            "Hancock Center rebuilt with its taper and cross-bracing, landmark materials from photographs), and it adds the "
            "owner's seven walking-path videos.\n\nWhat stays valid here: the test video and its record, and the notes on "
            "the path tool. The packaged build and the 60-second animation stay in the 2026-11-14 package and show the "
            "earlier surroundings.\n\nNothing in this folder was changed or deleted; only this note was added.\n" % (P.EARLIER, name))
    with open(path, "w", encoding="utf-8", newline="\n") as h:
        h.write(text)
    return "written"


P.files = files
P.superseded_note = superseded_note

if __name__ == "__main__":
    sys.exit(P.main([sys.argv[0], NAME] + sys.argv[1:]))
