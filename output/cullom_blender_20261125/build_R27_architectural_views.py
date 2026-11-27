import bpy,json,math
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); root=src.parent; out=root.parent/'delivery_R27'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R27_Architectural_Presentation.blend'
if dest.exists(): raise RuntimeError('R27 already exists; inspect before replacing')
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
rootcols=list(base.collection.children)

def find_layer(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  f=find_layer(ch,name)
  if f:return f
 return None

def add_camera_scene(name,target,location,ortho,kind,include_context=True,hide_names=None):
 s=bpy.data.scenes.new(name)
 for c in rootcols:
  if not include_context and c.name.startswith('10 | Neighborhood context'): continue
  s.collection.children.link(c)
 cd=bpy.data.cameras.new(name+' Camera Data'); cam=bpy.data.objects.new(name+' Camera',cd); s.collection.objects.link(cam)
 cam.location=Vector(location); cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cd.type='ORTHO'; cd.ortho_scale=ortho; s.camera=cam
 ld=bpy.data.lights.new(name+' Area Light Data','AREA'); ld.energy=8500; ld.shape='DISK'; ld.size=12; lo=bpy.data.objects.new(name+' Area Light',ld); s.collection.objects.link(lo); lo.location=Vector(target)+Vector((-7,-10,20)); lo.rotation_euler=(Vector(target)-lo.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s['R27_purpose']=kind; s['R27_source']='BL-R26 architectural and site geometry; Nov25 Phase 1 schematic/DXF lineage'; s['R27_not_for_construction']=True
 for layer in s.view_layers:
  for n in (hide_names or []):
   x=find_layer(layer.layer_collection,n)
   if x:x.exclude=True
 return s

# Orthographic elevations: Cullom face (X-min), Oakley side (Y-min), and rear (X-max).
scenes=[]
scenes.append(add_camera_scene('R27 | Cullom street elevation - Phase 1',(11.35,5.0,5.2),(-28,5.0,5.2),17.5,'Architectural elevation; neighborhood retained, canopy and distant massing excluded',True,['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']))
scenes.append(add_camera_scene('R27 | Oakley side elevation - Phase 1',(11.35,5.0,5.2),(11.35,-29,5.2),24.0,'Architectural elevation; neighborhood retained, canopy and distant massing excluded',True,['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']))
scenes.append(add_camera_scene('R27 | Rear yard elevation - Phase 1',(11.35,5.0,5.2),(48,5.0,5.2),17.5,'Architectural elevation; neighborhood retained, canopy and distant massing excluded',True,['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']))

# Floor plan scenes use the actual floor-specific CAD-derived walls/openings and furnishings.
levels=[('Lower level','01 | Lower level -5ft2in',-0.2,15.0,['02 | First floor +5ft4in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in']),('First floor','02 | First floor +5ft4in',3.0,15.0,['01 | Lower level -5ft2in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in']),('Second floor','03 | Second floor +15ft10in',6.2,15.0,['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in']),('Roof','04 | Roof +27ft3.25in',9.5,15.0,['01 | Lower level -5ft2in','02 | First floor +5ft4in','03 | Second floor +15ft10in'])]
for label,keep,z,scale,hide in levels:
 s=add_camera_scene(f'R27 | {label} plan - Phase 1',(11.35,5.0,z),(11.35,5.0,55),scale,'Orthographic floor-plan view; actual native floor geometry',False,hide)
 scenes.append(s)
# Keep active Phase 1 scene and existing R26/R22/R21 scenes unchanged.
bpy.context.window.scene=base
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
receipt={'revision':'BL-R27','baseline':'BL-R26','native_source':src.name,'native_output':dest.name,'change_summary':'Added seven native-model presentation scenes: three orthographic building elevations (Cullom, Oakley, rear) and four floor plans (lower level, first floor, second floor, roof). Each is linked to the existing CAD-derived building and existing architectural/site geometry. The elevation views hide vegetation canopy and distant massing in their view layers only to expose the building; full source context remains preserved. Floor plans isolate the actual floor collection while retaining its native walls, openings, stairs, finishes and fixtures. Existing BL-R26 review scenes and all historical releases are preserved.','scenes':[s.name for s in scenes],'source_authority':'Nov25 Phase1 schematic and four DXFs; no Revit synchronization claimed','not_for_construction':True,'holds':['Revit element-level extraction and synchronization','Signed survey registration','Owner/zoning/CDOT/structural decisions']}
(out/'R27_BUILD_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2))
