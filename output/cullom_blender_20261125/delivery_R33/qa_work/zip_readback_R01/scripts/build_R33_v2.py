import bpy, os, re, json
from mathutils import Vector
root=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33'; renders=os.path.join(root,'renders'); os.makedirs(renders,exist_ok=True)
# R32 is loaded as the immutable source; version the 13 current presentation scenes in this new file.
source_scenes=[s for s in bpy.data.scenes if s.name.startswith('R31 |')]
source_scenes += [bpy.data.scenes.get('R28 | Rear alley relationship - existing camera'),bpy.data.scenes.get('R28 | Rooftop terrace relationship - existing camera')]
source_scenes=[s for s in source_scenes if s]
def slug(s): return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')
def setup_quality(sc):
 sc.render.engine='BLENDER_EEVEE'; e=sc.eevee; e.use_raytracing=True; e.use_fast_gi=True; e.fast_gi_quality=0.65; e.fast_gi_step_count=16; e.fast_gi_ray_count=4; e.fast_gi_bias=0.05; e.shadow_pool_size='2048'; e.shadow_ray_count=4; e.shadow_step_count=12; e.shadow_resolution_scale=2.0; e.taa_render_samples=96; e.ray_tracing_options.screen_trace_quality=0.5; e.ray_tracing_options.trace_max_roughness=0.75; e.ray_tracing_options.use_denoise=True; e.ray_tracing_options.denoise_spatial=True; e.ray_tracing_options.denoise_temporal=True
 sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-0.25; sc.view_settings.gamma=1.0
 sc.render.resolution_percentage=100; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='8'; sc.render.image_settings.compression=15
created=[]
for sc in source_scenes:
 old=sc.name; label=old.split('|',1)[1].strip(); sc.name='R33 | '+label; sc['release']='BL-R33'; sc['source_geometry']='BL-R32 geometry retained; no unverified SketchUp geometry imported'; sc['visual_refinement']='Eevee ray tracing, fast GI, improved shadow quality and 96 samples'; setup_quality(sc)
 if 'interior' in label.lower(): sc.render.resolution_x=1800; sc.render.resolution_y=1200
 else: sc.render.resolution_x=2200; sc.render.resolution_y=1400
 fn=slug(label)+'.png'; sc.render.filepath=os.path.join(renders,fn); created.append({'scene':sc.name,'source_scene':old,'file':fn,'resolution':[sc.render.resolution_x,sc.render.resolution_y]})
# Source review scene: share the Phase 1 source collections, then add separate diagnostic targets only.
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
review=bpy.data.scenes.new('R33 | Source reconciliation - roof and stair review'); review.world=base.world; review.render.engine='BLENDER_EEVEE'; setup_quality(review)
for child in base.collection.children: review.collection.children.link(child)
col=bpy.data.collections.new('R33 | Source coordination targets - REVIEW ONLY'); review.collection.children.link(col)
def emission(name,color,strength=1.5):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1.0); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(*color,1.0); em.inputs['Strength'].default_value=strength; nt.links.new(em.outputs[0],out.inputs['Surface']); return m
amber=emission('R33 | Amber source target',(1.0,0.24,0.015),1.8); cyan=emission('R33 | Cyan stair target',(0.02,0.55,1.0),1.6); white=emission('R33 | Review label white',(0.95,0.95,0.92),1.2)
def cube(name,center,dims,mat):
 cx,cy,cz=center; dx,dy,dz=[v/2 for v in dims]; verts=[(cx-dx,cy-dy,cz-dz),(cx+dx,cy-dy,cz-dz),(cx+dx,cy+dy,cz-dz),(cx-dx,cy+dy,cz-dz),(cx-dx,cy-dy,cz+dz),(cx+dx,cy-dy,cz+dz),(cx+dx,cy+dy,cz+dz),(cx-dx,cy+dy,cz+dz)]; faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]; me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update(); ob=bpy.data.objects.new(name,me); col.objects.link(ob); ob['review_only']=True; ob['not_for_construction']=True; return ob
def beam(name,center,dims,mat): return cube(name,center,dims,mat)
# Latest Nov 25 drawing dimensions: 16'-1 1/2" x 12'-4 1/4" = 199.2 SF. Center is only an indicative overlay.
old_dog=bpy.data.objects.get('A104 | doghouse walls - 198.107SF envelope')
if old_dog:
 pts=[old_dog.matrix_world @ Vector(v) for v in old_dog.bound_box]; mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]; center=[(mn[i]+mx[i])/2 for i in range(3)]
