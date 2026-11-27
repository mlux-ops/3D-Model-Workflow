import json,hashlib,zipfile
from pathlib import Path
root=Path('delivery_R32')
# Source file register inherited from the byte-verified R30 source packet.
sources=[]
for p in sorted((root/'source_recovery').rglob('*')):
 if p.is_file():
  b=p.read_bytes(); sources.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
(root/'R32_SOURCE_REGISTER.json').write_text(json.dumps({'revision':'BL-R32','source_files':sources,'authority':'Nov25 Phase1 PDF/DXFs are latest reviewed Phase1 architectural source; Nov24 strategy controls phase/garage; Nov19 plat not georeferenced; Nov22 Revit candidate recovered but unextracted.'},indent=2),encoding='utf-8')
# Render register: 4 R26 site images plus 11 R31 interiors and 2 R32 exteriors.
renders=[]
for p in sorted((root/'inspection').glob('*.png')):
 b=p.read_bytes(); renders.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper(),'resolution':'2000x1400' if 'R26_' in p.name or p.name.endswith('interior.png') else '2200x1400'})
(root/'R32_RENDER_REGISTER.json').write_text(json.dumps({'revision':'BL-R32','renders':renders,'notes':['R26 site option images retained from BL-R26.','R31 interior images rendered from existing BL-R30 cameras and native floor collections.','R32 exterior images render existing native camera views with vegetation and distant GIS massing excluded only in those review scenes.']},indent=2),encoding='utf-8')
# Include all local deliverables except the final archive and its own manifest.
files=[]
for p in sorted(root.rglob('*')):
 if not p.is_file() or p.name in {'R32_FILE_MANIFEST.json','Cullom_Phase1_R32_Interior_Exterior_Presentation_Release.zip'}: continue
 b=p.read_bytes(); files.append({'path':p.relative_to(root).as_posix(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
manifest={'revision':'BL-R32','baseline':'BL-R30 + R31 interior camera scenes','created_local':'2026-11-26','native_file':'Cullom_Phase1_R32_Interior_Exterior_Presentation.blend','members':files,'history':'history/BL-R30_Release_Immutable.zip','source_register':'R32_SOURCE_REGISTER.json','render_register':'R32_RENDER_REGISTER.json','note':'R30 nested release contains its R26 archive; R26 preserves R22 and R21. This package includes current R32 native file, source recovery packet, 17 PNGs, QA and reconciliation docs, and R30 release archive.'}
(root/'R32_FILE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
archive=root/'Cullom_Phase1_R32_Interior_Exterior_Presentation_Release.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 z.write(root/'R32_FILE_MANIFEST.json','R32_FILE_MANIFEST.json')
 for item in files:z.write(root/item['path'],item['path'])
print(json.dumps({'manifest_members':len(files),'source_count':len(sources),'render_count':len(renders),'native_bytes':(root/manifest['native_file']).stat().st_size,'archive_bytes':archive.stat().st_size,'native_sha256':hashlib.sha256((root/manifest['native_file']).read_bytes()).hexdigest().upper(),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest().upper()},indent=2))
