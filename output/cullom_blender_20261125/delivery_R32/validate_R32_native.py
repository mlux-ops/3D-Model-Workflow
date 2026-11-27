import bpy,json
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).resolve(); out=p.parent/'R32_NATIVE_QA_R01.json'
def find(l,n):
 if l is None:return None
 if l.collection and l.collection.name==n:return l
 for ch in l.children:
  x=find(ch,n)
  if x:return x
 return None
required=['01 | Phase1 Nov25 - R18 extended adjacent context','R26 | Coordinated site aerial - Garage Option A','R26 | Coordinated site aerial - Garage Option B','R26 | Coordinated site plan - Garage Option A','R26 | Coordinated site plan - Garage Option B']+[f'R31 | {n} interior' for n in ['Kitchen','Living and gallery','Dining','Powder room','Primary bedroom','Primary bathroom','Bath 2','Lower level spa vanity','Bedroom 1','Bedroom 2','Bedroom 3']]+['R31 | Cullom street clear exterior','R31 | Oakley frontage clear exterior']
missing=[n for n in required if bpy.data.scenes.get(n) is None]
checks={}
for n,expected in [('R26 | Coordinated site aerial - Garage Option A','A'),('R26 | Coordinated site aerial - Garage Option B','B'),('R26 | Coordinated site plan - Garage Option A','A'),('R26 | Coordinated site plan - Garage Option B','B')]:
 s=bpy.data.scenes[n]; la=find(s.view_layers[0].layer_collection,'PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'); lb=find(s.view_layers[0].layer_collection,'PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'); va=bool(la and not la.exclude); vb=bool(lb and not lb.exclude); checks[n]={'A_visible':va,'B_visible':vb,'pass':(va and not vb) if expected=='A' else (vb and not va)}
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; A='PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'; B='PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'
file_images=[i for i in bpy.data.images if i.source=='FILE']; report={'file':str(p),'scenes':len(bpy.data.scenes),'objects':len(bpy.data.objects),'meshes':sum(o.type=='MESH' for o in bpy.data.objects),'materials':len(bpy.data.materials),'file_images':len(file_images),'packed_file_images':sum(bool(i.packed_file) for i in file_images),'external_libraries':len(bpy.data.libraries),'unlinked_objects':sum(not o.users_collection for o in bpy.data.objects),'missing_required_scenes':missing,'phase1_excludes_garages':not any(c.name in [A,B] for c in base.collection.children),'garage_visibility_checks':checks,'exterior_vegetation_excluded':{n:{k:bool(find(bpy.data.scenes[n].view_layers[0].layer_collection,k).exclude) if find(bpy.data.scenes[n].view_layers[0].layer_collection,k) else None for k in ['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']} for n in ['R31 | Cullom street clear exterior','R31 | Oakley frontage clear exterior']}}
report['pass']=not missing and report['phase1_excludes_garages'] and all(x['pass'] for x in checks.values()) and report['file_images']==report['packed_file_images'] and report['external_libraries']==0 and report['unlinked_objects']==0 and all(all(v is True for v in x.values()) for x in report['exterior_vegetation_excluded'].values())
out.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2));
if not report['pass']:raise RuntimeError('R32 native QA failed')
