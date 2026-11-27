import bpy,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R29'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R29_Interior_Cutaway_Views.blend'
if dest.exists(): raise RuntimeError('R29 exists')
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; rootcols=list(base.collection.children)
def find(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  f=find(ch,name)
  if f:return f
 return None

def scene_for(label,keep,z,loc,target,ortho,hide):
 s=bpy.data.scenes.new('R29 | '+label+' interior cutaway');
 for c in rootcols:
  if c.name.startswith('10 | Neighborhood context'):continue
  s.collection.children.link(c)
 cd=bpy.data.cameras.new('R29 '+label+' Camera Data'); cam=bpy.data.objects.new('R29 '+label+' Camera',cd); s.collection.objects.link(cam); cam.location=Vector(loc); cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cd.type='ORTHO'; cd.ortho_scale=ortho; cam.data.lens=35; s.camera=cam
 ld=bpy.data.lights.new('R29 '+label+' Area Data','AREA'); ld.energy=14000; ld.shape='DISK'; ld.size=14; lo=bpy.data.objects.new('R29 '+label+' Area',ld); s.collection.objects.link(lo); lo.location=Vector(target)+Vector((-4,-8,14)); lo.rotation_euler=(Vector(target)-lo.location).to_track_quat('-Z','Y').to_euler()
 s.world=base.world; s.view_settings.view_transform=base.view_settings.view_transform; s.view_settings.look=base.view_settings.look; s.view_settings.exposure=base.view_settings.exposure; s.view_settings.gamma=base.view_settings.gamma
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=2000; s.render.resolution_y=1400; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s['R29_status']='Interior cutaway review from existing native room geometry; no installation or fit approval implied'
 for vl in s.view_layers:
  for n in hide:
   x=find(vl.layer_collection,n)
   if x:x.exclude=True
 return s
levels=[('Lower level','01 | Lower level -5ft2in',(-7,-7,2),(11.8,5.0,-0.15),24,['02 | First floor +5ft4in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in']),('First floor','02 | First floor +5ft4in',(-7,-7,7),(11.3,5.0,3.0),24,['01 | Lower level -5ft2in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in']),('Second floor','03 | Second floor +15ft10in',(-7,-7,11),(11.3,5.0,6.2),24,['01 | Lower level -5ft2in','02 | First floor +5ft4in','04 | Roof +27ft3.25in']),('Roof','04 | Roof +27ft3.25in',(-7,-7,16),(11.3,5.0,9.5),24,['01 | Lower level -5ft2in','02 | First floor +5ft4in','03 | Second floor +15ft10in'])]
sc=[]
for label,keep,loc,target,scale,hide in levels:sc.append(scene_for(label,keep,target[2],loc,target,scale,hide))
bpy.context.window.scene=base; bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R29_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R29','baseline':'BL-R26','native_source':src.name,'native_output':dest.name,'change':'Added four interior cutaway perspective review scenes, one per floor level, using the native CAD-derived wall/opening/furniture/fixture geometry and excluding the other floor collections. Neighborhood context is omitted in these interior views; all original model collections and scenes remain preserved.','scenes':[s.name for s in sc],'not_for_construction':True},indent=2),encoding='utf-8'); print(json.dumps({'saved':str(dest),'scenes':[s.name for s in sc]},indent=2))
