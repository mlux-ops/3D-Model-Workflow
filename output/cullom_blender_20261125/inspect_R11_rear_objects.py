import bpy,numpy as np,json,pathlib
P=pathlib.Path(__file__).resolve().parent
N=json.loads((P/'delivery_R10/R10_refinement_receipt.json').read_text());S=bpy.data.scenes[N['scene']];bpy.context.window.scene=S;bpy.context.view_layer.update()
for o in S.objects:
 if o.type!='MESH' or o.hide_render or any(c.hide_render for c in o.users_collection):continue
 v=np.empty(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);m=np.array(o.matrix_world);q=(v@m[:3,:3].T+m[:3,3])/.0254;lo=q.min(0);hi=q.max(0)
 if np.all(hi>[630.88,299.542,0]) and np.all(lo<[732.7,339.538,170]) and not o.name.startswith(('R07 | Rear stair','P1_1F | wall assemblies','P1_LL | wall assemblies','P1_1F | finished slab')):
  print(o.name,lo.round(3),hi.round(3))
print('SLAB MATS',[(m.name,list(m.get('source_uv_scale_per_in',[.025,.025]))) for m in S.objects['P1_1F | finished slab and underside'].data.materials])

