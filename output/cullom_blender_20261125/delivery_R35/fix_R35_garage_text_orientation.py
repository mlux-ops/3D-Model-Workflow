import bpy,os,math,hashlib
from mathutils import Vector
blend=bpy.data.filepath; scene=bpy.data.scenes['R35 | Phase 2 garage structural and fire coordination - schematic only']
for o in scene.objects:
 if o.type=='FONT': o.rotation_euler=(math.pi/2,0,0)
cam=scene.camera; cam.location=(0,-18,2.2); target=Vector((0,0,2.2)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=17; cam.data.clip_end=100
scene.render.resolution_x=2800; scene.render.resolution_y=1800; scene.render.resolution_percentage=100
out=os.path.join(os.path.dirname(blend),'renders','R35_Phase2_Garage_Structural_Fire_Coordination.png'); scene.render.filepath=out
bpy.context.window.scene=scene; bpy.ops.wm.save_as_mainfile(filepath=blend); bpy.ops.render.render(write_still=True); bpy.ops.wm.save_as_mainfile(filepath=blend)
h=hashlib.sha256(open(out,'rb').read()).hexdigest(); print('GARAGE_RENDER',out,os.path.getsize(out),h)
