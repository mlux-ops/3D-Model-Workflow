import pathlib,json,hashlib,zipfile,shutil
from PIL import Image
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R12';B=P/'delivery_R11'
N=json.loads((O/'R12_refinement_receipt.json').read_text());V=json.loads((O/'R12_reopen_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert V['pass'] and not V['issues'] and sha(O/N['file'])==N['sha256']==V['sha256']
imgs=sorted((O/'inspection').glob('*.png'));assert len(imgs)==23 and set(p.stem for p in imgs)==set(N['cameras'])
diags=sorted((O/'diagnostics').glob('*.png'));assert len(diags)==2
for p in imgs+diags:
 with Image.open(p) as im:assert im.size==((1600,1080) if p in imgs else (1400,1100));im.verify()
 if p in imgs:assert sha(p)==sha(B/'inspection'/p.name)
shutil.copy2(B/'COORDINATION_REGISTER_R11.md',O/'COORDINATION_REGISTER_R11.md')
(O/'VISUAL_REVIEW_R12.md').write_text("""Both actual Blender plan diagnostics visually reviewed. A shows original right bowl; B shows the rigidly relocated right bowl and corresponding cutout, with unchanged left bowl, vanity perimeter, window and partitions. Both show the held WC proxy only for coordination, not as approved installation. B shows no apparent countertop/bowl displacement defect. The diagnostic does not depict physical faucet/mirror solids: their nominal wire envelopes are editable in the hidden option. Reopened mesh checks confirm 42.157 in vanity-to-WC plan bounding-box separation (not usable aisle or fixture clearance), 6.6415 in translation, 0.88 in mirror jamb gap and 5.88 in trim gap. Actual tilt sash sweep, finish jamb, rough-in, mounting and water delivery unproved. Default scene unchanged; 23 R11 inspection images byte-identical. Validation initially encountered stale hidden-object world transforms; enabling ancestors temporarily in memory established actual rigid transform and exact shared basin mesh. No diagnostic state saved. Other six new option signatures and all 692 prior mesh signatures passed. TOTO family-open remains queued/not started. No additional supported default geometry change established.
""",encoding='utf8')
(O/'README_RELEASE.md').write_text("""# Cullom BL-R12 | Final qualified coordination release
Open the editable native Blender 5.3 model. Reduced Nov25 Phase 1 scene and separate Nov22 legacy scene. 28 packed source textures, no external Blender libraries. R11 default geometry unchanged. 699 mesh objects including seven new hidden Bath 2 Option B objects; 10 exact Kohler instances including the alternate shared basin; 2038 legacy mesh instances. Independent reopen passed zero issues.
23 full-resolution R11 inspection views retained byte-identically. Two additional actual-model diagnostics show A original and B shifted basin/cutout with held toilet proxy. Not approved installation. Refer to COORDINATION_ADDENDUM_R12.md for toggling the alternative and COORDINATION_REGISTER_R11.md for the controlling source decisions. To show held WC for review, enable R09 coordination parent and WC child and clear individual objects' hide_render flags temporarily. Do not save that as default geometry. Wire witnesses are not exact fixture meshes or installed heights.
R12 preserves all existing materials, lighting, source geometry and PL-R03 selections. $17,832 Brizo trade estimate unchanged; no orders or release. Exact TOTO extraction unexecuted. Rear landing/framing/guards, roof threshold, Bath2 glazing/rough/clearances, primary shower/Sensori remain held. No construction, permit or procurement approval.
R11 predecessor: https://drive.google.com/file/d/1qbIyRuzXE3RXiWlSqr0KlV-YZ3N3HE7N/view?usp=drivesdk
""",encoding='utf8')
(O/'RENDER_PROVENANCE.json').write_text(json.dumps({p.relative_to(O).as_posix():{'source':'R11 byte-identical' if p in imgs else 'R12 diagnostic actual native model','sha256':sha(p)} for p in imgs+diags},indent=2),encoding='utf8')
files=[O/N['file'],*[O/n for n in ['README_RELEASE.md','COORDINATION_REGISTER_R11.md','COORDINATION_ADDENDUM_R12.md','BATH2_OPTION_GEOMETRY_R12.json','R12_refinement_receipt.json','R12_reopen_validation.json','R12_preservation_signatures.json','VISUAL_REVIEW_R12.md','RENDER_PROVENANCE.json']],*imgs,*diags]
manifest={p.relative_to(O).as_posix():sha(p) for p in files}
(O/'SHA256_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
z=O/'Cullom_Phase1_R12_Final_Coordination_Release.zip'
assert not z.exists()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for p in files+[O/'SHA256_MANIFEST.json']:a.write(p,p.relative_to(O))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None and set(a.namelist())==set(manifest)|{'SHA256_MANIFEST.json'}
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
r={'archive':z.name,'bytes':z.stat().st_size,'sha256':sha(z),'members':len(files)+1,'native_sha256':N['sha256'],'inspection_count':23,'diagnostics_count':2,'crc_pass':True,'member_hashes_pass':True,'native_reopen_pass':True}
(O/'R12_package_verification.json').write_text(json.dumps(r,indent=2),encoding='utf8');print(json.dumps(r,indent=2))

