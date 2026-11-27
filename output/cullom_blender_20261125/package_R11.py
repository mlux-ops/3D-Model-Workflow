import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R11';N=json.loads((O/'R11_refinement_receipt.json').read_text());V=json.loads((O/'R11_reopen_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert V['pass'] and not V['issues'] and sha(O/N['file'])==N['sha256']==V['sha256']
imgs=sorted((O/'inspection').glob('*.png'));assert len(imgs)==23
assert set(p.stem for p in imgs)==set(N['cameras'])
provenance={}
for p in imgs:
    with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
    old=P/'delivery_R10'/'inspection'/p.name
    unchanged=p.stem not in N['render_updates']
    if unchanged:assert sha(p)==sha(old)
    provenance[p.name]={'source_revision':'R10 carryover' if unchanged else 'R11 rerender','sha256':sha(p)}
(O/'RENDER_PROVENANCE.json').write_text(json.dumps(provenance,indent=2),encoding='utf8')
(O/'VISUAL_REVIEW_R11.md').write_text("""# R11 changed-view inspection
All four R11 views reviewed visually in the current session. 01 Exterior: coherent preserved exterior massing, window and cladding representation. 05 Living: preserved furniture, materials and composition. 10 1F Cutaway: preserved room, floor and circulation organization. 20 Rear Stair: extension of slab void visible compared with R10; transverse lower-level partition and end-wall/threshold interface remain visible, not a verified continuous clear travel path. Source wall geometry retained; no structural, headroom, exit, landing or guard approval. The existing schematic guard panels remain non-engineered. No further source-supported visible correction established. See consolidated coordination register C-01/C-02. Other 19 views are exact R10 file-byte carryovers, verified by hash. This is a coordination inspection, not a photorealistic presentation or approved construction drawing.
""",encoding='utf8')
(O/'README_RELEASE.md').write_text("""# Cullom BL-R11 | Qualified design-development coordination release
Open Cullom_Phase1_Refined_R11.blend in Blender 5.3. Current Nov25 Phase 1 scene and separate Nov22 legacy reference scene. 28 original textures packed; zero external Blender libraries. Nine exact Kohler instances, dimensional TOTO and Brizo proxies, 686 preserved current-scene mesh signatures, 2038 legacy mesh instances. Independent reopen passed with zero technical issues.
R11 extends the rear stair slab opening by 13.82 inches (3.838505 SF) to A102 line 148, corroborated by S-101. Retains source walls, levels, stairs and finishes. Five hidden wire witnesses document unresolved options; do not enable as installation geometry. See COORDINATION_REGISTER_R11.md, R11_geometry.json, VISUAL_REVIEW_R11.md and R11_reopen_validation.json.
23 inspection renders: four rerendered R11 views, 19 byte-identical R10 carryovers. R11_updated_views.jpg is a review contact sheet, not a replacement for full-resolution renders. Render provenance and hashes included. R11_supplementary_source_review.json is a record of failed mapped-drive reads, NOT the successful Drive source extraction; exact source IDs and hashes from the successful recovery are in the coordination register.
TOTO native extraction remains queued; no exact TOTO mesh claim. Bath 2 nominal WC alternative and mirror conflict witnesses remain hidden/unapproved. Rear landing, guard, roof threshold, shower geometry, substrate and Sensori installation held. No architectural, engineering, installation or procurement approval.
PL-R03 pricing preserved: $35,664 Brizo MSRP, $17,832 estimated trade; no actual quotes, orders or releases. $22,810.85 partial merchandise estimate, not installed cost. No sheet changes.
Previous R10 package preserved: https://drive.google.com/file/d/10PQGvt-QMGG1BBc5vfzkli8_oq2rbgrn/view?usp=drivesdk
""",encoding='utf8')
files=[O/N['file'],O/'README_RELEASE.md',O/'COORDINATION_REGISTER_R11.md',O/'VISUAL_REVIEW_R11.md',O/'RENDER_PROVENANCE.json',O/'R11_geometry.json',O/'R11_refinement_receipt.json',O/'R11_reopen_validation.json',O/'R11_mesh_signature_baseline.json',O/'R11_supplementary_source_review.json',O/'R11_updated_views.jpg',*imgs]
manifest={p.relative_to(O).as_posix():sha(p) for p in files}
(O/'SHA256_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
z=O/'Cullom_Phase1_R11_Coordination_Release.zip'
assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
    for p in files+[O/'SHA256_MANIFEST.json']:a.write(p,p.relative_to(O))
with zipfile.ZipFile(z) as a:
    assert a.testzip() is None
    assert set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
    assert json.loads(a.read('SHA256_MANIFEST.json'))==manifest
    for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'archive':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'render_count':23,'rerendered':N['render_updates'],'carryover_count':19,'crc_pass':True,'member_hashes_pass':True,'native_reopen_pass':True}
(O/'R11_package_verification.json').write_text(json.dumps(r,indent=2),encoding='utf8')
print(json.dumps(r,indent=2))

