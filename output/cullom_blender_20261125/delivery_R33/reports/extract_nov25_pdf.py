import fitz, json
from pathlib import Path
p=Path(r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\source\Nov25_Drawings\Phase1_Nov25.pdf')
d=fitz.open(p)
out=[]
for i,page in enumerate(d):
    t=' '.join(page.get_text().split())
    out.append({'page':i+1,'text':t})
    print(f'PAGE {i+1}: {t[:3000]}')
Path(r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\reports\NOV25_PDF_TEXT.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
