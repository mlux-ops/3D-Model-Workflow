"""Encode actual Unreal South R23 native 30fps frames to constant 23fps
without changing walking duration. Runs only after R29 completed receipt.
No Unreal editor connection. H.264 1080p BT.709 owner review (not r3 release).
"""
from pathlib import Path
import subprocess,os,json,hashlib,datetime,shutil
ROOT=Path(__file__).resolve().parents[3]
assert ROOT.name=='1529_wieland'
R29=Path(__file__).with_name('R29_SOUTH_R23_NATIVE_RENDER_FINISHED_RECEIPT.json')
OUT=Path(__file__).with_name('R30_SOUTH_R23_FURNISHED_23FPS_H264_ENCODE_RECEIPT.json')
MP4=ROOT/'delivery/video_paths/South_Penthouse_R23_Furnished_Third_Fourth_Roof_Smooth_23fps.mp4'
TMP=MP4.with_name(MP4.stem+'.encoding.tmp.mp4')
if OUT.exists() or MP4.exists() or TMP.exists():raise RuntimeError('R30 user deliverable/receipt exists, no overwrite')
if not R29.exists():raise RuntimeError('HOLD R29 native Unreal completion receipt missing')
source=json.loads(R29.read_text(encoding='utf-8'))
if source.get('status')!='PASS_SOUTH_R23_FULL_NATIVE_FRAMES_COMPLETE_SETTINGS_RESTORED':
 raise RuntimeError('HOLD native Unreal frames incomplete')
frames=Path(source['frame_directory'])
names=sorted(x.name for x in frames.glob('frame.*.png'))
if len(names)!=5215 or names[0]!='frame.0000.png' or names[-1]!='frame.5214.png':
 raise RuntimeError('HOLD frames missing')
ffmpeg=r'C:\Users\cowey\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe'
ffprobe=ffmpeg.replace('ffmpeg.exe','ffprobe.exe')
if not Path(ffmpeg).is_file() or not Path(ffprobe).is_file():raise RuntimeError('HOLD exact ffmpeg unavailable')
MP4.parent.mkdir(parents=True,exist_ok=True)
args=[ffmpeg,'-n','-hide_banner','-loglevel','warning',
 '-framerate','30','-start_number','0','-i',str(frames/'frame.%04d.png'),
 '-vf','fps=23:round=near,scale=in_range=full:out_range=tv,format=yuv420p',
 '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',
 '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
 '-movflags','+faststart','-fps_mode','cfr',str(TMP)]
subprocess.run(args,check=True,timeout=5400)
data=json.loads(subprocess.run([ffprobe,'-v','error','-select_streams','v:0','-show_entries','stream=codec_name,width,height,avg_frame_rate,r_frame_rate,nb_frames,duration','-show_entries','format=duration,format_name','-of','json',str(TMP)],capture_output=True,text=True,check=True,timeout=120).stdout)
stream=data['streams'][0]
duration=float(data['format']['duration'])
if not (stream['codec_name']=='h264' and stream['width']==1920 and stream['height']==1080 and stream['avg_frame_rate']=='23/1' and stream['r_frame_rate']=='23/1' and int(stream['nb_frames'])==3998 and abs(duration-5215/30)<1/23):
 raise RuntimeError('HOLD encoded file output codec/duration/fps or frame count unexpected: '+str(stream))
os.replace(TMP,MP4)
# Actual Unreal stills copied losslessly, not edited or simulated.
STILLS=ROOT/'delivery/native_stills/R23_South_Furnished'
if STILLS.exists():raise RuntimeError('HOLD R23 still folder already exists')
STILLS.mkdir(parents=True)
still_meta=[]
for num in (156,550,2320,3385,4490,5060):
 src=frames/('frame.%04d.png'%num)
 if not src.is_file():raise RuntimeError('HOLD native frame sample absent')
 dst=STILLS/('SOUTH_R23_NATIVE_FRAME_%04d.png'%num)
 shutil.copy2(src,dst)
 if hashlib.sha256(src.read_bytes()).hexdigest()!=hashlib.sha256(dst.read_bytes()).hexdigest():
  raise RuntimeError('HOLD native still SHA mismatch')
 still_meta.append({'frame':num,'file':str(dst),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
receipt={'schema':'phase20.r30.south_r23_actual_native_unreal_23fps_h264.v1',
 'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'PASS_UNREAL_SOURCE_FURNISHED_R23_1080P_CFR23_H264_REVIEW_ONLY',
 'video_path':str(MP4),'size_bytes':MP4.stat().st_size,
 'sha256':hashlib.sha256(MP4.read_bytes()).hexdigest(),
 'native_source_frames':len(names),'encoded_frames':int(stream['nb_frames']),
 'source_native_fps':30,'output_constant_fps':23,
 'output_resolution':[stream['width'],stream['height']],
 'output_codec':stream['codec_name'],'duration_s':duration,
 'source_duration_s':5215/30,'source_camera_sequence':'LS_P21_South_R23_3F_4F_Roof_Smooth',
 'unretouched_native_unreal_stills':still_meta,'final_release':'HOLD_UNTIL_OWNER_VISUAL_AND_BODY_ACCEPTANCE'}
OUT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R30_VIDEO_ENCODED '+json.dumps({'status':receipt['status'],'frames':receipt['encoded_frames'],'fps':23,'seconds':duration,'bytes':receipt['size_bytes'],'file':str(MP4)}))
