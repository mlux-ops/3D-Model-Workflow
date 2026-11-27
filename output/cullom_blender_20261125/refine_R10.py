import bpy, json, pathlib, hashlib, math, shutil
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R10'; O.mkdir(exist_ok=True)
N=json.loads((P/'delivery_R09'/'R09_refinement_receipt.json').read_text()); src=P/'delivery_R09'/N['file']
assert hashlib.sha256(src.read_bytes()).hexdigest()==N['sha256']
S=bpy.data.scenes[N['scene']]; L=bpy.data.scenes[N['legacy']]
bpy.context.window.scene=S; S.name='01 | Phase1 Nov25 - R10 coordinated design development'
IN=.0254; changes=[]
# The only R09 technical failures are missing UVs on two hidden alternate proxy meshes.
# Copy their data so no original TOTO proxy or legacy material/mesh is modified.
for ob in S.objects:
 if not ob.name.startswith('R09 | Bath2 alternate |') or ob.type!='MESH':continue
 if not ob.data.uv_layers:
  ob.data=ob.data.copy();m=ob.data;uv=m.uv_layers.new(name='R10 dimensional proxy planar UV')
  for p in m.polygons:
   n=p.normal
   for i in p.loop_indices:
    v=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(v.x,v.y) if abs(n.z)>.5 else (v.x,v.z) if abs(n.y)>.5 else (v.y,v.z)
  changes.append({'class':'UV repair, isolated hidden option','object':ob.name,'faces':len(m.polygons)})
# Existing source study geometry is retained. More useful perspectives for inspecting the visible work.
cams=N['cameras'].copy()
def camera(key,pos,target,lens):
 ob=S.objects[cams[key]];ob.location=Vector(pos)*IN;ob.rotation_euler=(Vector(target)*IN-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.lens=lens;ob.data.clip_start=.015
 changes.append({'class':'camera correction','camera':key,'position_in':pos,'target_in':target,'lens':lens})
# R09 shower cropped ceiling hardware. Reframe from south-west corner inside drawn enclosure.
camera('21_PrimaryShower',(198.5,301.5,238),(232,334,250),12.5)
# A slightly lower/wider vanity perspective exposes basin and fitting relation.
camera('07_HallBath',(538,137,243),(510,67,228),18)
# Roof and threshold documentation: use actual witness positions rather than fabricated opening.
# No speculative geometry, no movement to architectural envelope or fixture mounting.
S['revision']='BL-R10';S['inspection_cameras']=json.dumps(cams);S['scope']='Nov25 Phase1 coordinated visualization and editable design-development study; exact Kohler OBJ; TOTO and Brizo dimensioned proxies; source holds retained. Not construction, engineering, installation or procurement release.'
holds=N['remaining_holds'].copy()
holds += ['R10: UV repair on hidden Bath2 alternative; no approved movement or installation.','R10: TOTO family request b00581fe-e4b2-4238-b1f8-1564089aa5e7 still queued, transaction not started; no exact mesh.','R10: Bath2 W206 interferes with wall faucets and mirrors. No fittings mounted on window.','R10: rear landing/roof threshold geometry cannot be approved from available source.']
t=bpy.data.texts.new('R10 | Release register');t.write(json.dumps({'revision':'BL-R10','source_R09':N['sha256'],'changes':changes,'holds':holds,'pricing':'Current live readback 104 rows; 49 active Brizo rows $35,664 MSRP / $17,832 trade estimate; no actual quote or release entries.'},indent=2))
S.camera=S.objects[cams['01_Exterior']];S.render.filepath='//inspection/'
bpy.context.view_layer.update();bpy.ops.file.pack_all()
dest=O/'Cullom_Phase1_Refined_R10.blend';assert not dest.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
R={'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_R09_sha256':N['sha256'],'scene':S.name,'legacy':L.name,'changes':changes,'cameras':cams,'remaining_holds':holds}
(O/'R10_refinement_receipt.json').write_text(json.dumps(R,indent=2))
# Reuse all visually unchanged R09 images only; the two changed cameras rerender separately from saved file.
rd=O/'inspection';rd.mkdir(exist_ok=True)
for key in cams:
 if key not in ('21_PrimaryShower','07_HallBath'):shutil.copy2(P/'delivery_R09'/'inspection'/(key+'.png'),rd/(key+'.png'))
print('R10 SAVED',dest.stat().st_size,R['sha256'],changes,flush=True)

