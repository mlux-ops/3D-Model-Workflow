import bpy,pathlib,json,hashlib,numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R01'
N=json.loads((O/'R13_final_receipt.json').read_text());B=json.loads((O/'R13_build_receipt.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshots():
 s=bpy.data.scenes[N['scene']]
 out={}
 for o in s.objects:
  if o.type=='CAMERA':continue
  h=hashlib.sha256();h.update(str((o.type,o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode());h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
  if o.type=='MESH':
   m=o.data;h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
   for f in m.polygons:h.update(str((tuple(f.vertices),f.material_index)).encode())
   for uv in m.uv_layers:h.update(np.asarray([u.uv[:] for u in uv.data],dtype='<f4').tobytes())
   h.update(str([m.name for m in m.materials]).encode())
  out[o.name]=h.hexdigest()
 return out
assert sha(O/B['file'])==B['sha256']
a=snapshots()
bpy.ops.wm.open_mainfile(filepath=str(O/N['file']))
assert sha(O/N['file'])==N['sha256']
b=snapshots();assert a==b
s=bpy.data.scenes[N['scene']];images=[i for i in bpy.data.images if i.source=='FILE'];assert len(images)==29 and all(i.packed_file for i in images) and not bpy.data.libraries
r={'pass':True,'sha256':N['sha256'],'base_validation':json.loads((O/'R13_reopen_validation.json').read_text()),'unchanged_non_camera_objects':len(a),'packed_images':29,'external_libraries':0,'camera_changes':N['camera_refinements']}
(O/'R13_final_validation.json').write_text(json.dumps(r,indent=2));print('FINAL REOPEN PASS',len(a),N['sha256'])

