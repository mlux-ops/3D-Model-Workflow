import bpy,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R28'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R28_Exterior_Views.blend'
if dest.exists(): raise RuntimeError('R28 exists')
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; rootcols=list(base.collection.children)

def find(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  f=find(ch,name)
  if f:return f
 return None

def make(name,camera_name,description,ortho=None,exclude=()):
 s=bpy.data.scenes.new(name)
 for c in rootcols:s.collection.children.link(c)
 s.world=base.world
 for k in ['view_settings','display_settings','render']:
  pass
 s.view_settings.view_transform=base.view_settings.view_transform
 s.view_settings.look=base.view_settings.look
 s.view_settings.exposure=base.view_settings.exposure
 s.view_settings.gamma=base.view_settings.gamma
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
 cam=bpy.data.objects.get(camera_name)
 if not cam:raise RuntimeError('Missing source camera '+camera_name)
 s.camera=cam
 if ortho:
  s.camera.data.type='ORTHO'; s.camera.data.ortho_scale=ortho
 for layer in s.view_layers:
  for n in exclude:
   x=find(layer.layer_collection,n)
   if x:x.exclude=True
 s['R28_purpose']=description; s['R28_source_camera']=camera_name; s['R28_status']='Presentation view from current native geometry; not for permit/construction'
 return s
hide=['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']
sc=[]
sc.append(make('R28 | Cullom street facade - existing camera','CTX | 01 Cullom street','Cullom street-facing exterior perspective with vegetation and distant massing hidden',None,hide))
sc.append(make('R28 | Oakley frontage - existing camera','CTX | 03 Oakley frontage','Oakley frontage exterior perspective with vegetation and distant massing hidden',None,hide))
sc.append(make('R28 | Rear alley relationship - existing camera','CTX | 05 rear alley relationship','Rear elevation / alley relationship with vegetation and distant massing hidden',None,hide))
sc.append(make('R28 | Rooftop terrace relationship - existing camera','R14 CTX | 07 rooftop relationship','Rooftop terrace and adjacent context relationship with vegetation and distant massing hidden',None,hide))
bpy.context.window.scene=base; bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R28_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R28','baseline':'BL-R26','native_source':src.name,'native_output':dest.name,'change':'Added four exterior presentation scenes using the established R18/R14 site inspection cameras, base world and existing lighting; only tree canopy and distant GIS massing are excluded in those view layers. All native geometry and historical scenes remain preserved. This replaces the failed R27 custom elevation camera setup for presentation purposes; R27 remains historical and unchanged.','scenes':[s.name for s in sc]},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'scenes':[s.name for s in sc]},indent=2))
