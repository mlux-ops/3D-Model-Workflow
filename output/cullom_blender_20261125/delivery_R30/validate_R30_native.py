import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).resolve(); out=p.parent/'R30_NATIVE_QA_R01.json'
def find(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  f=find(ch,name)
  if f:return f
 return None
A='PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'; B='PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'
required=['01 | Phase1 Nov25 - R18 extended adjacent context','R26 | Coordinated site aerial - Garage Option A','R26 | Coordinated site aerial - Garage Option B','R26 | Coordinated site plan - Garage Option A','R26 | Coordinated site plan - Garage Option B','R28 | Cullom street facade - existing camera','R28 | Oakley frontage - existing camera','R28 | Rear alley relationship - existing camera','R28 | Rooftop terrace relationship - existing camera','R29 | Lower level interior cutaway','R29 | First floor interior cutaway','R29 | Second floor interior cutaway','R29 | Roof interior cutaway']
missing=[n for n in required if bpy.data.scenes.get(n) is None]
checks={}
for n,expected in [('R26 | Coordinated site aerial - Garage Option A','A'),('R26 | Coordinated site aerial - Garage Option B','B'),('R26 | Coordinated site plan - Garage Option A','A'),('R26 | Coordinated site plan - Garage Option B','B')]:
 s=bpy.data.scenes[n]; la=find(s.view_layers[0].layer_collection,A); lb=find(s.view_layers[0].layer_collection,B); va=bool(la and not la.exclude); vb=bool(lb and not lb.exclude); checks[n]={'A_visible':va,'B_visible':vb,'pass':(va and not vb) if expected=='A' else (vb and not va)}
phase=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; phaseA=any(c.name==A for c in phase.collection.children); phaseB=any(c.name==B for c in phase.collection.children)
report={'file':str(p),'scenes':len(bpy.data.scenes),'objects':len(bpy.data.objects),'meshes':sum(o.type=='MESH' for o in bpy.data.objects),'materials':len(bpy.data.materials),'file_images':sum(i.source=='FILE' for i in bpy.data.images),'packed_file_images':sum(i.source=='FILE' and bool(i.packed_file) for i in bpy.data.images),'external_libraries':len(bpy.data.libraries),'unlinked_objects':sum(not o.users_collection for o in bpy.data.objects),'missing_required_scenes':missing,'phase1_excludes_garages':not phaseA and not phaseB,'garage_visibility_checks':checks,'garage_A_slab_dims_ft':[round(x*3.280839895,3) for x in next(o for o in bpy.data.collections[A].objects if o.type=='MESH' and 'floor slab' in o.name).dimensions],'garage_B_slab_dims_ft':[round(x*3.280839895,3) for x in next(o for o in bpy.data.collections[B].objects if o.type=='MESH' and 'floor slab' in o.name).dimensions]}
report['pass']=not missing and report['phase1_excludes_garages'] and all(x['pass'] for x in checks.values()) and report['file_images']==report['packed_file_images'] and report['external_libraries']==0 and report['unlinked_objects']==0
out.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2));
if not report['pass']:raise RuntimeError('R30 native QA failed')
