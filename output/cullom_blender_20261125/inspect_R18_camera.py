import bpy,json,pathlib,numpy as np
from mathutils import Vector
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';Q=json.loads((P/'delivery_CONTEXT_R01'/'CONTEXT_GEOMETRY_R01.json').read_text());S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'));base={r['id']:r for r in Q['buildings']};byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None}
for i in [569016,569077,567176,567189]:
 r=base[i];c=np.mean([v for f in r['footprint'] for v in f['outer']],axis=0);fd=np.array([-1 if c[0]>0 else 1,0.]) if 'CULLOM' in r['address'] else np.array([0.,-1 if c[1]>0 else 1]);print(i,r['address'],'center',c,'fd',fd,'bounds',byid[i].bound_box[:])
cam=S.objects['R18 CTX | 12 Cullom remaining address properties'];print('cam',cam.location[:], 'rot',cam.rotation_euler[:])

