import bpy,json
from mathutils import Vector
s=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; bpy.context.window.scene=s; bpy.context.view_layer.update()
out={'collections':[],'objects':[]}
for c in bpy.data.collections:
 if any(k in c.name.lower() for k in ['roof','stair','wall','opening','doghouse','enclosure']):
  objs=list(c.objects); out['collections'].append({'name':c.name,'objects':len(objs),'sample':[o.name for o in objs[:20]]})
for o in bpy.data.objects:
 if any(k in o.name.lower() for k in ['doghouse','roof enclosure','roof stair','helix','stair flight','tread','riser','W104 |','W108 |','W113 |']):
  bb=[o.matrix_world @ Vector(v) for v in o.bound_box] if o.type=='MESH' else []
  if bb:
   mn=[min(v[i] for v in bb) for i in range(3)]; mx=[max(v[i] for v in bb) for i in range(3)]
  else: mn=mx=None
  out['objects'].append({'name':o.name,'type':o.type,'dims':[round(x,4) for x in o.dimensions],'loc':[round(x,4) for x in o.matrix_world.translation],'min':mn,'max':mx,'collections':[c.name for c in o.users_collection],'parent':o.parent.name if o.parent else None,'props':{k:o[k] for k in o.keys() if k not in ['_RNA_UI']}})
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\inspection_R32_source_sync_20261126\R32_STAIR_ROOF_GEOMETRY.json';open(p,'w').write(json.dumps(out,indent=2));print('collections',len(out['collections']),'objects',len(out['objects'])); print(json.dumps(out,indent=2)[:30000])
