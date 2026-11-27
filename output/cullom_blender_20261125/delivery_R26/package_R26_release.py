import hashlib,json,zipfile
from pathlib import Path
root=Path('delivery_R26'); src=root/'source_recovery'
register=[]
for p in sorted(src.rglob('*')):
 if p.is_file():
  b=p.read_bytes(); register.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
(root/'R26_SOURCE_REGISTER.json').write_text(json.dumps({'revision':'BL-R26','sources':register,'authority_note':'Nov 25 schematic/DXF latest reviewed Phase 1; Nov 24 strategy current Phase 1/Phase 2 planning; Revit recovery unextracted and authority unassigned; Nov 19 plat recovered but not georeferenced; G0.6 placeholder and G0.7 approximate GIS.'},indent=2),encoding='utf-8')
files=[]
for p in sorted(root.rglob('*')):
 if not p.is_file() or p.name in {'R26_FILE_MANIFEST.json','Cullom_Phase1_R26_Coordinated_Site_Views_Release.zip'}: continue
 rel=p.relative_to(root).as_posix(); b=p.read_bytes(); files.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
manifest={'revision':'BL-R26','baseline':'BL-R23','created_local':'2026-11-26','native_file':'Cullom_Phase1_R26_Coordinated_Site_Views.blend','members':files,'source_register':'R26_SOURCE_REGISTER.json','historical_release':'history/BL-R22_Release_Immutable.zip','note':'BL-R22 archive is included unchanged and contains the immutable BL-R21 archive. Four level-specific Nov25 DXFs, Nov25 PDF, Nov19 plat PDF and Nov22 Revit recovery candidate are included.'}
(root/'R26_FILE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
archive=root/'Cullom_Phase1_R26_Coordinated_Site_Views_Release.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 z.write(root/'R26_FILE_MANIFEST.json','R26_FILE_MANIFEST.json')
 for item in files:z.write(root/item['path'],item['path'])
print(json.dumps({'members':len(files),'native_bytes':(root/manifest['native_file']).stat().st_size,'archive_bytes':archive.stat().st_size,'native_sha256':hashlib.sha256((root/manifest['native_file']).read_bytes()).hexdigest().upper(),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest().upper(),'sources':len(register)},indent=2))
