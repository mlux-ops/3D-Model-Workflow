import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';R17=P/'delivery_CONTEXT_R05';R16=P/'delivery_CONTEXT_R04';R15=P/'delivery_CONTEXT_R03';R14=P/'delivery_CONTEXT_R02';B=P/'delivery_CONTEXT_R01'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
N=json.load(open(O/'R18_build_receipt.json'));V=json.load(open(O/'R18_validation.json'));assert V['pass'] and sha(O/N['file'])==N['sha256']==V['native_sha256']
imgs=sorted((O/'inspection').glob('*.png'));assert len(imgs)==12
for p in imgs:
 with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
readme="""# 2300 W Cullom | BL-R18 adjacent-property context expansion
Native Blender 5.3.0. Built from the independently published and re-downloaded BL-R17 model. R17 SHA-256 5bc23fcf58500d33a40710516fb71616f043ef91ab6b6f2a7707dfac623f9505.
## Added R18 scope
R18 adds address-matched front porch and facade refinements to 2301, 2303, 2312 and 2318 W Cullom; a photo-supported rear pergola feature for 2316 W Cullom; and upper/lower window grouping interpretations for 2312 and 2318. These objects are organized in separately toggleable context collections 17 and 18. The base municipal GIS building envelope and geographic registration remain unchanged.
- 2301: listing photo shows a two-level house with front gable/porch. Porch geometry interpreted from image.
- 2303: listing photo shows light siding, multiple gable projections and front porch. Front porch/entry features interpreted.
- 2312: listing exterior shows a light two-story home with broad porch and upper grouped window composition. Porch and windows interpreted from listing perspective.
- 2316: listing image shows a rear-yard timber pergola over deck. Model adds a restrained pergola visual; precise location, dimensions and deck elevation are not established by survey and remain interpreted.
- 2318: listing photos show a white/light two-story house with prominent front porch, columns/rails and grouped windows. Porch/window geometry interpreted.
The dedicated frontage renders are inspection compositions, not verified surveyed elevations. They show that some adjacent envelope faces remain generic/blank; this release does not claim full photographic reconstruction. Further facade accuracy needs address-specific exterior photographs, especially rear and side elevations.
## G0.4 block survey
Original G0.4 (Nov 17 2026) Drive ID 1X3JIzJo5EAsRdYCf9RdK8PgwwJnxtaNv, SHA-256 c4b8204079b20aea014f7350dc8aae4a4b219cd0213157745132aae99cd03eec. GIS-derived approximate to field verify. Lot dimensions and house/rear-yard depths are preserved in R17/R18 source registers and object custom properties.
## Preserved baseline
EPSG:3435 registration; 660 x 660 ft context; 185 GIS buildings; R16 municipal sidewalk/curb geometry; R17 address-specific work; 699 project architectural meshes; 4,158 legacy objects; 29 packed images; no external Blender libraries. PL-R03 and Brizo $17,832 estimate unchanged.
## Render set
12 full-resolution 1600x1080 images. Cullom street, corner, rear alley and rooftop views updated; unaffected Oakley, aerial, full context, rear elevated and curb transition views retained; three address-focused frontage views added.
## Source qualifications
Address-matched Redfin/Realtor listing photographs are recorded with source URLs, byte counts, dimensions and SHA-256. They establish visible features only in each photograph, not present-day survey conditions. Some photos are interiors and are not used to claim exterior details. 2320 W Cullom street-view request failed 403. 4310 N Oakley new Street View request also failed earlier; existing R15 frame interpretation remains unverified.
## Coordination holds unchanged
TOTO exact 3D RFA extraction still queued/not_started at last check; 2D DXF is not 3D geometry. Bath 2/W206 toilet, operable glazing, faucet and mirror interfaces; primary shower 62.868in drawn footprint vs 72in annotation; Sensori hydraulic capacity/sequencing/backing/rough-ins; rear stair landing/powder-wall/framing/headroom; H3 roof enclosure 3-1/16in threshold; guard/glazing engineering; countertop/millwork/fixture supports require owner/architect/engineer/manufacturer/field confirmation. No approval inferred.
PL-R03 selections, live finish database and $17,832 Brizo estimate unchanged. No purchase or vendor release.
Qualified design-development/visualization release only; not a survey, civil, permit, construction, installation or procurement release.
Predecessor BL-R17 archive: https://drive.google.com/file/d/1PBbvheJZpcsA3rsodD_0PAJJMRa7nw5t/view?usp=drivesdk. Standalone BL-R17 native: https://drive.google.com/file/d/10No4Nb5aojTFmNo37GJzbZGq6dd0XAk_/view?usp=drivesdk.
"""
(O/'README_FINAL_R18.md').write_text(readme,encoding='utf8')
(O/'COORDINATION_R18.md').write_text("""# R18 coordination and limitation register
No architectural/plumbing coordination hold was cleared by this neighborhood update. Keep R17/R16 holds in force:
1. TOTO: queued family.open operation b00581fe-e4b2-4238-b1f8-1564089aa5e7; status queued/not_started at last known check. Do not duplicate. No exact RFA/3D geometry recovered; AP DXF is 2D.
2. Bath 2/W206: obtain approved toilet relocation and verified operable sash/clearance; do not place wall faucet/mirror on operable glazing or imply approval.
3. Primary shower: 62.868in drawn footprint conflicts with 72in note; architect to resolve authoritative dimension, no model stretch.
4. Sensori: manufacturer hydraulic/flow and simultaneous 6.5gpm sequencing, rough-ins and backing need manufacturer/MEP/engineer.
5. Rear stair/powder wall: resolve landing, powder wall, framing and headroom via architectural/structural coordination.
6. H3 roof enclosure: 3-1/16in threshold transition; obtain actual section/floor elevation and accessible transition design.
7. Guards/glazing: engineer final attachment, edge/support and glass details; schematic model is not an engineered installation.
8. Countertop/millwork/fixtures: fabricator/manufacturer approved cutouts, support, blocking, rough-in and installation interface.
R18 additions are contextual interpretation, not survey measured. Address-specific listing photos support only visible photographed features. 2316 pergola location and dimensions are interpreted. Some wall elevations remain generic due absent exterior evidence. No unsupported fences/garage geometry were added.
""",encoding='utf8')
files={N['file']:O/N['file']}
for n in ['README_FINAL_R18.md','COORDINATION_R18.md','R18_build_receipt.json','R18_validation.json','neighbor_photo_retrieval.json','neighbor_contact.jpg']:
 files[n]=O/n
