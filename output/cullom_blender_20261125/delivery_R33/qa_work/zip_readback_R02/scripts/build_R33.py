import bpy, os, re, math, json
from mathutils import Vector
src=bpy.data.filepath
root=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33'
renders=os.path.join(root,'renders')
os.makedirs(renders,exist_ok=True)
# Copy only the current Phase 1 presentation scenes into versioned R33 presentation scenes.
base_names=[s.name for s in bpy.data.scenes if s.name.startswith('R31 |')]
base_names += ['R28 | Rear alley relationship - existing camera','R28 | Rooftop terrace relationship - existing camera']
created=[]
def slug(s):
    return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
for name in base_names:
    old=bpy.data.scenes.get(name)
    if not old: continue
    sc=old.copy()
    label=name.split('|',1)[1].strip()
    sc.name='R33 | '+label
    sc['release']='BL-R33'
    sc['source_geometry']='BL-R32 geometry retained; no unverified SketchUp geometry imported'
    sc['visual_refinement']='Eevee screen-space ray tracing, fast GI, increased shadow quality and 96 render samples'
    sc.render.engine='BLENDER_EEVEE'
    sc.eevee.use_raytracing=True
    sc.eevee.use_fast_gi=True
    sc.eevee.fast_gi_quality=0.65
    sc.eevee.fast_gi_step_count=16
    sc.eevee.fast_gi_ray_count=4
    sc.eevee.fast_gi_bias=0.05
    sc.eevee.shadow_pool_size='2048'
    sc.eevee.shadow_ray_count=4
    sc.eevee.shadow_step_count=12
    sc.eevee.shadow_resolution_scale=2.0
    sc.eevee.taa_render_samples=96
    sc.eevee.ray_tracing_options.screen_trace_quality=0.5
    sc.eevee.ray_tracing_options.trace_max_roughness=0.75
    sc.eevee.ray_tracing_options.use_denoise=True
    sc.eevee.ray_tracing_options.denoise_spatial=True
    sc.eevee.ray_tracing_options.denoise_temporal=True
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-0.25
    sc.view_settings.gamma=1.0
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='8'
    sc.render.image_settings.compression=15
    if 'interior' in label.lower():
        sc.render.resolution_x=1800; sc.render.resolution_y=1200
    else:
        sc.render.resolution_x=2200; sc.render.resolution_y=1400
    fn=slug(label)+'.png'
    sc.render.filepath=os.path.join(renders,fn)
    created.append({'scene':sc.name,'source_scene':name,'file':fn,'resolution':[sc.render.resolution_x,sc.render.resolution_y]})
# Add a review-only scene to show the two documented coordination gaps without changing accepted geometry.
base=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
if base is None:
    base=next((s for s in bpy.data.scenes if 'Phase1 Nov25' in s.name),None)
review=base.copy(); review.name='R33 | Source reconciliation - roof and stair review'
review['release']='BL-R33'
review['status']='REVIEW ONLY - diagnostic targets; not construction geometry'
review['source_basis']='Nov 25 Phase 1 PDF and four DXFs; extracted Nov 23 SketchUp window/stair diagnostics; exact Nov 25 SKP not opened because SketchUp license activation is unavailable.'
# Dedicated review collection, linked only to this scene.
col=bpy.data.collections.new('R33 | Source coordination targets - REVIEW ONLY')
review.collection.children.link(col)
def emission(name,color,strength=1.4):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1.0); m.use_nodes=True
    nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(*color,1.0); em.inputs['Strength'].default_value=strength; nt.links.new(em.outputs[0],out.inputs['Surface']); return m
amber=emission('R33 | Amber source target', (1.0,0.24,0.015), 1.8)
cyan=emission('R33 | Cyan stair riser target', (0.02,0.55,1.0), 1.6)
white=emission('R33 | Review label white', (0.95,0.95,0.92), 1.2)
def box_mesh(name,center,dims,mat):
    cx,cy,cz=center; dx,dy,dz=[v/2 for v in dims]
    verts=[(cx-dx,cy-dy,cz-dz),(cx+dx,cy-dy,cz-dz),(cx+dx,cy+dy,cz-dz),(cx-dx,cy+dy,cz-dz),(cx-dx,cy-dy,cz+dz),(cx+dx,cy-dy,cz+dz),(cx+dx,cy+dy,cz+dz),(cx-dx,cy+dy,cz+dz)]
    faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update(); ob=bpy.data.objects.new(name,me); col.objects.link(ob); ob['review_only']=True; return ob
def beam(name,center,dims,mat):
    ob=box_mesh(name,center,dims,mat); return ob
# Roof enclosure target: exact dimensions from Nov 25 drawing note; center retained only as an approximate overlay.
old_dog=bpy.data.objects.get('A104 | doghouse walls - 198.107SF envelope')
if old_dog:
    pts=[old_dog.matrix_world @ Vector(c) for c in old_dog.bound_box]
    mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]
    center=[(mn[i]+mx[i])/2 for i in range(3)]
else: center=[12.926,6.903,9.71]
# Nov 25 dimensions: 16'-1 1/2" x 12'-4 1/4" = 199.2 SF; exact placement remains unverified.
dx=16.125*0.3048; dy=(12+4.25/12)*0.3048; dz=2.794; th=0.035
cx,cy,cz=center
for z in [cz-dz/2,cz+dz/2]:
    for y in [cy-dy/2,cy+dy/2]: beam('R33 roof target edge X',(cx, y, z),(dx,th,th),amber)
    for x in [cx-dx/2,cx+dx/2]: beam('R33 roof target edge Y',(x,cy,z),(th,dy,th),amber)
