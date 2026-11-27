import pathlib,json,hashlib,zipfile
from PIL import Image
P=pathlib.Path(__file__).parent;O=P/'delivery_R10';N=json.loads((O/'R10_refinement_receipt.json').read_text());V=json.loads((O/'R10_reopen_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert V['pass'] and sha(O/N['file'])==N['sha256']==V['sha256']
imgs=sorted((O/'inspection').glob('*.png'));assert len(imgs)==23
for p in imgs:
 with Image.open(p) as im:assert im.size==(1600,1080);im.verify()
(O/'README_RELEASE.md').write_text('# Cullom BL-R10 | Design-development review release\n\nOpen the native .blend in Blender 5.3. All 28 source textures packed; no external libraries. Active scene is Nov25 Phase1; legacy Nov22 scene is reference only. 23 inspection views: 21 pixel-identical carryovers from R09 (only hidden UVs changed), two rerendered R10 cameras. Visual studies are not construction or procurement approval.\n\n## Coordination holds\n'+'\n'.join('- '+s for s in N['remaining_holds'])+'\n\n## Pricing\nPL-R03 live readback: 49 eligible Brizo rows, MSRP $35,664, estimated trade $17,832, no quote/order/release. Known partial merchandise $22,810.85 including non-Brizo MSRP; historical $15,365 allowance not scope-matched.\n',encoding='utf8')
files=[O/N['file'],O/'README_RELEASE.md',O/'R10_refinement_receipt.json',O/'R10_reopen_validation.json',*imgs,O/'R10_revised_views.jpg']
manifest={str(p.relative_to(O)).replace('\\','/'):sha(p) for p in files}
(O/'SHA256_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
z=O/'Cullom_Phase1_R10_Review_Package.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as a:
 for p in files+[O/'SHA256_MANIFEST.json']:a.write(p,p.relative_to(O))
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None
 for n,h in manifest.items():assert hashlib.sha256(a.read(n)).hexdigest()==h
print(z,z.stat().st_size,sha(z),len(files)+1)

