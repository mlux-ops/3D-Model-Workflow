import bpy,json
from pathlib import Path
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R31'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R31_Interior_Presentation.blend'
if dest.exists():raise RuntimeError('R31 already exists')
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
root={c.name:c for c in base.collection.children}
camcol=root['07 | Inspection cameras and lights']
rooms=[
 ('Kitchen','03 | Kitchen / island','02 | First floor +5ft4in',['01 | Lower level -5ft2in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Living and gallery','05 | Living and gallery','02 | First floor +5ft4in',['01 | Lower level -5ft2in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Dining','22 | Native dining assembly','02 | First floor +5ft4in',['01 | Lower level -5ft2in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Powder room','14 | Powder CAD coordination','02 | First floor +5ft4in',['01 | Lower level -5ft2in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Primary bedroom','13 | Primary bedroom CAD coordination','03 | Second floor +15ft10in',['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Primary bathroom','06 | Primary bath and exact Kohler','03 | Second floor +15ft10in',['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Bath 2','07 | Bath2 double vanity','03 | Second floor +15ft10in',['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Lower level spa vanity','08 | Lower level spa vanity','01 | Lower level -5ft2in',['02 | First floor +5ft4in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Bedroom 1','17 | Bedroom 1','03 | Second floor +15ft10in',['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Bedroom 2','18 | Bedroom 2','03 | Second floor +15ft10in',['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation']),
 ('Bedroom 3','19 | Bedroom 3','03 | Second floor +15ft10in',['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation'])
]
created=[]
for label,camera_name,floor_name,hide in rooms:
 cam=bpy.data.objects.get(camera_name)
 if cam is None:raise RuntimeError('Missing source camera '+camera_name)
 s=bpy.data.scenes.new('R31 | '+label+' interior')
 s.collection.children.link(root[floor_name]); s.collection.children.link(camcol)
 s.camera=cam; s.world=base.world
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=1800; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform=base.view_settings.view_transform; s.view_settings.look=base.view_settings.look; s.view_settings.exposure=base.view_settings.exposure; s.view_settings.gamma=base.view_settings.gamma
 s['R31_purpose']='Interior perspective rendered from existing BL-R30 dedicated camera and floor collection'; s['source_camera']=camera_name; s['source_floor_collection']=floor_name; s['source_geometry_revision']='BL-R30'; s['not_for_construction']=True
 created.append({'scene':s.name,'camera':camera_name,'floor_collection':floor_name})
# Two unobstructed exterior variants: retain the existing R28 camera but exclude the complete interpreted vegetation collection and distant massing in the view layer.
for label,camera_name in [('Cullom street clear','CTX | 01 Cullom street'),('Oakley frontage clear','CTX | 03 Oakley frontage')]:
 cam=bpy.data.objects.get(camera_name)
 s=bpy.data.scenes.new('R31 | '+label+' exterior')
 for c in base.collection.children:s.collection.children.link(c)
 s.camera=cam; s.world=base.world
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2200; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform=base.view_settings.view_transform; s.view_settings.look=base.view_settings.look; s.view_settings.exposure=base.view_settings.exposure; s.view_settings.gamma=base.view_settings.gamma
 s['R31_purpose']='Unobstructed exterior composition from existing R28 native camera; entire context vegetation collection excluded for review only'; s['source_camera']=camera_name; s['not_for_construction']=True
 for vl in s.view_layers:
  # Exclude only the vegetation layer and distant GIS massing; retain adjacent building/site context.
  def find(l,n):
   if l is None:return None
   if l.collection and l.collection.name==n:return l
   for ch in l.children:
    x=find(ch,n)
    if x:return x
  for n in ['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']:
   x=find(vl.layer_collection,n)
   if x:x.exclude=True
 created.append({'scene':s.name,'camera':camera_name,'excluded_collections':['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']})
# Preserve all original scenes and make R31 kitchen view active only for inspection.
bpy.context.window.scene=base
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R31_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R31','baseline':'BL-R30','native_source':src.name,'native_output':dest.name,'created_scenes':created,'preservation':'All BL-R26, BL-R30, R28 and R29 scenes/collections preserved; R31 scenes are additions only.','source_status':'Existing R30 room geometry and dedicated camera views; no new room geometry invented.','not_for_construction':True},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'created_scenes':created},indent=2))

