import bpy,json,hashlib
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent
def walk(layer,name):
 if layer is None:return None
 if layer.collection.name==name:return layer.exclude
 for c in layer.children:
  x=walk(c,name)
  if x is not None:return x
 return None
scenes={}
for s in bpy.data.scenes:
 if s.name.startswith('R20 |'):
  l=s.view_layers[0].layer_collection
  scenes[s.name]={'camera':s.camera.name if s.camera else None,'A_excluded':walk(l,'PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'),'B_excluded':walk(l,'PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'),'objects':len(s.objects)}
 elif s.name.startswith('R21 |'):
  scenes[s.name]={'camera':s.camera.name if s.camera else None,'objects':len(s.objects),'render_file':s.render.filepath}
phase1=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
phase1_flags={}
if phase1:
 l=phase1.view_layers[0].layer_collection
 phase1_flags={'garage_A_excluded':walk(l,'PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'),'garage_B_excluded':walk(l,'PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED')}
images=[{'name':i.name,'packed':bool(i.packed_file)} for i in bpy.data.images]
report={'revision':'BL-R21','baseline':'BL-R20','file':bpy.data.filepath,'blender_version':bpy.app.version_string,'scene_count':len(bpy.data.scenes),'scenes':scenes,'phase1_visibility':phase1_flags,'objects':len(bpy.data.objects),'meshes':sum(o.type=='MESH' for o in bpy.data.objects),'cameras':sum(o.type=='CAMERA' for o in bpy.data.objects),'lights':sum(o.type=='LIGHT' for o in bpy.data.objects),'collections':len(bpy.data.collections),'materials':len(bpy.data.materials),'images':len(images),'unpacked_images':[i['name'] for i in images if not i['packed']],'external_libraries':[x.filepath for x in bpy.data.libraries],'unlinked_objects':[o.name for o in bpy.data.objects if not o.users_collection],'garage_A_objects':len(bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'].objects),'garage_B_objects':len(bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED'].objects),'R21_diagram_objects':sum(len(s.objects) for s in bpy.data.scenes if s.name.startswith('R21 |'))}
report['scene_visibility_pass']=all(v.get('A_excluded') is False and v.get('B_excluded') is True for k,v in scenes.items() if 'Option A' in k) and all(v.get('A_excluded') is True and v.get('B_excluded') is False for k,v in scenes.items() if 'Option B' in k)
report['phase1_excludes_both']=phase1_flags=={'garage_A_excluded':True,'garage_B_excluded':True}
report['asset_integrity_pass']=not report['unpacked_images'] and not report['external_libraries'] and not report['unlinked_objects']
(root/'R21_VALIDATION.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
