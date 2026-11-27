import bpy,json
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).resolve(); out=p.parent/'R26_NATIVE_QA_R01.json'
def has_coll(scene,name):
 return any(c.name==name for c in scene.collection.children)
def bbox(c):
 pts=[]
 for o in c.objects:
  if o.type=='MESH': pts.extend([o.matrix_basis@Vector(v) for v in o.bound_box])
 mn=[min(v[i] for v in pts) for i in range(3)];mx=[max(v[i] for v in pts) for i in range(3)];return {'min':mn,'max':mx,'dims':[mx[i]-mn[i] for i in range(3)]}
ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']; phase=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
sc=[]
for s in bpy.data.scenes:
 if s.name.startswith('R26 |') or s.name.startswith('R22 |') or s.name.startswith('R20 |') or s.name.startswith('R21 |') or s==phase: sc.append({'name':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None,'A':has_coll(s,ca.name),'B':has_coll(s,cb.name)})
report={'file':str(p),'scene_count':len(bpy.data.scenes),'scenes':sc,'object_count':len(bpy.data.objects),'mesh_count':sum(o.type=='MESH' for o in bpy.data.objects),'materials':len(bpy.data.materials),'file_images':sum(i.source=='FILE' for i in bpy.data.images),'packed_file_images':sum(i.source=='FILE' and bool(i.packed_file) for i in bpy.data.images),'external_libraries':len(bpy.data.libraries),'unlinked_objects':sum(not o.users_collection for o in bpy.data.objects),'phase1_A_linked':has_coll(phase,ca.name),'phase1_B_linked':has_coll(phase,cb.name),'garage_A':{'object_count':len(ca.objects),'slab_dims_ft':[round(x*3.280839895,3) for x in next(o for o in ca.objects if o.type=='MESH' and 'floor slab' in o.name).dimensions],'slab_bounds_m':bbox(ca)},'garage_B':{'object_count':len(cb.objects),'slab_dims_ft':[round(x*3.280839895,3) for x in next(o for o in cb.objects if o.type=='MESH' and 'floor slab' in o.name).dimensions],'slab_bounds_m':bbox(cb)},'checks':{'phase1_excludes_both':not has_coll(phase,ca.name) and not has_coll(phase,cb.name),'R26_A_only':has_coll(bpy.data.scenes['R26 | Coordinated site aerial - Garage Option A'],ca.name) and not has_coll(bpy.data.scenes['R26 | Coordinated site aerial - Garage Option A'],cb.name),'R26_B_only':has_coll(bpy.data.scenes['R26 | Coordinated site aerial - Garage Option B'],cb.name) and not has_coll(bpy.data.scenes['R26 | Coordinated site aerial - Garage Option B'],ca.name)}}
report['pass']=report['checks']['phase1_excludes_both'] and report['checks']['R26_A_only'] and report['checks']['R26_B_only'] and report['file_images']==29 and report['packed_file_images']==29 and report['external_libraries']==0 and report['unlinked_objects']==0
out.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2));
if not report['pass']: raise RuntimeError('R26 native QA failed')
