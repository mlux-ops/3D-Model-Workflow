import pathlib,fitz,json,hashlib
from PIL import Image,ImageDraw
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R03';O.mkdir(exist_ok=True)
J=pathlib.Path(r'F:\Shared drives\SHB Jobs\26-030 2300 Cullom')
src=J/'Zoning + Permitting'/'Block Survey'/'G0.4 Block Survey Exhibit.pdf'
d=fitz.open(src)
print('PDF',len(d),src.stat().st_size,hashlib.sha256(src.read_bytes()).hexdigest())
imgs=[]
for i,p in enumerate(d):
 pix=p.get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False);pix.save(str(O/f'block_survey_{i+1:02d}.png'))
 print('PAGE',i,p.rect,'images',len(p.get_images()),p.get_text()[:8000])
 for j,im in enumerate(p.get_image_info(xrefs=True)):
  if im['width']<220 or im['height']<100:continue
  b=im['bbox'];x=im['xref']
  if not x:continue
  data=d.extract_image(x);name=f'block_p{i+1:02d}_x{x}.{data["ext"]}';(O/name).write_bytes(data['image'])
  imgs.append({'file':name,'bbox':b,'width':im['width'],'height':im['height'],'page':i+1})
(O/'block_survey_images.json').write_text(json.dumps(imgs,indent=2))
print('extracted',len(imgs))
print('method', (J/'Zoning + Permitting'/'Block Survey'/'Block Survey - method and findings.md').read_text(encoding='utf8')[:14000])

