import bpy, os
s=bpy.data.scenes['R31 | Kitchen interior']; bpy.context.window.scene=s; bpy.context.view_layer.update()
e=s.eevee; e.use_raytracing=True; e.use_fast_gi=True; e.fast_gi_quality=0.75; e.fast_gi_step_count=16; e.fast_gi_ray_count=4; e.shadow_pool_size='2048'; e.shadow_ray_count=4; e.taa_render_samples=96
s.render.resolution_x=1200; s.render.resolution_y=800; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.filepath=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\inspection_R32_source_sync_20261126\renders_review\R33_kitchen_raytrace_test.png'
s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=-0.25
bpy.ops.render.render(write_still=True); print('DONE',s.name,s.render.filepath)
