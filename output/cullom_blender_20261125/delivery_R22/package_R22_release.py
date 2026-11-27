import json,hashlib,zipfile,os
from pathlib import Path
root=Path('delivery_R22')
blend=root/'Cullom_Phase1_R22_Survey_Coordination_Garage_Axis_Correction.blend'
if not blend.exists(): raise SystemExit('R22 native missing')
files=[]
for p in sorted(root.rglob('*')):
    if not p.is_file() or p.name in {'R22_FILE_MANIFEST.json','Cullom_Phase1_R22_Survey_Coordination_Garage_Axis_Correction_Release.zip'}: continue
    rel=p.relative_to(root).as_posix()
    b=p.read_bytes()
    files.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()})
manifest={'revision':'BL-R22','baseline':'BL-R21','created_local':'2026-11-26','native_file':blend.name,'members':files,'note':'Manifest covers the native R22 blend, QA/source/receipts, renders, the Nov 19 plat, recovered Nov 25 schematic, Nov 22 Revit candidate, and immutable R21 release archive. R21 archive remains byte-identical.'}
(root/'R22_FILE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
archive=root/'Cullom_Phase1_R22_Survey_Coordination_Garage_Axis_Correction_Release.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
    z.write(root/'R22_FILE_MANIFEST.json','R22_FILE_MANIFEST.json')
    for item in files: z.write(root/item['path'],item['path'])
print(json.dumps({'manifest_members':len(files),'archive':str(archive),'archive_bytes':archive.stat().st_size,'native_bytes':blend.stat().st_size,'native_sha256':hashlib.sha256(blend.read_bytes()).hexdigest().upper(),'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest().upper()},indent=2))