else: center=[12.926,6.903,9.71]
cx,cy,cz=center; dx=16.125*0.3048; dy=(12+4.25/12)*0.3048; th=0.045; ztop=max(11.42,mx[2]+0.20 if old_dog else 11.42)
# Top-frame outline only, lifted above the existing roof to make the target visible.
for y in [cy-dy/2,cy+dy/2]: beam('R33 | Roof target top edge X',(cx,y,ztop),(dx,th,th),amber)
for x in [cx-dx/2,cx+dx/2]: beam('R33 | Roof target top edge Y',(x,cy,ztop),(th,dy,th),amber)
# Upper flight: 18th riser callout is schematic, endpoint and shape remain unverified.
t17=bpy.data.objects.get('2F to roof | tread 17')
if t17:
 pts=[t17.matrix_world @ Vector(v) for v in t17.bound_box]; mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]; width=mx[0]-mn[0]; xmid=(mn[0]+mx[0])/2; yedge=mn[1]; topz=mx[2]
else: width=0.9272; xmid=11.2567; yedge=6.3767; topz=8.1185
rise=7.625/12*0.3048
beam('R33 | 18R stair endpoint callout',(xmid,yedge,11.5),(0.34,0.34,0.08),cyan)
# Plan-view camera, framed tightly around roof enclosure and stair.
cd=bpy.data.cameras.new('R33 | Roof stair review camera data'); cam=bpy.data.objects.new('R33 | Roof stair review camera',cd); col.objects.link(cam); cam.location=(cx,cy,19.5); cam.rotation_euler=(0,0,0); cd.type='ORTHO'; cd.ortho_scale=9.5; cd.clip_end=100; review.camera=cam
# Readable note panel in the lower part of the plan view.
td=bpy.data.curves.new('R33 | Source review notes data','FONT'); td.body='R33 SOURCE REVIEW  |  NOT FOR CONSTRUCTION\nUPPER FLIGHT: 18 RISERS @ 7.625 IN  |  BL-R32 HAS 17\nROOF TARGET: 16 FT 1 1/2 IN x 12 FT 4 1/4 IN = 199.2 SF\nAMBER OUTLINE: APPROXIMATE CENTER ONLY  |  LOCATION UNVERIFIED'; td.size=0.28; td.extrude=0.001; td.align_x='LEFT'; lab=bpy.data.objects.new('R33 | Source review notes - not for construction',td); col.objects.link(lab); lab.location=(8.6,4.2,12.0); td.materials.append(white); lab['review_only']=True; lab['not_for_construction']=True
review.render.resolution_x=2200; review.render.resolution_y=1400; review.render.resolution_percentage=100; review.render.filepath=os.path.join(renders,'source_reconciliation_roof_stair_review.png')
created.append({'scene':review.name,'source_scene':base.name,'file':'source_reconciliation_roof_stair_review.png','resolution':[2200,1400],'status':'review-only diagnostic overlay'})
manifest={'release':'BL-R33','baseline':'BL-R32 immutable','render_scenes':created,'geometry_changes':[],'review_only_targets':['18th upper-stair riser at 7.625in - endpoint callout only; geometry not committed','roof enclosure 16ft1.5in x12ft4.25in - approximate center only; exact placement unverified'],'sketchup_native_inspection':'BLOCKED: SketchUp 2025 license/trial activation unavailable; source candidate preserved unchanged','render_settings':{'engine':'BLENDER_EEVEE','raytracing':True,'fast_gi':True,'samples':96,'shadow_pool':'2048','shadow_rays':4,'shadow_steps':12,'color_management':'AgX Medium High Contrast'}}
with open(os.path.join(root,'R33_BUILD_MANIFEST.json'),'w',encoding='utf-8') as f: json.dump(manifest,f,indent=2)
outblend=os.path.join(root,'Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend'); bpy.context.window.scene=review; bpy.ops.wm.save_as_mainfile(filepath=outblend)
for item in created:
 sc=bpy.data.scenes[item['scene']]; bpy.context.window.scene=sc; sc.render.filepath=os.path.join(renders,item['file']); bpy.ops.render.render(write_still=True); print('RENDERED',sc.name,sc.render.filepath)
bpy.ops.wm.save_as_mainfile(filepath=outblend); print('R33 COMPLETE',outblend,'scenes',len(created))
