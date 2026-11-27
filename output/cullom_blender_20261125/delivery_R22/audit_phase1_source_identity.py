import json,hashlib,zipfile
from pathlib import Path
P=Path('.')
geom=json.loads((P/'phase1_geometry_R04.json').read_text(encoding='utf-8'))
print('R04 SOURCE ZIP SHA',geom.get('source_zip_sha256'))
for f in sorted((P/'phase1_dxf').glob('*.dxf')):
 b=f.read_bytes(); print(f.name,len(b),hashlib.sha256(b).hexdigest().upper())
