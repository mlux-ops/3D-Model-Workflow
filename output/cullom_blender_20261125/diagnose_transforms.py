import bpy,json,pathlib,collections,numpy as np
from mathutils import Matrix
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R01'
R=json.loads((O/'conversion_receipt.json').read_text(encoding='utf8'))
S=bpy.context.scene;V=bpy.context.view_layer
def check(label):
 V.update()
 out=collections.defaultdict(list)
 for r in R['mesh_instances']:
  ob=bpy.data.objects[r['object']]
  err=float(np.max(np.abs(np.array(ob.matrix_world)-np.array(r['matrix']))))
  if err>2e-5:out[r['disposition']].append((err,ob.name))
 print(label, {k:(len(v),sorted(v,reverse=True)[:3]) for k,v in out.items()},flush=True)
check('ACTIVE')
for l in V.layer_collection.children:l.exclude=False
V.update();check('ALL ENABLED')
root=[]
for ob in bpy.data.objects:
 if ob.type=='MESH' and 'source_path' in ob:
  b=json.loads(ob['source_bounds_m_json']);p=ob['source_path'].split('/')[1] if '/' in ob['source_path'] else 'root'
  root.append([p,ob['source_instance_name'],ob['source_tag'],ob['review_disposition'],b,ob.name])
groups=collections.defaultdict(list)
for r in root:groups[r[0]].append(r)
for k,rr in groups.items():
 a=np.array([r[4] for r in rr]); print('ROOT',k, len(rr),collections.Counter(r[3] for r in rr),np.round(np.array([a[:,0,:].min(0),a[:,1,:].max(0)])/.3048,2).tolist(),rr[0][1:3],flush=True)
print('COLLECTIONS',[(c.name,len(c.objects)) for c in S.collection.children],flush=True)

