import bpy
s=bpy.data.scenes['R31 | Kitchen interior']; bpy.context.window.scene=s; bpy.context.view_layer.update()
s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True; s.cycles.device='CPU'
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.filepath=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\inspection_R32_source_sync_20261126\renders_review\R33_kitchen_cycles_test.png'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-0.25
bpy.ops.render.render(write_still=True);print('DONE',s.render.filepath)
