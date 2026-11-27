import bpy,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R25'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R25_Site_Review_NoCanopy.blend'
if dest.exists(): raise RuntimeError('R25 exists')
# Copy R24 scenes and explicitly exclude the exact vegetation and distant-massing layer collections.
scenes=[]
for opt in ['A','B']:
 for kind in ['aerial','plan']:
  old=bpy.data.scenes[f'R24 | '+('Integrated site aerial' if kind=='aerial' else 'Site plan')+f' - Garage Option {opt}']
  name=f'R25 | '+('Integrated site aerial' if kind=='aerial' else 'Site plan')+f' - Garage Option {opt}'
  s=bpy.data.scenes.new(name)
  for c in list(old.collection.children): s.collection.children.link(c)
  # copy camera/light objects into new scene
  for o in old.collection.objects: s.collection.objects.link(o)
  def find(layer,target):
   if layer is None:return None
   if layer.collection and layer.collection.name==target:return layer
   for ch in layer.children:
    f=find(ch,target)
    if f:return f
   return None
  for vl in s.view_layers:
   for target_name in ['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']:
    x=find(vl.layer_collection,target_name)
    if x: x.exclude=True
  s.camera=old.camera; s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; scenes.append(s)
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; bpy.context.window.scene=base
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R25_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R25','baseline':'BL-R24','native_source':src.name,'native_output':dest.name,'change':'Created focused site-review scenes with exact vegetation canopy and distant GIS massing LayerCollections excluded. Original R24 scenes and all model geometry remain unchanged.' ,'scenes':[s.name for s in scenes]},indent=2),encoding='utf-8')
print([(s.name,[(n, next((x.exclude for x in s.view_layers[0].layer_collection.children if x.collection.name==n),None)) for n in ['10 | Neighborhood context CTX-R01 - GIS and interpreted detail']]) for s in scenes])

