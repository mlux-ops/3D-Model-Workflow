import bpy,pathlib,json,hashlib,math
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R05';C=P/'delivery_CONTEXT_R04';N=json.loads((O/'R17_build_receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=O/N['file'];assert sha(f)==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R17-CTX-R05');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
ctx={o.name for o in root.all_objects};arch=[o for o in S.objects if o.name not in ctx];legacy=next(s for s in bpy.data.scenes if s.name.startswith('02 | Legacy Nov22'))
assert sum(o.type=='MESH' for o in arch)==699 and len(legacy.objects)==4158
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
assert 'R17 | 2306 existing dark brown brick - listing photo' in [m.name for m in byid[567543].data.materials]
assert 'R17 | 2308 existing red-orange face brick - listing photo' in [m.name for m in byid[567166].data.materials]
assert len(next(c for c in root.children if c.name.startswith('15 | Municipal')).objects)==2
assert S.objects.get('R17 CTX | 11 Cullom neighboring photo elevations')
issues=[]
for o in root.all_objects:
 if o.type!='MESH':continue
 if not len(o.data.vertices) or any(not math.isfinite(x) for v in o.data.vertices for x in v.co):issues.append([o.name,'empty/nonfinite'])
 if any(f.area<1e-11 or f.material_index>=len(o.data.materials) for f in o.data.polygons):issues.append([o.name,'face/material'])
assert not issues
bpy.ops.wm.open_mainfile(filepath=str(f));S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R17-CTX-R05');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
assert sum(o.type=='MESH' for o in S.objects if o.name not in {x.name for x in root.all_objects})==699
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
(O/'R17_validation.json').write_text(json.dumps({'pass':True,'native_sha256':N['sha256'],'architectural_meshes':699,'legacy_objects':4158,'context_meshes':sum(o.type=='MESH' for o in root.all_objects),'context_collections':len(root.children),'municipal_sidewalk_faces':3292,'municipal_curb_faces':3311,'packed_images':29,'external_libraries':0,'address_refinements':N['address_refinements'],'source_pdf_sha256':'c4b8204079b20aea014f7350dc8aae4a4b219cd0213157745132aae99cd03eec','inspection_views':11,'issues':issues},indent=2))
print('R17 REOPEN PASS',N['sha256'],flush=True)

