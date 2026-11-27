"""Extract already-downloaded product evidence, without touching project sources."""
from pathlib import Path
import importlib.util
import json
import urllib.request

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'evidence'
pdf = OUT / 'cortar_catalog.pdf'
if importlib.util.find_spec('fitz'):
    import fitz
    doc = fitz.open(pdf)
    text = '\n'.join(f'PAGE {i+1}\n' + p.get_text() for i,p in enumerate(doc))
    (OUT/'cortar_catalog.txt').write_text(text,encoding='utf-8')
    print(json.dumps({'pdf_pages':len(doc),'text_chars':len(text),'parser':'fitz'}))
    for i,p in enumerate(doc):
        pix = p.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
        pix.save(OUT/f'cortar_catalog_p{i+1:02d}.png')
elif importlib.util.find_spec('pypdf'):
    from pypdf import PdfReader
    doc = PdfReader(pdf)
    text = '\n'.join(f'PAGE {i+1}\n'+(p.extract_text() or '') for i,p in enumerate(doc.pages))
    (OUT/'cortar_catalog.txt').write_text(text,encoding='utf-8')
    print(json.dumps({'pdf_pages':len(doc.pages),'text_chars':len(text),'parser':'pypdf'}))
else:
    print('No installed PDF parser located; source PDF preserved for independent QA.')

data = json.loads((OUT/'source_retrievals.json').read_text(encoding='utf-8'))
urls = sorted(set(url for row in data for url in row.get('image_urls',[])))
selected = []
for token,name in [('CUIT_BONE_60X60','bone_swatch.jpg'),('CUIT_CLAY_60X60','clay_swatch.jpg'),('CUIT_CHARCOAL_60X60','charcoal_swatch.jpg')]:
    matches=[u for u in urls if token in u and '-p-800.' in u]
    if not matches:
        continue
    url=matches[0]
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req,timeout=20) as response:
            body=response.read()
        (OUT/name).write_bytes(body)
        selected.append({'file':name,'url':url,'bytes':len(body)})
    except Exception as exc:
        selected.append({'file':name,'url':url,'error':str(exc)})
(OUT/'swatch_sources.json').write_text(json.dumps(selected,indent=2),encoding='utf-8')
print(json.dumps({'swatches':selected}))

precedents = {
    'heatherhill_bathroom.jpg':'https://normcph.com/wp-content/uploads/2024/03/Norm-Architects_HEATHERHILL-BEACH-HOUSE_2023_JBP_38.jpg',
    'guesthouse16_bathroom.jpg':'https://normcph.com/wp-content/uploads/2025/09/N0160609-kopier.jpg',
    'norm_residence_bathroom.jpg':'https://normcph.com/wp-content/uploads/2026/10/Norm-Architects_Amaliegade-Office_Jonas-Bjerre-Poulsen_47.jpg',
}
from PIL import Image
for name,url in precedents.items():
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=20) as response:
            body=response.read()
        (OUT/name).write_bytes(body)
        with Image.open(OUT/name) as photo:
            photo.thumbnail((800,800))
            photo.convert('RGB').save(OUT/name.replace('.jpg','_preview.jpg'),quality=92)
        print(json.dumps({'precedent':name,'url':url,'bytes':len(body),'preview':'saved'}))
    except Exception as exc:
        print(json.dumps({'precedent':name,'url':url,'error':str(exc)}))
