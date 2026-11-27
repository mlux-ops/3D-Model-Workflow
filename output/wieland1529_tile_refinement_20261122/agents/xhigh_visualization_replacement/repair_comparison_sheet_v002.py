"""Versioned presentation-only correction: preserve six validated panels verbatim."""
from pathlib import Path
from hashlib import sha256
import json
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
EVIDENCE=ROOT/'evidence/DIAG01'
OUT=ROOT/'renders/DIAG01/LABELED_NONRELEASE'
previous=json.loads((EVIDENCE/'DIAG01_LABELED_IMAGES_AND_COMPARISON_RECEIPT.json').read_text(encoding='utf-8'))
assert len(previous['images'])==6

def sha(path):
 h=sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(2*1024*1024),b''):h.update(b)
 return h.hexdigest()

def f(size):
 for name in ('arial.ttf','segoeui.ttf'):
  path=Path('C:/Windows/Fonts')/name
  if path.exists():return ImageFont.truetype(str(path),size)
 return ImageFont.load_default()

variants=('EMERALD','SAGE','CAPRI')
views=('Bath-3-shower','Bath-3-vanity')
panel={(x['variant'],x['camera']):x for x in previous['images']}
assert len(panel)==6
width=2400
header=112
rowheight=600
gap=20
footerheight=120
height=header+rowheight*2+gap+footerheight
sheet=Image.new('RGB',(width,height),'#f4f5f6')
d=ImageDraw.Draw(sheet)
d.text((20,10),'1529 N. WIELAND  |  NORTH BATH 3  |  DIAG01 COLOR-MASS ONLY',font=f(27),fill='#15191c')
d.text((20,52),'NONRELEASE COLOR-MASS DIAGRAM — SOURCE-PHOTO COLOR ONLY',font=f(18),fill='#a12e20')
d.text((20,79),'NO ACTUAL TILE FACES / GROUT / RELIEF / WET DETAIL; NOT COLOR CALIBRATED',font=f(16),fill='#a12e20')
for ridx,view in enumerate(views):
 y=header+ridx*(rowheight+gap)
 for cidx,variant in enumerate(variants):
  meta=panel[(variant,view)]
  path=Path(meta['path'])
  assert sha(path)==meta['sha256'],'Labeled panel changed since its first receipt'
  with Image.open(path) as image:
   assert image.size==(800,600)
   sheet.paste(image.convert('RGB'),(800*cidx,y))
footery=header+rowheight*2+gap
assert footery==1332
d.text((20,footery+13),'SAME SIX WET TRIANGLES · White Dove dry / wood / basin / stone / Grey floor / point-drain pan retained',font=f(18),fill='#16191c')
d.text((20,footery+45),'WHOLE-ROOM WET/DRY INTEGRATION INCONCLUSIVE — NO VALIDATED COMMON ROOM VIEW',font=f(18),fill='#a12e20')
d.text((20,footery+77),'Photo-color medians only. No manufacturer faces, gloss, wet assembly, procurement or design acceptance.',font=f(16),fill='#40474b')
path=OUT/'N3-DIAG01-THREE-COLUMN-TWO-VIEW-NONRELEASE-COMPARISON-v002.png'
if path.exists():raise FileExistsError('Refusing overwrite: '+str(path))
sheet.save(path,optimize=True)
result={'status':'CORRECTED_COMPARISON_SHEET_PRESENTATION_ONLY','supersedes_v001_layout_without_overwriting':previous['comparison'],
        'six_panel_sha256_unchanged':[p['sha256'] for p in previous['images']],
        'path':str(path),'sha256':sha(path),'sizePx':list(sheet.size),'bytes':path.stat().st_size,
        'row_locations_px':[header,header+rowheight+gap],'footer_top_px':footery,
        'correction':'v001 footer used loop row index instead of panel row height; v002 footer below both rows',
        'construction_or_design_pass':False}
receipt=EVIDENCE/'DIAG01_COMPARISON_V002_LAYOUT_FIX_RECEIPT.json'
if receipt.exists():raise FileExistsError('Refusing receipt overwrite')
receipt.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
print('DIAG01_COMPARISON_V002_OK',path,sha(path),flush=True)
