import bpy,pathlib,json,hashlib,struct
import numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R02'
N=json.loads((O/'R14_final_receipt.json').read_text()); B=json.loads((O/'R14_build_receipt.json').read_text());V=json.loads((O/'R14_reopen_validation.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(O/B['file'])==B['sha256']==V['sha256'] and V['pass']
# Reuse the established object fingerprint function without re-running the earlier audits.
code=(P/'verify_render_R14.py').read_text();exec(code[code.index('def sig(o):'):code.index('issues=[]')])
def snapshot():
 s=bpy.data.scenes[N['scene']]
 return {o.name:sig(o) for o in s.objects}
a=snapshot();bpy.ops.wm.open_mainfile(filepath=str(O/N['file']))
assert sha(O/N['file'])==N['sha256']
b=snapshot();assert set(a)==set(b)
changed=sorted(k for k in a if a[k]!=b[k])
expected=sorted(N['cameras'][k] for k in N['camera_refinements'])
assert changed==expected,(changed,expected)
imgs=[i for i in bpy.data.images if i.source=='FILE'];assert len(imgs)==29 and all(i.packed_file for i in imgs) and not bpy.data.libraries
r={'pass':True,'sha256':N['sha256'],'base_reopen_validation':V,'unchanged_objects':len(a)-len(changed),'changed_cameras':changed,'packed_images':29,'external_libraries':0}
(O/'R14_final_validation.json').write_text(json.dumps(r,indent=2));print('R14 FINAL REOPEN PASS',r['sha256'],changed,flush=True)

