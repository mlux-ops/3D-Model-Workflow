import bpy, json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent
out=root/'inspection'; out.mkdir(exist_ok=True)
results=[]
for scene_name,filename in [
 ('R20 | Final property - Phase 2 Garage Option A','R20_Final_Property_Garage_Option_A.png'),
 ('R20 | Final property - Phase 2 Garage Option B','R20_Final_Property_Garage_Option_B.png')]:
    s=bpy.data.scenes.get(scene_name)
    if s is None: raise RuntimeError('Missing review scene '+scene_name)
    if s.camera is None: raise RuntimeError('Missing review camera '+scene_name)
    s.render.engine='BLENDER_EEVEE'
    s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=80
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.render.filepath=str(out/filename)
    bpy.context.window.scene=s
    bpy.ops.render.render(write_still=True,scene=s.name)
    results.append({'scene':scene_name,'file':filename,'resolution':[1280,960],'camera':s.camera.name})
    # A separate street-side elevation camera looks at the garage overhead-door face.
    camd=bpy.data.cameras.new(scene_name+' Garage Elevation Camera Data')
    cam=bpy.data.objects.new(scene_name+' Garage Elevation Camera',camd); s.collection.objects.link(cam)
    target=(22.6,4.9,1.25); cam.location=(18.95,4.9,1.55)
    from mathutils import Vector
    cam.rotation_euler=(Vector(target)-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'; cam.data.ortho_scale=9.5; s.camera=cam
    elev_name=filename.replace('.png','_Garage_Elevation.png')
    s.render.filepath=str(out/elev_name)
    bpy.ops.render.render(write_still=True,scene=s.name)
    results.append({'scene':scene_name,'file':elev_name,'resolution':[1280,960],'camera':cam.name,'view':'garage overhead-door elevation'})
report={'revision':'BL-R20','render_results':results,'note':'Each scene contains the final-property model with exactly one Phase 2 garage alternative enabled. The options are mutually exclusive and not selected.'}
(root/'R20_RENDER_RECEIPT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
