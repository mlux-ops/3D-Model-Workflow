import bpy,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R24'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R24_Integrated_Site_Views.blend'
if dest.exists(): raise RuntimeError('R24 already exists')
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']
def make(name,active,kind):
 s=bpy.data.scenes.new(name)
 for c in list(base.collection.children):
  if c.name not in (ca.name,cb.name): s.collection.children.link(c)
 s.collection.children.link(active)
 # Use per-view-layer hide_set, preserving shared context objects in all other scenes.
 if bpy.context.window: bpy.context.window.scene=s
 veg=bpy.data.collections.get('08 | Vegetation - 2025 aerial canopy interpretation')
 distant=bpy.data.collections.get('05 | Distant buildings - GIS massing')
 hidden=[]
 for c in [veg,distant]:
  if c:
   for o in c.all_objects:
    o.hide_set(True); hidden.append(o.name)
 cd=bpy.data.cameras.new(name+' Camera Data'); cam=bpy.data.objects.new(name+' Camera',cd); s.collection.objects.link(cam)
 target=Vector((13.5,7.5,1.5))
 if kind=='aerial': cam.location=(40,-32,44); cd.type='ORTHO'; cd.ortho_scale=36
 else: cam.location=(13.5,7.5,55); cd.type='ORTHO'; cd.ortho_scale=36
 cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); s.camera=cam
 ld=bpy.data.lights.new(name+' Area Light Data','AREA'); ld.energy=8000; ld.shape='DISK'; ld.size=18; lo=bpy.data.objects.new(name+' Area Light',ld); s.collection.objects.link(lo); lo.location=(5,-5,24); lo.rotation_euler=(target-lo.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s['R24_status']='Focused site coordination view; tree canopy/distant massing hidden per view layer only; native shared geometry preserved'; s['R24_hidden_context_objects']=len(hidden)
 return s
sc=[]
for opt,c in [('A',ca),('B',cb)]:
 sc.append(make(f'R24 | Integrated site aerial - Garage Option {opt}',c,'aerial'))
 sc.append(make(f'R24 | Site plan - Garage Option {opt}',c,'plan'))
# Restore active phase1 scene after view-layer-only hides
bpy.context.window.scene=base
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R24_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R24','baseline':'BL-R23','native_source':src.name,'native_output':dest.name,'change':'Rebuilt focused site review scenes with per-view-layer object hiding for canopy trees and distant GIS massing. Shared context and all underlying model geometry remain unchanged. Four new scenes: two aerials and two top-down site plans, each with one garage option only.','scenes':[s.name for s in sc]},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'scenes':[s.name for s in sc]},indent=2))
