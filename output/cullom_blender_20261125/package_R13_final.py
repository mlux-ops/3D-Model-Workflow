import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R01';B=P/'delivery_R12'
N=json.loads((O/'R13_final_receipt.json').read_text());V=json.loads((O/'R13_final_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['sha256']=='d4dd5f6030c03d27555b4968e98ab71b956cd9f931afff6a29fdff895e57b6f8'
imgs=sorted((O/'final_context_renders').glob('*.png'));assert len(imgs)==6 and set(p.stem for p in imgs)==set(N['cameras'])
old=sorted((B/'inspection').glob('*.png'));diag=sorted((B/'diagnostics').glob('*.png'));assert len(old)==23 and len(diag)==2
for p in imgs+old+diag:
 with Image.open(p) as im:im.verify()
(O/'README_FINAL_R13.md').write_text("""# Cullom BL-R13 | Final qualified neighborhood coordination release
Open the native Blender 5.3 file. R12 architecture, 699 mesh objects, all legacy geometry, lighting and materials retained. 390 context meshes, 185 mapped building footprints, 114 parcel records, 65 approximate tree locations, 29 packed images, no external libraries. Ten independent context collections within the 10 | Neighborhood context root. Toggle root off to inspect architecture alone. EPSG:3435, 660 ft square coverage. Six reviewed final context views; four cameras refined, two unchanged. Prior R12 architectural views and two Bath 2 diagnostics are included as pre-context reference renders, not representations of the final context scene.
Sources: Cook County parcel GIS, 2022 building footprint/LiDAR height data, 2025 aerial; project CAD and block survey. Source files, georeferencing and derived geometry included. Two historical subject structures excluded (567200, 567517); edge feature 564270 outside usable clipped area; neighbor 567374 retained with 31.46 sq ft parcel overlap. Roof forms (13 gables, remaining simplified flat), facade openings/materials, vegetation, roads, curb/sidewalk bands and interpolated ground elevations are interpretations, not survey or verified street-level facade inventories. No civil grading, ADA or construction approval. Oakley view remains tightly framed and rear view partially screened by vegetation; no vegetation moved for composition. 
R12 coordination holds remain controlling; see included register and addendum. Original TOTO family.open b00581fe-e4b2-4238-b1f8-1564089aa5e7 remains queued/not started, no exact mesh recovered. Bath2 alternatives remain hidden/unapproved; glazing, rough-ins, shower footprint/Sensori, stair landing/framing/guards, roof threshold and fabrication holds unchanged. No procurement/database changes; Brizo estimated trade $17,832. This is a design-development coordination release, not construction authorization.
R12 published predecessor: https://drive.google.com/file/d/1-4YakXMDrMwwJugSJ_rMDvM7MCU6a2tf/view?usp=drivesdk
""",encoding='utf8')
files={p.name:p for p in [O/N['file'],*[O/n for n in ['README_FINAL_R13.md','R13_final_receipt.json','R13_final_validation.json','R13_reopen_validation.json','R13_legacy_reconciliation.json','R13_build_receipt.json','R13_preservation.json','R13_final_review.jpg']]]}
for n in ['subject_parcel.json','parcels.json','buildings_2022.json','CookCounty_2025_ortho.jpg','CookCounty_2025_context_underlay.jpg','ortho_receipt.json','CONTEXT_GEOMETRY_R01.json','context_reference_grid.jpg']:
 files['sources/'+n]=O/n
for n in ['COORDINATION_REGISTER_R11.md','COORDINATION_ADDENDUM_R12.md','BATH2_OPTION_GEOMETRY_R12.json','R12_reopen_validation.json']:
 files['coordination/'+n]=B/n
for p in imgs:files['context_renders/'+p.name]=p
for p in old:files['R12_reference_inspection/'+p.name]=p
for p in diag:files['R12_reference_diagnostics/'+p.name]=p
manifest={n:sha(p) for n,p in files.items()}
z=O/'Cullom_Phase1_R13_Final_Context_Release.zip'
assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for n,p in files.items():a.write(p,n)
 a.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'file':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'context_views':6,'reference_views':25,'crc_pass':True,'hashes_pass':True}
(O/'R13_package_verification.json').write_text(json.dumps(r,indent=2));print(r)

