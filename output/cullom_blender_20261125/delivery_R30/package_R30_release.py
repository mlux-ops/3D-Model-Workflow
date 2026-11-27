import json,hashlib,zipfile
from pathlib import Path
root=Path('delivery_R30')
# Source register
sources=[]
for p in sorted((root/'source_recovery').rglob('*')):
 if p.is_file():
  b=p.read_bytes(); sources.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
(root/'R30_SOURCE_REGISTER.json').write_text(json.dumps({'revision':'BL-R30','source_files':sources,'authority':'Nov25 Phase1 PDF/DXFs are latest reviewed Phase1 architectural source; Nov24 strategy controls phase/garage; Nov19 plat not georeferenced; Nov22 Revit candidate recovered but unextracted.'},indent=2),encoding='utf-8')
# Render register
renders=[]
for p in sorted((root/'inspection').glob('*.png')):
 b=p.read_bytes(); renders.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper(),'resolution':'2000x1400'})
(root/'R30_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R30','renders':renders,'notes':['R26 site option images retained from the validated R26 release.','R28 exterior images use established site cameras.','R29 images are floor-isolated diagnostic cutaways, not room-interior approval.']},indent=2),encoding='utf-8')
# Package manifest: all real deliverable files except manifest/archive.
files=[]
for p in sorted(root.rglob('*')):
 if not p.is_file() or p.name in {'R30_FILE_MANIFEST.json','Cullom_Phase1_R30_Integrated_Architectural_Site_Model_Release.zip'}: continue
 b=p.read_bytes(); files.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
manifest={'revision':'BL-R30','baseline':'BL-R26 + R28/R29 presentation scenes','created_local':'2026-11-26','native_file':'Cullom_Phase1_R30_Integrated_Architectural_Site_Model.blend','members':files,'history':'history/BL-R26_Release_Immutable.zip','source_register':'R30_SOURCE_REGISTER.json','render_register':'R30_RENDER_RECEIPT.json','note':'BL-R26 archive contains its original BL-R22 release archive, which preserves BL-R21. R30 contains all current source files and rendered presentation images.'}
(root/'R30_FILE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
archive=root/'Cullom_Phase1_R30_Integrated_Architectural_Site_Model_Release.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 z.write(root/'R30_FILE_MANIFEST.json','R30_FILE_MANIFEST.json')
 for item in files:z.write(root/item['path'],item['path'])
print(json.dumps({'manifest_members':len(files),'source_count':len(sources),'render_count':len(renders),'native_bytes':(root/manifest['native_file']).stat().st_size,'archive_bytes':archive.stat().st_size,'native_sha256':hashlib.sha256((root/manifest['native_file']).read_bytes()).hexdigest().upper(),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest().upper()},indent=2))
