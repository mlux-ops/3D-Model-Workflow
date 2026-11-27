import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R05';C=P/'delivery_CONTEXT_R04';R15=P/'delivery_CONTEXT_R03';R14=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01';R12=P/'delivery_R12'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
N=json.loads((O/'R17_build_receipt.json').read_text());V=json.loads((O/'R17_validation.json').read_text())
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['native_sha256']
imgs=sorted((O/'inspection').glob('*.png'));assert len(imgs)==10
for p in imgs:
 with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
readme="""# 2300 W Cullom | BL-R17 address-specific neighborhood refinement
Native Blender 5.3.0. R16 is the source baseline. Geographic registration EPSG:3435, 660 x 660 ft neighborhood, 185 GIS-derived buildings, 87 accepted roof corrections, 699 project architectural meshes, 4,158 legacy objects, 29 packed images, no external Blender libraries. R16 municipal sidewalks and curb meshes retained: 3,292 sidewalk faces and 3,311 curb faces; prior DTM and terrain remain unchanged.
## New R17 address-specific work
- 2306 W Cullom (building ID 567543): exterior listing photograph shows dark brick facade, front-facing gable, prominent porch, white posts/rails, steps and attic vent. Replaced generic lap-siding interpretation with dark-brown brick material and added porch posts, beam, railings and steps within existing footprint and front projection. Dimensions and detailed assembly remain interpreted.
- 2308 W Cullom (ID 567166): address-matched exterior listing photograph shows red/orange brick, flat/parapet roof, grouped window bays, strong pale lintels/sills/cornice and offset entry. Updated building surface to red/orange brick with correctly oriented horizontal courses and added restrained pale window bands/surrounds.
- 2304 W Cullom (ID 567374): listing exterior image shows pale siding, gable roof and porch. Retained siding system, lightened finish and added porch columns, beam, railings and steps.
- G0.4 GIS-derived lot depths and rear-yard measurements are recorded on affected building records. No unsupported fence, patio or garage geometry invented.
Dedicated camera CTX11 shows the three address-matched front elevations together. Street/corner views rerendered; unaffected views retained.
## Original survey and address evidence
Original G0.4 Block Survey Exhibit (Nov 17 2026), Drive ID 1X3JIzJo5EAsRdYCf9RdK8PgwwJnxtaNv, SHA-256 c4b8204079b20aea014f7350dc8aae4a4b219cd0213157745132aae99cd03eec. GIS-derived approximate dimensions, expressly to be field verified. 2304: 59'-5" principal depth, 51'-8" rear yard; 2306: 47'-1" depth, 66'-1" rear yard; 2308: 79'-0" depth, 34'-6" rear yard; 2310: 62'-8" depth, 50'-1" rear yard.
Address-matched listing image references are recorded in address_photo_retrieval.json with original URL, dimensions, byte count and SHA-256. 2304 photos are low resolution (318x480 exterior and one interior); 2306 one exterior (512x384), other retrieved images are interiors; 2308 one exterior (640x480), remaining images mainly interior. These are listing photographs, not current survey photos; actual listing date/current condition not guaranteed. Listing photos are existing-condition evidence only for the depicted property views. Design façade-study references are not existing-condition photos. 4310 N Oakley street-view retrieval returned 403; its R15 frame construction interpretation is retained.
## Public realm
R16 municipal Sidewalks 77cn-6x4c (Dec 2011 draft) and Curb Lines 5gv8-ktcg (2011) are retained in the R16 baseline. Both are older than the 2025 aerial and are not current survey. R16 native file and source documentation remain accessible in prior published R16 package.
## Existing unresolved architectural and plumbing coordination
Original TOTO family.open operation b00581fe-e4b2-4238-b1f8-1564089aa5e7 remains queued/not_started at last known check; no duplicate request and no exact 3D family extraction claimed. TOTO AP DXF is 2D only. Existing Bath 2/W206 clearance, primary shower 62.868in drawn footprint vs 72in annotation, Sensori hydraulic/flow/backing/rough-in, rear stair landing/powder-wall/headroom, H3 threshold 3-1/16in, guard/glazing engineering and countertop/millwork/fixture support holds remain. No approvals invented.
PL-R03 selections, live finish database and $17,832 Brizo estimated trade cost unchanged. No purchases, orders, quotes or procurement actions.
This is a qualified design-development and visualization release, not a survey, civil, permit, construction, installation or procurement release.
Predecessor R16: https://drive.google.com/file/d/1tUjW76KPw64ODBmd3Gn1iiWLJxs8Frta/view?usp=drivesdk. R15: https://drive.google.com/file/d/19QGkEziW4GrY1eyc6w6HidMv06gDWYCn/view?usp=drivesdk. Original R10: https://drive.google.com/file/d/10PQGvt-QMGG1BBc5vfzkli8_oq2rbgrn/view?usp=drivesdk.
"""
(O/'README_FINAL_R17.md').write_text(readme,encoding='utf8')
coord="""# R17 coordination addendum
R17 refines three adjacent Cullom address facades using address-matched listing images and the original G0.4 survey exhibit. Porch details and façade trims are visual interpretations; not measured, permitted or construction details. Listing photos do not establish current condition, full rear elevations or hidden construction.
All prior architectural and plumbing holds remain. TOTO exact family geometry not recovered. Bath2/W206, primary shower, Sensori hydraulic/installation, rear stair/powder wall, H3 roof threshold, guard/glazing and fabrication supports require authoritative owner/architect/engineer/manufacturer/field resolution. PL-R03 remains unchanged; Brizo estimate $17,832. No finish database writes or procurement.
"""
(O/'COORDINATION_R17.md').write_text(coord,encoding='utf8')
files={N['file']:O/N['file']}
for n in ['README_FINAL_R17.md','COORDINATION_R17.md','R17_build_receipt.json','R17_validation.json','R17_SOURCE_REGISTER.md','address_photo_retrieval.json','address_contact.jpg','mesh_material_inspection.json']:
 files[n]=O/n
for n in ['G0.4_Block_Survey.pdf','G0.4_page_01.png']:
 files['sources/'+n]=O/'address_photos'/n if n.endswith('.pdf') else O/n
for p in imgs:files['inspection/'+p.name]=p
for n in ['R16_build_receipt.json','R16_validation.json','R16_HARDSCAPE_GEOMETRY.json','R16_municipal_local.json','README_FINAL_R16.md','COORDINATION_R16.md']:
 files['sources/R16/'+n]=C/n
for n in ['R15_final_receipt.json','R15_final_validation.json','COORDINATION_R15.md']:
 files['sources/R15/'+n]=R15/n
for n in ['R14_GEOMETRY.json','R14_CONFORMED.json']:
 files['sources/R14/'+n]=R14/n
for n in ['COORDINATION_REGISTER_R11.md','COORDINATION_ADDENDUM_R12.md','BATH2_OPTION_GEOMETRY_R12.json']:
 if (R12/n).exists():files['coordination/'+n]=R12/n
manifest={n:sha(p) for n,p in files.items()}
z=O/'Cullom_Phase1_R17_Address_Refined_Release.zip';assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for n,p in files.items():a.write(p,n)
 a.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'file':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'native_bytes':N['bytes'],'renders':len(imgs),'crc_pass':True,'hashes_pass':True,'manifested_files':len(manifest)}
(O/'R17_package_verification.json').write_text(json.dumps(r,indent=2));print(r,flush=True)

