import bpy,json,hashlib
from pathlib import Path
p=Path(bpy.data.filepath).resolve(); out=p.parent/'R26_SCENE_VISIBILITY_QA.json'
def find(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  f=find(ch,name)
  if f:return f
 return None
A='PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'; B='PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'
checks={}
for n,expected in [('R20 | Final property - Phase 2 Garage Option A',('A',)),('R20 | Final property - Phase 2 Garage Option B',('B',)),('R22 | Final property - Garage Option A axis corrected',('A',)),('R22 | Final property - Garage Option B axis corrected',('B',)),('R26 | Coordinated site aerial - Garage Option A',('A',)),('R26 | Coordinated site aerial - Garage Option B',('B',)),('R26 | Coordinated site plan - Garage Option A',('A',)),('R26 | Coordinated site plan - Garage Option B',('B',))]:
 s=bpy.data.scenes[n]; layer=s.view_layers[0].layer_collection; la=find(layer,A); lb=find(layer,B); va=bool(la and not la.exclude); vb=bool(lb and not lb.exclude); checks[n]={'A_visible':va,'B_visible':vb,'pass':(va and not vb) if expected==('A',) else (vb and not va)}
report={'file':str(p),'checks':checks,'pass':all(x['pass'] for x in checks.values())}
out.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2));
if not report['pass']: raise RuntimeError('Garage scene visibility audit failed')
