import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R03';C=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
N=json.loads((O/'R15_final_receipt.json').read_text());V=json.loads((O/'R15_final_validation.json').read_text())
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['sha256']
imgs=sorted((O/'release_inspection').glob('*.png'));assert len(imgs)==9 and set(p.stem for p in imgs)==set(N['cameras'])
for p in imgs:
 with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
(O/'README_FINAL_R15.md').write_text("""# 2300 W Cullom | BL-R15 final qualified neighborhood coordination release
Native Blender 5.3, all architectural and plumbing selections unchanged. EPSG:3435, 660 x 660 ft extent, 185 mapped footprints, 87 accepted R14 roof meshes retained, 699 preserved R12 architectural meshes, 747 non-context objects, 4158 legacy objects, 29 packed images, zero external libraries. 429 context meshes in 14 separately editable context collections. Four lower front roof projections (2304, 2306, 2310, 2303 W Cullom), 21 front facade studies (117 interpreted window elements and 20 entry studies), 5 rear facade studies (20 interpreted windows), 20 refined broadleaf crowns within prior 65 tree locations and height evidence, local Cullom pavement/curb/sidewalk adjustments and four connected front walks, approximate crosswalk lines. No subject alley access added.
## Evidence and interpretation
G0.4 Block Survey Exhibit (Nov 17 2026) https://drive.google.com/file/d/1X3JIzJo5EAsRdYCf9RdK8PgwwJnxtaNv/view?usp=drivesdk ; original exhibit reviewed via Drive in earlier turn. Source access on the mapped drive failed. Exhibit aerial, not street-level photography. Facade study design references not used as existing-condition photographs. City of Chicago Data Portal syp8-uezg building footprints (563 recovered records, 21 address matches), Cook County parcel/building records and 2025 orthophoto, ISGS 2022 DTM/DSM; underlying source records included or retained in protected R14 archive. Four lower roof interpretations preserve plan footprint and main maximum height; porch assemblies not surveyed. 2304/2306 W Cullom and 4310 N Oakley retain frame-construction material interpretation. Actual cladding, windows, doors, trim, steps, rear fences, landscaping and tree species remain unverified; no invented fence inventory, drainage design, or legal/civil dimensions. Aerial-supported local pavement corrections retain existing DTM and subject grade. Natural tree occlusion, schematic distant massing, approximate crown geometry, aerial underlay and some blank distant walls remain. 
## Render review
Nine 1600x1080 Blender PNGs. Three retained street views from initial R15; six regenerated/new views after rear facade updates. Street/corner views show improved facade and low projection scale; Oakley retains an actual interpreted trunk in foreground. Rear views show new rear articulation. Elevated rooftop view retains foliage screening; outward rooftop is a limited study of view over parapet (not a surveyed sightline), partly screened by enclosure. Full-site view shows complete extent. Inspection images are visualization studies, not photorealistic survey evidence. No further source-supported geometry correction identified; do not remove trees to improve composition.
## Model and holds
Native reopen and preservation checks passed, final hash in receipt. Original TOTO family.open b00581fe-e4b2-4238-b1f8-1564089aa5e7 remains queued/not_started at last check; no duplicate. Existing Bath 2, W206, primary shower/Sensori, stair, threshold, glazing/guard and fabrication holds remain. No construction, installation, procurement, survey or civil approval. PL-R03 selections and $17,832 estimated Brizo trade unchanged. See coordination register.
R14 protected baseline: https://drive.google.com/file/d/1VJBQ5fm08dr6QBs6h7tab4hwbqFLjMqw/view?usp=drivesdk ; R13 earlier architecture and Bath 2 reference views: https://drive.google.com/file/d/1Uc9frjIlzR_QlBvLG3QAJqDesCg_t7sA/view?usp=drivesdk . Earlier renders not duplicated.
""",encoding='utf8')
old=(B/'Cullom_BL-R13_Consolidated_Closeout_Register.md').read_text(encoding='utf8')
(O/'COORDINATION_R15.md').write_text('# R15 closeout addendum\nContext-only refinement; all previous design and installation holds remain. Exact facade openings, siding/color, roof details, yard/fence conditions and species unavailable; approximate render geometry is not authoritative existing-condition evidence. Civil grading and drainage require survey/engineering; subject has no alley access. Original TOTO operation remains queued. PL-R03 unchanged.\n\n'+old,encoding='utf8')
files={N['file']:O/N['file']}
for n in ['README_FINAL_R15.md','COORDINATION_R15.md','R15_build_receipt.json','R15_final_receipt.json','R15_final_validation.json','R15_reopen_validation.json','R15_preservation.json','R15_release_review.jpg']:
 files[n]=O/n
for p in imgs:files['inspection/'+p.name]=p
for n in ['city_footprints.json','city_footprint_metadata.json','R15_city_matches.json','R15_IMPLEMENTATION_GEOMETRY.json','R15_city_county_overlay.jpg','R15_local_ortho_grid.jpg']:
 files['sources/'+n]=O/n
for n in ['DTM2022','DSM2022','CookDEM2022']:
 for ext in ['.tif','_metadata.json','_receipt.json']:files['sources/R14/'+n+ext]=C/(n+ext)
for n in ['parcel_characteristics.json','R14_CONFORMED.json','street_reference_receipts.json']:files['sources/R14/'+n]=C/n
for n in ['subject_parcel.json','parcels.json','buildings_2022.json','CookCounty_2025_ortho.jpg','ortho_receipt.json']:files['sources/R13/'+n]=B/n
for n in ['COORDINATION_REGISTER_R11.md','COORDINATION_ADDENDUM_R12.md','BATH2_OPTION_GEOMETRY_R12.json']:files['coordination/'+n]=P/'delivery_R12'/n
manifest={n:sha(p) for n,p in files.items()}
z=O/'Cullom_Phase1_R15_Final_Context_Release.zip';assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for n,p in files.items():a.write(p,n)
 a.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'file':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'context_views':9,'crc_pass':True,'hashes_pass':True}
(O/'R15_package_verification.json').write_text(json.dumps(r,indent=2));print(r,flush=True)

