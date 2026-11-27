"""Permanently label only the authorized 6 DIAG01 photographs and compare on one sheet."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
import json
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
TASK=ROOT.parents[1]
EVIDENCE=ROOT/'evidence/DIAG01'
RAW=ROOT/'renders/DIAG01/RAW_NOT_FOR_REVIEW'
OUT=ROOT/'renders/DIAG01/LABELED_NONRELEASE'
OUT.mkdir(parents=True,exist_ok=True)
EXPECTED={
 'EMERALD':('#3F4122','CURRENT FLAT / Tones Emerald'),
 'SAGE':('#657B6E','N3-R04-A FLAT / Cozy Sage'),
 'CAPRI':('#EAE5E2','N3-R04-B FLAT / Capri Oyster v2'),
}
VIEWS=['Bath-3-shower','Bath-3-vanity']
LABEL_1='NONRELEASE COLOR-MASS DIAGRAM — SOURCE-PHOTO COLOR ONLY'
LABEL_2='NO ACTUAL TILE FACES / GROUT / RELIEF / WET DETAIL; NOT COLOR CALIBRATED'
LABEL_3='1529 N. WIELAND · NORTH BATH 3 · SIX WET TRIANGLES ONLY'
LABEL_4='White Dove dry, Grey level floor, source shower pan, fixtures, stone and wood retained'
LABEL_5='WHOLE-ROOM WET/DRY INTEGRATION INCONCLUSIVE — NO VALIDATED COMMON ROOM VIEW'
FONT_PATHS=[
 Path('C:/Windows/Fonts/arial.ttf'),
 Path('C:/Windows/Fonts/seguisym.ttf'),
 Path('C:/Windows/Fonts/DejaVuSans.ttf'),
]

def font(size):
 for path in FONT_PATHS:
  if path.exists():return ImageFont.truetype(str(path),size)
 return ImageFont.load_default()

H=font(17); M=font(13); S=font(11)

def sha(path):
 h=sha256()
 with path.open('rb') as f:
  for buf in iter(lambda:f.read(2*1024*1024),b''):h.update(buf)
 return h.hexdigest()

def json_file(path):return json.loads(path.read_text(encoding='utf-8'))

def fresh(path):
 if path.exists():raise FileExistsError('Refuse overwrite: '+str(path))
 return path

def write_text(draw,xy,text,style,fill):
 draw.text(xy,text,font=style,fill=fill)

receipts=[]
all_outputs={}
for variant,(hexcolor,title) in EXPECTED.items():
 render=json_file(EVIDENCE/('DIAG01_'+variant+'_RENDER_RECEIPT.json'))
 native=json_file(EVIDENCE/('DIAG01_'+variant+'_READBACK.json'))
 assert render['status']=='TWO_RAW_RENDERED_IN_SEQUENTIAL_GPU_PROCESS_AWAITING_PERMANENT_LABELS'
 assert native['status']=='SAVED_DERIVATIVE_NATIVE_READBACK_CONSISTENT'
 assert render['model_sha_unchanged']==native['model_sha']
 assert render['source_sha_unchanged']=='76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d'
 assert len(render['views'])==2
 for view in VIEWS:
  item=next(v for v in render['views'] if v['view']==view)
  raw=Path(item['output'])
  assert RAW.resolve() in raw.resolve().parents,raw
  assert raw.name=='RAW_NOT_FOR_REVIEW_'+variant+'_'+view+'-v001.jpg'
  assert sha(raw)==item['sha256'],'Raw render byte/hash changed'
  with Image.open(raw) as im:
   assert im.size==(800,600),'Raw settings/image size mismatch'
   raw_image=im.convert('RGB')
  page=Image.new('RGB',(800,600),'#16191c')
  # Original complete camera image is preserved in its native aspect ratio;
  # only presentation scales it uniformly for an integral label/footer.
  resized=raw_image.resize((800,450),Image.Resampling.LANCZOS)
  page.paste(resized,(0,85))
  draw=ImageDraw.Draw(page)
  draw.rectangle((0,0,799,84),fill='#16191c')
  draw.rectangle((0,535,799,599),fill='#16191c')
  draw.rectangle((0,0,8,85),fill=hexcolor)
  write_text(draw,(15,7),LABEL_1,H,'#ffffff')
  write_text(draw,(15,29),LABEL_2,M,'#f3d9b3')
  write_text(draw,(15,49),title+'   |   CAMERA: '+view+'   |   '+hexcolor,M,'#e5e9ea')
  write_text(draw,(15,65),LABEL_3,S,'#d4dbdf')
  write_text(draw,(12,543),LABEL_4,S,'#edf0f1')
  write_text(draw,(12,560),LABEL_5,S,'#f3d9b3')
  write_text(draw,(12,578),'NONRELEASE  /  NO OWNER APPROVAL  /  ORIGINAL CAMERA + 32 FIXED CYCLES SAMPLES',S,'#edf0f1')
  path=fresh(OUT/('N3-DIAG01-'+variant+'-'+view+'-NONRELEASE-v001.png'))
  page.save(path,optimize=True)
  output={'variant':variant,'camera':view,'path':str(path),'sha256':sha(path),
          'bytes':path.stat().st_size,'dimensionsPx':[800,600],
          'raw_input_sha256':item['sha256'],'raw_source_dimensionsPx':[800,600],
          'render_camera_fill_sha256':item['cameraAndFillSha256'],
          'photo_srgb_hex':hexcolor,'full_source_camera_frame_preserved':True,
          'source_image_scale':'uniform 800x600 to 800x450 with 85px top/65px bottom label',
          'source_camera_light_world_unchanged':True,'label_permanently_embedded':True}
  receipts.append(output)
  all_outputs[(variant,view)]=page
  print('LABELED_DIAG01',variant,view,output['sha256'],flush=True)

# One comparison board, exact three columns and two original camera rows.
W=2400; top=106; row=600; gap=24; bottom=110
sheet=Image.new('RGB',(W,top+row*2+gap+bottom),'#f5f6f6')
d=ImageDraw.Draw(sheet)
dh=font(28);dm=font(17);ds=font(14)
write_text(d,(20,12),'1529 N. WIELAND  |  NORTH BATH 3  |  DIAG01 COLOR-MASS ONLY',dh,'#16191c')
write_text(d,(20,52),LABEL_1,dm,'#a12e20')
write_text(d,(20,75),LABEL_2,dm,'#a12e20')
for row,view in enumerate(VIEWS):
 y=top+row*(600+gap)
 for col,variant in enumerate(('EMERALD','SAGE','CAPRI')):
  sheet.paste(all_outputs[(variant,view)],(800*col,y))
assert sorted(all_outputs)==sorted((v,w) for v in EXPECTED for w in VIEWS)
footer=top+row*2+gap
write_text(d,(20,footer+14),'SAME SIX WET TRIANGLES · White Dove dry/wood/basin/stone/Grey floor/point-drain pan retained',dm,'#16191c')
write_text(d,(20,footer+42),LABEL_5,dm,'#a12e20')
write_text(d,(20,footer+69),'Photo-color medians only; no manufacturer face, gloss, wet detail, assembly, procurement or design acceptance.',ds,'#444a4e')
sheet_path=fresh(OUT/'N3-DIAG01-THREE-COLUMN-TWO-VIEW-NONRELEASE-COMPARISON-v001.png')
sheet.save(sheet_path,optimize=True)
sheet_receipt={'path':str(sheet_path),'sha256':sha(sheet_path),
               'bytes':sheet_path.stat().st_size,'sizePx':list(sheet.size),
               'columns':['EMERALD','SAGE','CAPRI'],'rows':VIEWS,
               'original_frame_aspect_preserved':True,'in_pixel_nonrelease_banner':True}
report={'status':'SIX_LABELED_COLOR_MASS_DIAGRAMS_AND_ONE_COMPARISON_SHEET_CREATED',
        'generated_utc':datetime.now(timezone.utc).isoformat(),
        'source_color_status':'UNCALIBRATED_PHOTO_MEDIANS_ONLY',
        'v2_capri_clean_rectangles':[[545,238,1015,555],[1315,845,1835,1105],[875,1390,1505,1615]],
        'all_six_cameras_frozen':True,'whole_room_integration':'INCONCLUSIVE',
        'images':receipts,'comparison':sheet_receipt}
receipt=fresh(EVIDENCE/'DIAG01_LABELED_IMAGES_AND_COMPARISON_RECEIPT.json')
receipt.write_text(json.dumps(report,indent=2),encoding='utf-8')
print('SIX_LABELED_IMAGES_DONE',str(receipt),flush=True)
