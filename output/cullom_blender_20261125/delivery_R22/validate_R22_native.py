import bpy,json
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).resolve(); out=p.parent/'R22_NATIVE_QA_R01.json'; bpy.context.view_layer.update()
def bounds(c):
 pts=[]
 for o in c.objects:
  if o.type=='MESH': pts.extend([o.matrix_basis @ Vector(v) for v in o.bound_box])
 return [[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']; phase=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
checks={'phase1_A_linked':ca.name in phase.collection.children.keys(),'phase1_B_linked':cb.name in phase.collection.children.keys(),'A_scene_A_linked':ca.name in bpy.data.scenes['R22 | Final property - Garage Option A axis corrected'].collection.children.keys(),'A_scene_B_linked':cb.name in bpy.data.scenes['R22 | Final property - Garage Option A axis corrected'].collection.children.keys(),'B_scene_A_linked':ca.name in bpy.data.scenes['R22 | Final property - Garage Option B axis corrected'].collection.children.keys(),'B_scene_B_linked':cb.name in bpy.data.scenes['R22 | Final property - Garage Option B axis corrected'].collection.children.keys()}
report={'file':str(p),'scenes':[{'name':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None} for s in bpy.data.scenes],'checks':checks,'garage_A':{'objects':len(ca.objects),'bounds':bounds(ca),'depth_ft':ca['R22_footprint_depth_ft'],'width_ft':ca['R22_footprint_width_ft'],'sf':ca['R22_footprint_sf']},'garage_B':{'objects':len(cb.objects),'bounds':bounds(cb),'depth_ft':cb['R22_footprint_depth_ft'],'width_ft':cb['R22_footprint_width_ft'],'sf':cb['R22_footprint_sf']},'object_count':len(bpy.data.objects),'materials':len(bpy.data.materials),'images':len(bpy.data.images),'file_images':sum(1 for i in bpy.data.images if i.source=='FILE'),'packed_file_images':sum(1 for i in bpy.data.images if i.source=='FILE' and i.packed_file),'viewer_images':sum(1 for i in bpy.data.images if i.source=='VIEWER'),'external_libraries':len(bpy.data.libraries),'unlinked_objects':sum(1 for o in bpy.data.objects if not o.users_collection)}
report['pass']=checks['phase1_A_linked']==False and checks['phase1_B_linked']==False and checks['A_scene_A_linked'] and not checks['A_scene_B_linked'] and checks['B_scene_B_linked'] and not checks['B_scene_A_linked'] and report['file_images']==29 and report['packed_file_images']==29 and report['external_libraries']==0 and report['unlinked_objects']==0
out.write_text(json.dumps(report,indent=2),encoding='utf-8'); print(json.dumps(report,indent=2))
if not report['pass']: raise RuntimeError('R22 native QA failed')

