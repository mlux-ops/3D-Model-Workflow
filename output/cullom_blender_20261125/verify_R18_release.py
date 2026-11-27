import bpy,pathlib,json,hashlib,math
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';N=json.load(open(O/'R18_build_receipt.json'));f=O/N['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==N['sha256']
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');bpy.context.window.scene=S;root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'));ctx={o.name for o in root.all_objects};arch=[o for o in S.objects if o.name not in ctx];legacy=next(s for s in bpy.data.scenes if s.name.startswith('02 | Legacy Nov22'))
assert sum(o.type=='MESH' for o in arch)==699 and len(legacy.objects)==4158
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
assert len(next(c for c in root.children if c.name.startswith('17 | R18')).objects)==5
assert len(next(c for c in root.children if c.name.startswith('18 | R18')).objects)==2
issues=[]
for o in root.all_objects:
 if o.type!='MESH':continue
 if not len(o.data.vertices) or any(not math.isfinite(x) for v in o.data.vertices for x in v.co):issues.append([o.name,'empty/nonfinite'])
 if any(p.area<1e-11 or p.material_index>=len(o.data.materials) for p in o.data.polygons):issues.append([o.name,'face/material'])
assert not issues
bpy.ops.wm.open_mainfile(filepath=str(f));S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
assert sum(o.type=='MESH' for o in S.objects if o.name not in {x.name for x in root.all_objects})==699
assert len([i for i in bpy.data.images if i.source=='FILE' and i.packed_file])==29 and not bpy.data.libraries
(O/'R18_validation.json').write_text(json.dumps({'pass':True,'native_sha256':N['sha256'],'architectural_meshes':699,'legacy_objects':4158,'context_meshes':sum(o.type=='MESH' for o in root.all_objects),'context_collections':len(root.children),'packed_images':29,'external_libraries':0,'new_features':N['new_features'],'window_refinements':N.get('window_refinements',[]),'inspection_views':len(list((O/'inspection').glob('*.png'))),'geometry_issues':issues},indent=2))
print('R18 REOPEN PASS',N['sha256'],flush=True)