for x in [cx-dx/2,cx+dx/2]:
    for y in [cy-dy/2,cy+dy/2]: beam('R33 roof target edge Z',(x,y,cz),(th,th,dz),amber)
# Upper stair: add a separate schematic 18th-riser target at the existing flight endpoint; position is indicative only.
t17=bpy.data.objects.get('2F to roof | tread 17')
if t17:
    pts=[t17.matrix_world @ Vector(c) for c in t17.bound_box]
    mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]
    topz=mx[2]; width=mx[0]-mn[0]; xmid=(mn[0]+mx[0])/2; yedge=mn[1]
else:
    topz=8.1185; width=0.9272; xmid=11.2567; yedge=6.3767
rise=7.625/12*0.3048
beam('R33 | 18th riser target - 7.625in rise',(xmid,yedge,topz+rise/2),(width,0.025,rise),cyan)
# Label and review camera.
cam_data=bpy.data.cameras.new('R33 | Roof stair review camera data'); cam=bpy.data.objects.new('R33 | Roof stair review camera',cam_data); col.objects.link(cam); cam.location=(cx,cy,18.0); cam.rotation_euler=(0.0,0.0,0.0); cam_data.type='ORTHO'; cam_data.ortho_scale=13.5; cam_data.lens=50; cam_data.clip_end=100; review.camera=cam
label_data=bpy.data.curves.new('R33 | Source review notes data','FONT'); label_data.body='R33 SOURCE COORDINATION REVIEW\n18R UPPER FLIGHT REQUIRED @ 7.625 in\nBL-R32 CONTAINS 17 RISERS - TARGET SHOWN IN CYAN\nROOF ENCLOSURE TARGET: 16 ft 1 1/2 in x 12 ft 4 1/4 in = 199.2 SF\nAMBER OUTLINE CENTER IS APPROXIMATE; POSITION NOT VERIFIED\nDIAGNOSTIC ONLY - NOT FOR CONSTRUCTION'; label_data.size=0.22; label_data.extrude=0.001; label_data.align_x='LEFT'; label=bpy.data.objects.new('R33 | Source review notes - not for construction',label_data); col.objects.link(label); label.location=(cx-dx/2,cy+dy/2+0.55,12.0); label.data.materials.append(white); label['review_only']=True
review.render.engine='BLENDER_EEVEE'; review.eevee.use_raytracing=True; review.eevee.use_fast_gi=True; review.eevee.fast_gi_quality=0.65; review.eevee.fast_gi_step_count=16; review.eevee.fast_gi_ray_count=4; review.eevee.shadow_pool_size='2048'; review.eevee.shadow_ray_count=4; review.eevee.shadow_step_count=12; review.eevee.taa_render_samples=96
review.view_settings.view_transform='AgX'; review.view_settings.look='AgX - Medium High Contrast'; review.view_settings.exposure=-0.25
review.render.resolution_x=2200; review.render.resolution_y=1400; review.render.resolution_percentage=100; review.render.image_settings.file_format='PNG'; review.render.image_settings.color_mode='RGBA'; review.render.image_settings.color_depth='8'; review.render.image_settings.compression=15; review.render.filepath=os.path.join(renders,'source_reconciliation_roof_stair_review.png')
created.append({'scene':review.name,'source_scene':base.name,'file':'source_reconciliation_roof_stair_review.png','resolution':[2200,1400],'status':'review-only diagnostic overlay'})
# Release metadata in the native file.
bpy.context.window.scene=review
bpy.context.scene['release_note']='BL-R33 visual refinement and source reconciliation. BL-R32 geometry preserved except review-only overlays; no unverified SketchUp geometry imported.'
manifest={'release':'BL-R33','baseline':'BL-R32 immutable','source_scene_count':len(base_names),'render_scenes':created,'source_review_scene':review.name,'geometry_changes':[],'review_only_targets':['18th upper-stair riser at 7.625in - schematic endpoint only','roof enclosure 16ft1.5in x12ft4.25in - approximate center, exact placement unverified'],'sketchup_native_inspection':'BLOCKED: SketchUp 2025 trial/license activation unavailable; latest modified Drive candidate preserved and not overwritten','render_settings':{'engine':'BLENDER_EEVEE','raytracing':True,'fast_gi':True,'samples':96,'shadow_pool':'2048','shadow_rays':4,'shadow_steps':12,'color_management':'AgX Medium High Contrast'}}
with open(os.path.join(root,'R33_BUILD_MANIFEST.json'),'w',encoding='utf-8') as f: json.dump(manifest,f,indent=2)
# Save the native successor to a new file, preserving the R32 file.
outblend=os.path.join(root,'Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend')
bpy.ops.wm.save_as_mainfile(filepath=outblend)
# Render each versioned scene in isolation to the R33 render directory.
for item in created:
    sc=bpy.data.scenes[item['scene']]
    bpy.context.window.scene=sc
    sc.render.filepath=os.path.join(renders,item['file'])
    bpy.ops.render.render(write_still=True)
    print('RENDERED',sc.name,sc.render.filepath)
# Save render paths and R33 native settings after render.
bpy.ops.wm.save_as_mainfile(filepath=outblend)
print('R33 COMPLETE',outblend,'scenes',len(created))

