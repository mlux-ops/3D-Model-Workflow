import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R04';C=P/'delivery_CONTEXT_R03';R14=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01';R12=P/'delivery_R12'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
N=json.loads((O/'R16_build_receipt.json').read_text());V=json.loads((O/'R16_validation.json').read_text())
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['native_sha256']
imgs=sorted((O/'inspection').glob('*.png'));assert len(imgs)==9
for p in imgs:
 with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
readme="""# 2300 W Cullom | BL-R16 municipal public-realm coordination release
Native Blender 5.3.0. R15 architecture, interior and contextual building geometry retained. EPSG:3435, 660 x 660 ft context, 185 building footprints, 429 context meshes before the two municipal public realm meshes, 29 packed images, no external Blender libraries. Nine full-resolution inspection views: six street/rear/elevated and new sidewalk detail renders; aerial and full-context images carried forward unchanged.
## New R16 work
Replaced approximate local sidewalk/curb meshes (hidden but retained in editable model) with two new independent meshes from City of Chicago municipal geodata: 101 sidewalk polygons clipped to 190ft around project, triangulated 3,292 faces; 44 curb line features converted to 3,311 triangulated visual strips. Original municipal shapefiles retained in sources. Sidewalks draped to the 2022 DTM sampling and cross-checked against the 2025 aerial. Existing roads, alleys, parkways, driveway paths, terrain, vegetation and all building/architecture geometry unchanged. Project property retains no alley access. The curb section width/relief is a visual interpretation, not an engineered curb profile.
## Source confidence
- City of Chicago Sidewalks, dataset 77cn-6x4c, published as a Dec 2011 draft. Official shapefile in sources. CRS NAD83 Illinois East State Plane US survey feet; transformed into the established local project coordinates. It may be stale; compare to 2025 aerial.
- City of Chicago Boundaries - Curb Lines, dataset 5gv8-ktcg, published 2011. Original shapefile included. Line position is source geometry; displayed curb cross section is interpreted.
- DTM/DSM 2022 1ft and Cook County DEM, parcel characteristics, 2025 aerial, City building footprint matching and G0.4 Block Survey exhibit retained in predecessor packages/records. Original G0.4 exhibit: https://drive.google.com/file/d/1X3JIzJo5EAsRdYCf9RdK8PgwwJnxtaNv/view?usp=drivesdk. Block survey is aerial evidence, not ground-level photos.
- Neighboring façade fenestration, trim, roof details, fence, yard and tree species remain qualified architectural interpretations; the façade-study collection is design reference material, not proof of existing conditions. No exact street photos were available.
## Preserved scope and holds
699 architectural meshes, R15 context, 87 accepted roof corrections, four lower front-roof interpretations, 21 front and five rear façade studies, vegetation, 18-riser stair and all legacy geometry preserved. No new architectural installation corrections were supported. Original TOTO family.open operation b00581fe-e4b2-4238-b1f8-1564089aa5e7 remains queued/not_started at last check; no duplicate request and no exact 3D family extraction claimed. TOTO AP DXF remains 2D evidence. Existing Bath2 toilet/W206, roof threshold, rear stair/powder wall, guards/glazing, primary shower dimensions and Sensori flow/installation holds remain in the included R15 coordination register. No owner/engineer approvals fabricated.
PL-R03 selections, live finish database and $17,832 Brizo estimated trade cost unchanged. No procurement work or writes.
This is a qualified design-development and visualization release, not a survey, civil, permit, construction, installation or procurement release.
Predecessor BL-R15 preserved: https://drive.google.com/file/d/19QGkEziW4GrY1eyc6w6HidMv06gDWYCn/view?usp=drivesdk. Original published R10 review archive preserved: https://drive.google.com/file/d/10PQGvt-QMGG1BBc5vfzkli8_oq2rbgrn/view?usp=drivesdk.
"""
(O/'README_FINAL_R16.md').write_text(readme,encoding='utf8')
coord=(C/'COORDINATION_R15.md').read_text(encoding='utf8')
(O/'COORDINATION_R16.md').write_text("# R16 coordination addendum\nR16 is limited to replacing local approximate sidewalks and curb lines with municipal geodata. All R15 architecture, owner, structural, plumbing, manufacturer, glazing, survey and installation holds remain. Municipal sidewalks (2011 draft) may not reflect current alterations; curb lines 2011. Verify field conditions before construction. Curb section and terrain drape are visualization only.\n\n"+coord,encoding='utf8')
files={N['file']:O/N['file']}
for n in ['README_FINAL_R16.md','COORDINATION_R16.md','R16_build_receipt.json','R16_validation.json','R16_HARDSCAPE_GEOMETRY.json','R16_municipal_local.json','R16_review.jpg','R16_municipal_overlay_near.jpg','R16_municipal_overlay_full.jpg']:
 files[n]=O/n
for p in imgs:files['inspection/'+p.name]=p
for n in ['curb_lines.zip','curb_lines_receipt.json','sidewalks.zip','sidewalks_receipt.json','city_curb_lines_metadata.json','city_street_centerlines_metadata.json','catalog_curb_lines.json','catalog_sidewalk.json']:
 files['sources/municipal/'+n]=O/n
for n in ['DTM2022.tif','DSM2022.tif','CookDEM2022.tif','DTM2022_metadata.json','DSM2022_metadata.json','CookDEM2022_metadata.json','parcel_characteristics.json','R14_GEOMETRY.json']:
 files['sources/R14/'+n]=R14/n
for n in ['city_footprints.json','city_footprint_metadata.json','R15_city_matches.json','R15_IMPLEMENTATION_GEOMETRY.json']:
 files['sources/R15/'+n]=C/n
for n in ['CONTEXT_GEOMETRY_R01.json','CookCounty_2025_ortho.jpg','subject_parcel.json','parcels.json','buildings_2022.json']:
 files['sources/R13/'+n]=B/n
for n in ['COORDINATION_REGISTER_R11.md','COORDINATION_ADDENDUM_R12.md','BATH2_OPTION_GEOMETRY_R12.json']:
 files['coordination/'+n]=R12/n
manifest={n:sha(p) for n,p in files.items()}
z=O/'Cullom_Phase1_R16_Final_PublicRealm_Release.zip';assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for n,p in files.items():a.write(p,n)
 a.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'file':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'renders':len(imgs),'crc_pass':True,'hashes_pass':True,'manifested_files':len(manifest)}
(O/'R16_package_verification.json').write_text(json.dumps(r,indent=2));print(r,flush=True)

