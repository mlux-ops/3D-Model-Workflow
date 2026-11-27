import bpy,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R26'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R26_Coordinated_Site_Views.blend'
if dest.exists(): raise RuntimeError('R26 exists')
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']; ctx=bpy.data.collections['10 | Neighborhood context CTX-R01 - GIS and interpreted detail']
site_names=['01 | Terrain - LiDAR ground interpolation and aerial underlay','02 | Street and alley surfaces - approximate ortho tracing','03 | Sidewalks curbs and parkways - approximate','09 | Parcel and registration witnesses - GIS not survey','11 | Aerial-supported walks and garage aprons - approximate','13 | R15 observed road markings and curb transitions','15 | Municipal sidewalk and curb geometry - 2011 source']
site=[ctx.children.get(n) for n in site_names if ctx.children.get(n)]

def build(name,garage,kind):
 s=bpy.data.scenes.new(name)
 for c in list(base.collection.children):
  if c.name!='10 | Neighborhood context CTX-R01 - GIS and interpreted detail' and c.name not in (ca.name,cb.name): s.collection.children.link(c)
 for c in site:s.collection.children.link(c)
 s.collection.children.link(garage)
 camd=bpy.data.cameras.new(name+' Camera Data'); cam=bpy.data.objects.new(name+' Camera',camd); s.collection.objects.link(cam)
 target=Vector((13.5,7.5,1.5))
 if kind=='aerial': cam.location=(40,-32,44); camd.type='ORTHO'; camd.ortho_scale=36
 else: cam.location=(13.5,7.5,55); camd.type='ORTHO'; camd.ortho_scale=36
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); s.camera=cam
 ld=bpy.data.lights.new(name+' Area Light Data','AREA'); ld.energy=9000; ld.shape='DISK'; ld.size=18; lo=bpy.data.objects.new(name+' Area Light',ld); s.collection.objects.link(lo); lo.location=(5,-5,24); lo.rotation_euler=(target-lo.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s['R26_status']='Focused project/site coordination view. Neighbor massing and canopy vegetation omitted from this view, not deleted from the native model.'; s['R26_site_collections']=[c.name for c in site]; return s
sc=[]
for opt,garage in [('A',ca),('B',cb)]:
 sc.append(build(f'R26 | Coordinated site aerial - Garage Option {opt}',garage,'aerial'))
 sc.append(build(f'R26 | Coordinated site plan - Garage Option {opt}',garage,'plan'))
bpy.context.window.scene=base; bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R26_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R26','baseline':'BL-R23','native_source':src.name,'native_output':dest.name,'change':'Added four focused coordinated site views. They link the Phase 1 building, selected Phase 2 garage, terrain, streets/alley, sidewalks/curbs/parkways, parcel GIS witnesses and aerial-supported walks. Neighbor massing and vegetation canopy are omitted from these views only; all source geometry remains in the master model.','site_collections':[c.name for c in site],'scenes':[s.name for s in sc],'not_for_construction':True},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'site_collections':[c.name for c in site],'scenes':[s.name for s in sc]},indent=2))
