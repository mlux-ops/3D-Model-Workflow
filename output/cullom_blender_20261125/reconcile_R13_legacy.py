import bpy,pathlib,json,hashlib,struct,numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R01';B=P/'delivery_R12'
N=json.loads((O/'R13_build_receipt.json').read_text())
def signature(s):
 out={}
 for o in s.objects:
  h=hashlib.sha256()
  h.update(str((o.type,o.parent.name if o.parent else None,o.hide_render,o.hide_viewport,sorted(c.name for c in o.users_collection))).encode())
  h.update(np.asarray(o.matrix_basis,dtype='<f8').tobytes())
  if o.type=='MESH':
   m=o.data;h.update(np.asarray([v.co[:] for v in m.vertices],dtype='<f4').tobytes())
   for po in m.polygons:
    h.update(struct.pack('<II',len(po.vertices),po.material_index));h.update(np.asarray(po.vertices[:],dtype='<i4').tobytes())
   for e in m.edges:h.update(np.asarray(e.vertices[:],dtype='<i4').tobytes())
   for uv in m.uv_layers:
    h.update(uv.name.encode());h.update(np.asarray([d.uv[:] for d in uv.data],dtype='<f4').tobytes())
   h.update(json.dumps([m.name if m else None for m in o.data.materials]).encode())
  out[o.name]=h.hexdigest()
 return out
s=bpy.data.scenes[N['legacy']];a=signature(s);ac=sum(o.type=='MESH' for o in s.objects)
bpy.ops.wm.open_mainfile(filepath=str(O/N['file']))
s=bpy.data.scenes[N['legacy']];b=signature(s);bc=sum(o.type=='MESH' for o in s.objects)
r={'source_mesh_count':ac,'successor_mesh_count':bc,'source_all_objects':len(a),'successor_all_objects':len(b),'changed':[k for k in a if a[k]!=b.get(k)],'added':sorted(set(b)-set(a)),'source_sha256':N['source_R12_sha256'],'successor_sha256':N['sha256'],'note':'Previous 2038 was original source mesh-instance count, not complete legacy scene total. Direct R12/R13 comparison is the correct preservation test.'}
r['pass']=not(r['changed'] or r['added']) and ac==bc
(O/'R13_legacy_reconciliation.json').write_text(json.dumps(r,indent=2));print(r,flush=True);assert r['pass']

