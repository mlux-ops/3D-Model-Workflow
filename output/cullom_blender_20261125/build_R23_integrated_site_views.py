import bpy,json,math
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R23'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R23_Integrated_Site_Review.blend'
if dest.exists(): raise RuntimeError('R23 already exists; inspect first')
phase=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']
def make_scene(name,active,center,camloc,ortho):
 s=bpy.data.scenes.new(name)
 for c in list(phase.collection.children):
  if c.name not in (ca.name,cb.name): s.collection.children.link(c)
 s.collection.children.link(active)
 # remove tree canopy/distant context only in the dedicated review view layer; native geometry remains preserved
 def excl(node,name):
  if node is None:return
  if node.collection and node.collection.name==name: node.exclude=True
  for ch in node.children: excl(ch,name)
 for name2 in ['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']:
  for layer in s.view_layers: excl(layer.layer_collection,name2)
 cd=bpy.data.cameras.new(name+' Camera Data'); cam=bpy.data.objects.new(name+' Camera',cd); s.collection.objects.link(cam)
 target=Vector(center); cam.location=Vector(camloc); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); cd.type='ORTHO'; cd.ortho_scale=ortho; s.camera=cam
 ld=bpy.data.lights.new(name+' Area Light Data','AREA'); ld.energy=7500; ld.shape='DISK'; ld.size=16; lo=bpy.data.objects.new(name+' Area Light',ld); s.collection.objects.link(lo); lo.location=Vector((target.x-8,target.y-10,target.z+18)); lo.rotation_euler=(target-lo.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s['R23_status']='Design coordination review view; source/site registration and professional approvals remain held'; return s
# Local site model: main building spans approximately X=3.8..19m, Y=1.1..8.9m; garage is rearward X~20..26m.
scenes=[
 make_scene('R23 | Integrated site aerial - Garage Option A',ca,(13.5,7.5,1.5),(40,-32,44),36),
 make_scene('R23 | Integrated site aerial - Garage Option B',cb,(13.5,7.5,1.5),(40,-32,44),36),
 make_scene('R23 | Site plan - Garage Option A',ca,(13.5,7.5,0),(13.5,7.5,55),36),
 make_scene('R23 | Site plan - Garage Option B',cb,(13.5,7.5,0),(13.5,7.5,55),36),
]
for s in scenes: s['R23_source']='BL-R22 native geometry; source reconciliation inherited from R22; no Revit geometry synchronization claimed'
bpy.context.window.scene=phase
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R23_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R23','baseline':'BL-R22','native_source':src.name,'native_output':dest.name,'change':'Added four dedicated site-review scenes with exclusive garage alternatives, elevated aerial and orthographic site-plan views. Review view layers hide vegetation canopy and distant massing only to improve visibility; source geometry is preserved. No new parcel or building geometry is asserted.','scenes':[s.name for s in scenes],'holds':['Revit extraction and source-to-model element reconciliation','signed survey coordinate registration','Oakley curb cut/CDOT and zoning review','site grading/civil design','garage structural and door track coordination','owner garage selection']},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'scenes':[s.name for s in scenes]},indent=2))
