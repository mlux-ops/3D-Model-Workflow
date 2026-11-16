"""Offline Phase21 contact sheets from existing R14/R15 UE native-film footage.

Never accesses Unreal. Reads local repo-backed 23fps MP4s (rendered from
original 30fps native frame sequences). Original numbered frame reference
is approx because the 23fps video uses temporal resampling.

Writes ONLY into this folder. Rejects existing output files.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
VIDEO_DIR=ROOT / 'delivery/video_paths'
SOURCES={
    'NORTH_R14':VIDEO_DIR/'North_Triplex_R14_Basement_Laundry_Bath_Stair_Lighting_Corrected_23fps.mp4',
    'NORTH_R15':VIDEO_DIR/'North_Triplex_R15_Bounded_Camera_Diagnostic_Not_Accepted_23fps.mp4',
}
FIRST=[1450,1600,1750,1900,2050,2200,2350,2500,2650,2800,2950,3100,3230,3311,3350,3375]
SECOND=[3750,3840,3940,4030,4080,4960,5140,5380,5650,5900,6090,6190]


def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):
            h.update(b)
    return h.hexdigest()


def still(video,native_frame,dst):
    # Render source clock is 30fps; MP4 is a CFR23 export preserving duration.
    t=native_frame/30.0
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error',
         '-ss',str(round(t,4)),'-i',str(video),'-frames:v','1',
         '-vf','scale=640:360:flags=lanczos','-q:v','3','-y',str(dst)]
    result=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
    if result.returncode or not dst.is_file() or dst.stat().st_size < 600:
        raise RuntimeError(f'FFMPEG_FRAME_EXTRACT_HOLD {native_frame}: {result.stderr[-400:]}')
    with Image.open(dst) as check:
        if check.size != (640,360):
            raise RuntimeError(f'FFMPEG_FRAME_DIMENSIONS_HOLD {native_frame}: {check.size}')


def font(size):
    for p in (Path('C:/Windows/Fonts/arial.ttf'),Path('C:/Windows/Fonts/segoeui.ttf')):
        if p.exists():return ImageFont.truetype(str(p),size)
    return ImageFont.load_default()


def montage(video,label,section,frames,temporary):
    destination=HERE/f'{label}_{section}_SOURCE_VIDEO_CONTACT.jpg'
    if destination.exists():
        with Image.open(destination) as existing:
            if existing.size == (2560,104+((len(frames)+3)//4)*405):
                return str(destination.relative_to(HERE)),destination.stat().st_size
        raise RuntimeError('EXISTING_CONTACT_DIMENSIONS_MISMATCH_NO_OVERWRITE '+str(destination))
    cols=4
    cellw,cellh=640,405
    top=104
    rows=(len(frames)+cols-1)//cols
    result=Image.new('RGB',(cols*cellw, top+rows*cellh),(17,20,23))
    draw=ImageDraw.Draw(result)
    draw.text((20,14),f'PHASE21 | {label} | {section.replace("_"," ").upper()}',fill=(245,245,241),font=font(29))
    draw.text((20,61),'Local UE 23fps film export | sampled at original 30fps source times | preliminary design evidence',
              fill=(181,191,200),font=font(17))
    for j,frame in enumerate(frames):
        file=temporary/f'{label}_{section}_{frame:04d}.jpg'
        still(video,frame,file)
        with Image.open(file) as im:
            result.paste(im.convert('RGB'),((j%cols)*cellw,top+(j//cols)*cellh))
        x,y=(j%cols)*cellw,top+(j//cols)*cellh+365
        draw.text((x+10,y+8),f'approx native frame {frame:04d} | t={frame/30:.2f}s',font=font(17),fill=(241,240,236))
    result.save(destination,quality=88,optimize=True)
    return str(destination.relative_to(HERE)),destination.stat().st_size


def main():
    manifest=HERE/'LOCAL_VIDEO_SOURCE_CONTACT_MANIFEST.json'
    if manifest.exists():
        raise RuntimeError('EXISTING_SOURCE_MANIFEST_NO_OVERWRITE')
    source_data={}
    for name,video in SOURCES.items():
        if not video.is_file():
            raise RuntimeError('MISSING_LOCAL_SOURCE_FILM '+str(video))
        source_data[name]={
            'local_source':str(video.relative_to(ROOT)),
            'source_sha256':sha256(video),
            'bytes':video.stat().st_size,
            'accepted_film':False,
        }
    files=[]
    with tempfile.TemporaryDirectory(prefix='p21_',dir=str(HERE)) as td:
        for name,video in SOURCES.items():
            for section,frames in [('first_floor_living_kitchen',FIRST),('second_floor_surrounding',SECOND)]:
                path,size=montage(video,name,section,frames,Path(td))
                files.append({'file':path,'bytes':size,'source':name,'section':section,
                              'approx_native_30fps_frames':frames,
                              'source_time_seconds':[round(x/30.0,3) for x in frames]})
                print(path,size)
    data={'schema':'w1529.phase21.local_original_video_contact.v1',
          'video_source_fps':23,'native_source_fps':30,
          'original_file_identity_note':'CFR23 copy uses original render timeline; extracted frames are video-decoded stills, not exact native PNG frames',
          'source_routes_unmodified':True,'editor_calls':0,
          'sources':source_data,'output_contacts':files}
    manifest.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print('MANIFEST',manifest)


if __name__=='__main__':
    main()
