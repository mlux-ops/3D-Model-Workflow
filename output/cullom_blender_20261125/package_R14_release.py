import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01';R12=P/'delivery_R12'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
N=json.loads((O/'R14_final_receipt.json').read_text());V=json.loads((O/'R14_final_validation.json').read_text())
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['sha256']
imgs=sorted((O/'release_context_renders').glob('*.png'));assert len(imgs)==8 and set(p.stem for p in imgs)==set(N['cameras'])
for p in imgs:
 with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
old=(B/'Cullom_BL-R13_Consolidated_Closeout_Register.md').read_text(encoding='utf8')
(O/'README_FINAL_R14.md').write_text("""# Cullom BL-R14 | Refined neighborhood coordination release
Native Blender 5.3 model, R13 project geometry preserved. 185 mapped building footprints, 402 context mesh objects, 11 independent context collections, 699 R12 architectural meshes, 747 non-context objects, 4158 legacy objects, 29 packed images and no external libraries. EPSG:3435 660 x 660 ft extent retained. Eight 1600 x 1080 context inspection renders; all reviewed. Three camera adjustments after first render review, no tree relocation. Oakley view now shows full frontage with a foreground trunk, rear elevated views show the rear relationship, rooftop view retains some natural canopy occlusion. This is a qualified visualization/design coordination model, not a survey, permit, construction or procurement release.

## Evidence and decisions
- Cook County 2022 footprints/height attributes, parcel characteristics and 2025 aerial are retained. New 2022 ISGS DTM/DSM at 1ft resolution and independent Cook County DEM are included with service metadata and receipts. DTM/DEM median difference 0.0034ft, 95th percentile absolute difference 0.1003ft; not a survey tolerance.
- 99 prepared roof candidates; 87 accepted under footprint, whole-building height and residual checks. 12 rejected, retained R13 roof profiles. For canopy-contaminated adjacent roofs, retain existing GIS max-height/massing and qualified roof interpretation. No unsupported roof detail claimed.
- 146 mapped frame-construction building material assignments changed to painted lap-siding interpretations; assessor construction is evidence of frame, not actual visible finish or color. 2304/2306 W Cullom and 4310 N Oakley checked. Street photography retrieval unsuccessful (403/429); window arrangements, cladding profiles, exact colors, garage doors and facade ornament remain approximations.
- 28,602 prepared terrain triangles, 3ft near/8ft far, blended 16ft to original project grade. Streets/alleys/sidewalks/curbs/parkways conform to terrain triangle planes. Six interpreted path/apron segments added. Right-of-way and civil grades remain unapproved.
- 58 of 63 DSM canopy-height estimates accepted; remaining seven of 65 tree positions retain approximate R13 heights. Centers fixed; procedural foliage species, crown shape and individual canopy heights are estimates. Some mature crowns obscure views naturally.
- Original architecture, fixture geometry, lighting, materials, hidden options, and database selections preserved. No new authoritative architectural/installation evidence. Existing R13 consolidated register remains controlling; TOTO family extraction was still queued and not started at last check. No duplicate submitted. PL-R03 Brizo estimate $17,832 unchanged.
- No redundant copies of 25 earlier R12 architecture/Bath2 reference renders are included; they remain accessible, unchanged, in the protected R13 predecessor archive at https://drive.google.com/file/d/1Uc9frjIlzR_QlBvLG3QAJqDesCg_t7sA/view?usp=drivesdk. R13 earlier context views also retained there. The eight new R14 renders are included at original PNG resolution.
""",encoding='utf8')
(O/'COORDINATION_R14.md').write_text("# R14 coordination addendum\nR14 is a context-only revision. All earlier owner, architect, structural, plumbing, manufacturer, glazing and survey holds remain applicable. The original R13 register below is retained verbatim as historical evidence. No procurement changes.\n\n"+old,encoding='utf8')
files={N['file']:O/N['file']}
for n in ['README_FINAL_R14.md','COORDINATION_R14.md','R14_build_receipt.json','R14_final_receipt.json','R14_final_validation.json','R14_reopen_validation.json','R14_preservation.json','R14_release_review.jpg','R14_roof_reference_review.jpg']:
 files[n]=O/n
for p in imgs:files['inspection/'+p.name]=p
for n in ['DTM2022','DSM2022','CookDEM2022']:
 for ext in ['.tif','_metadata.json','_receipt.json']:files['sources/'+n+ext]=O/(n+ext)
for n in ['parcel_characteristics.json','R14_GEOMETRY.json','R14_CONFORMED.json','street_reference_receipts.json']:
 files['sources/'+n]=O/n
for n in ['subject_parcel.json','parcels.json','buildings_2022.json','CookCounty_2025_ortho.jpg','CookCounty_2025_context_underlay.jpg','ortho_receipt.json','CONTEXT_GEOMETRY_R01.json']:
 files['sources/R13/'+n]=B/n
for n in ['COORDINATION_REGISTER_R11.md','COORDINATION_ADDENDUM_R12.md','BATH2_OPTION_GEOMETRY_R12.json']:
 files['coordination/'+n]=R12/n
manifest={n:sha(p) for n,p in files.items()}
z=O/'Cullom_Phase1_R14_Final_Context_Release.zip';assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for n,p in files.items():a.write(p,n)
 a.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'file':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'context_views':8,'crc_pass':True,'hashes_pass':True}
(O/'R14_package_verification.json').write_text(json.dumps(r,indent=2));print(r)

