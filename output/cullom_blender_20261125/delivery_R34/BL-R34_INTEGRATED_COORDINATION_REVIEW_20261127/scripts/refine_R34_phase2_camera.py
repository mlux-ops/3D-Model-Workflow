import bpy, os
s=bpy.data.scenes.get('R34 | Phase 2 garage and open-space comparison - schematic only')
cam=s.camera
cam.location.x=12.0
cam.data.ortho_scale=34.0
s.render.resolution_x=2600
s.render.resolution_y=1400
s.render.filepath=os.path.join(os.path.dirname(bpy.data.filepath),'renders','R34_Phase2A_Garage_OpenSpace_Comparison_Diagnostic.png')
bpy.context.window.scene=s
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('R34_CAMERA_REFINED',cam.location[:],cam.data.ortho_scale)