for p in imgs:files['inspection/'+p.name]=p
for p in sorted((O/'neighbor_photos').glob('*')):files['sources/address_photos/'+p.name]=p
# Original survey exhibit and page render.
files['sources/G0.4_Block_Survey.pdf']=R17/'address_photos'/'G0.4_Block_Survey.pdf'
files['sources/G0.4_page_01.png']=R17/'G0.4_page_01.png'
for n in ['R17_SOURCE_REGISTER.md','R17_build_receipt.json','R17_validation.json','address_photo_retrieval.json','R17_package_verification.json','README_FINAL_R17.md','COORDINATION_R17.md']:
 files['sources/R17/'+n]=R17/n
for n in ['R16_build_receipt.json','R16_validation.json','R16_HARDSCAPE_GEOMETRY.json','R16_municipal_local.json','README_FINAL_R16.md','COORDINATION_R16.md']:
 files['sources/R16/'+n]=R16/n
for n in ['R15_final_receipt.json','R15_final_validation.json','COORDINATION_R15.md']:
 files['sources/R15/'+n]=R15/n
manifest={n:sha(p) for n,p in files.items()}
z=O/'Cullom_Phase1_R18_Adjacent_Context_Release.zip';assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for n,p in files.items():a.write(p,n)
 a.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'file':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'native_bytes':N['bytes'],'renders':len(imgs),'crc_pass':True,'hashes_pass':True,'manifested_files':len(manifest)}
(O/'R18_package_verification.json').write_text(json.dumps(r,indent=2));print(r,flush=True)

