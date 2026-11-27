import bpy, os, math
from mathutils import Vector
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend'; bpy.ops.wm.open_mainfile(filepath=p)
root=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33'; renders=os.path.join(root,'renders')
def setup(sc):
 sc.render.engine='BLENDER_EEVEE'; e=sc.eevee; e.use_raytracing=True; e.use_fast_gi=True; e.fast_gi_quality=0.65; e.fast_gi_step_count=16; e.fast_gi_ray_count=4; e.shadow_pool_size='2048'; e.shadow_ray_count=4; e.shadow_step_count=12; e.taa_render_samples=96; e.ray_tracing_options.screen_trace_quality=0.5; e.ray_tracing_options.trace_max_roughness=0.75; e.ray_tracing_options.use_denoise=True; e.ray_tracing_options.denoise_spatial=True; e.ray_tracing_options.denoise_temporal=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-0.25; sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='8'; sc.render.image_settings.compression=15
# Improve roof target review composition and readable annotation.
review=bpy.data.scenes['R33 | Source reconciliation - roof and stair review']; cam=bpy.data.objects['R33 | Roof stair review camera']; cam.location=(12.926,6.903,20.5); cam.data.ortho_scale=12.0
lab=bpy.data.objects.get('R33 | Source review notes - not for construction')
if lab:
 lab.location=(8.8,9.3,12.0); lab.data.size=0.22; lab.data.body='R33 SOURCE REVIEW | NOT FOR CONSTRUCTION\n18R UPPER FLIGHT @ 7.625 IN; R32 HAS 17\nROOF TARGET 16 FT 1 1/2 IN x 12 FT 4 1/4 IN = 199.2 SF\nOUTLINE CENTER APPROXIMATE; LOCATION UNVERIFIED'
review.render.resolution_x=2200; review.render.resolution_y=1400; review.render.filepath=os.path.join(renders,'source_reconciliation_roof_stair_review.png'); setup(review)
# Create a dedicated diagnostic scene showing the upper flight and the missing final riser target.
sc=bpy.data.scenes.new('R33 | Upper stair 18R diagnostic'); sc.world=review.world; setup(sc); col=bpy.data.collections.new('R33 | Upper stair diagnostic geometry'); sc.collection.children.link(col)
# Link only upper-flight geometry into this isolated scene.
flight=[o for o in bpy.data.objects if o.name.startswith('2F to roof | tread') or o.name.startswith('2F to roof | riser') or o.name.startswith('2F to roof | landing')]
for o in flight:
 col.objects.link(o)
bpy.context.window.scene=sc; bpy.context.view_layer.update()
pts=[]
for o in flight:
 if o.type=='MESH': pts.extend([o.matrix_world @ Vector(v) for v in o.bound_box])
mn=[min(v[i] for v in pts) for i in range(3)]; mx=[max(v[i] for v in pts) for i in range(3)]; center=[(mn[i]+mx[i])/2 for i in range(3)]; ext=[mx[i]-mn[i] for i in range(3)]
t17=bpy.data.objects.get('2F to roof | tread 17'); bb=[t17.matrix_world @ Vector(v) for v in t17.bound_box]; tmin=[min(v[i] for v in bb) for i in range(3)]; tmax=[max(v[i] for v in bb) for i in range(3)]; rise=7.625/12*0.3048; w=tmax[0]-tmin[0]; xmid=(tmin[0]+tmax[0])/2; yedge=tmin[1]; topz=tmax[2]
# Create a separate cyan riser target box. It is a schematic endpoint marker, not approved geometry.
def emission(name,color,strength=1.5):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(*color,1);em.inputs['Strength'].default_value=strength;nt.links.new(em.outputs[0],out.inputs['Surface']);return m
cyan=emission('R33 | Stair target cyan',(0.02,0.55,1.0),1.8); white=emission('R33 | Stair note white',(0.95,0.95,0.92),1.2)
def add_box(name,center,dims,mat):
 cx,cy,cz=center;dx,dy,dz=[x/2 for x in dims];verts=[(cx-dx,cy-dy,cz-dz),(cx+dx,cy-dy,cz-dz),(cx+dx,cy+dy,cz-dz),(cx-dx,cy+dy,cz-dz),(cx-dx,cy-dy,cz+dz),(cx+dx,cy-dy,cz+dz),(cx+dx,cy+dy,cz+dz),(cx-dx,cy+dy,cz+dz)];faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];me=bpy.data.meshes.new(name+' mesh');me.from_pydata(verts,[],faces);me.materials.append(mat);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);ob['review_only']=True;ob['not_for_construction']=True;return ob
add_box('R33 | 18th riser target @ 7.625in',(xmid,yedge,topz+rise/2),(w,0.025,rise),cyan)
# Camera looks diagonally at the flight.
cd=bpy.data.cameras.new('R33 | Upper stair diagnostic camera data');cam=bpy.data.objects.new('R33 | Upper stair diagnostic camera',cd);col.objects.link(cam);target=Vector(center);cam.location=target+Vector((3.2,-3.5,2.8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cd.type='ORTHO';cd.ortho_scale=max(ext)*1.55;cd.clip_end=100;sc.camera=cam
# Soft diagnostic key light.
ld=bpy.data.lights.new('R33 | Stair diagnostic area light','AREA');ld.energy=450;ld.shape='DISK';ld.size=3.0;lo=bpy.data.objects.new('R33 | Stair diagnostic area light',ld);col.objects.link(lo);lo.location=target+Vector((2,-2,4));lo.rotation_euler=(target-lo.location).to_track_quat('-Z','Y').to_euler()
# Billboard annotation.
td=bpy.data.curves.new('R33 | Stair diagnostic annotation data','FONT');td.body='18 RISERS REQUIRED @ 7.625 IN\nBL-R32: 17 RISERS MODELED\nCYAN = FINAL RISER TARGET ONLY\nFINAL SHAPE / POSITION REQUIRES SKETCHUP AND STRUCTURAL COORDINATION';td.size=0.14;td.extrude=0.001;td.align_x='LEFT';tx=bpy.data.objects.new('R33 | Stair diagnostic annotation',td);col.objects.link(tx);tx.location=target+Vector((-2.0,-1.6,2.1));tx.rotation_euler=cam.rotation_euler;tx.data.materials.append(white);tx['review_only']=True
sc.render.resolution_x=1800;sc.render.resolution_y=1200;sc.render.filepath=os.path.join(renders,'upper_stair_18R_diagnostic.png')
# Render updated review scenes.
for s in [review,sc]:
 bpy.context.window.scene=s; bpy.ops.render.render(write_still=True); print('RENDERED',s.name,s.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=p); print('SAVED',p)
