import bpy, os, json, math, hashlib
from mathutils import Vector

root = os.path.dirname(bpy.data.filepath)
out_dir = os.path.join(os.path.dirname(root), "delivery_R34")
render_dir = os.path.join(out_dir, "renders")
report_dir = os.path.join(out_dir, "reports")
os.makedirs(render_dir, exist_ok=True)
os.makedirs(report_dir, exist_ok=True)

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

src_blend = bpy.data.filepath
baseA = bpy.data.scenes.get('R21 | Phase 2A open-space test - Garage A')
baseB = bpy.data.scenes.get('R21 | Phase 2A open-space test - Garage B')
if not baseA or not baseB:
    raise RuntimeError('Existing R21 Garage A/B open-space diagnostic scenes not found')

scene = bpy.data.scenes.new('R34 | Phase 2 garage and open-space comparison - schematic only')
scene['release']='BL-R34'
scene['status']='SCHEMATIC REVIEW ONLY - NOT SURVEY LOCATED / NOT ZONING APPROVED / NOT FOR CONSTRUCTION'
scene['source']='Nov 24 Phase 1 and Phase 2 plan v2; existing R21 Garage A/B open-space tests; no new siting or zoning determination.'
scene['open_space_requirement']='225 SF at grade within rear yard; 15 ft diameter circle; driveway area excluded; exact site fit requires signed survey.'
scene['phase2A_option_A']='One-car Oakley-side garage approx 12 ft x 20 ft / 240 SF; prior R21 diagram shows a 15 ft circle in adjacent open area. Curb cut and parcel setback remain holds.'
scene['phase2A_option_B']='Two-car detached garage approx 20 ft x 22 ft / 440 SF; under approximate 463 SF accessory coverage, but source strategy states it leaves no room for the 15 ft circle and requires administrative adjustment.'

col = bpy.data.collections.new('R34 | Phase 2 comparison - schematic only')
scene.collection.children.link(col)

def add_object(src, dx=0.0, dy=0.0):
    ob=src.copy()
    if src.data: ob.data=src.data.copy()
    col.objects.link(ob)
    ob.name='R34 | '+src.name
    ob.location.x += dx
    ob.location.y += dy
    ob['review_only']=True
    ob['not_for_construction']=True
    return ob

# Preserve the actual existing R21 diagnostic geometry, separated into two labelled panels.
for ob in baseA.objects:
    if ob.type not in {'CAMERA','LIGHT'}:
        add_object(ob, dx=0.0)
for ob in baseB.objects:
    if ob.type not in {'CAMERA','LIGHT'}:
        add_object(ob, dx=14.0)

def text_obj(name, body, loc, size=0.42):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.extrude=0.0; cu.align_x='LEFT'
    ob=bpy.data.objects.new(name,cu); col.objects.link(ob); ob.location=loc; ob['review_only']=True; ob['not_for_construction']=True
    mat=bpy.data.materials.get('R34 | Review text')
    if mat is None:
        mat=bpy.data.materials.new('R34 | Review text'); mat.diffuse_color=(0.035,0.045,0.06,1)
    cu.materials.append(mat)
    return ob

text_obj('R34 | Option A label','PHASE 2A / OPTION A\nONE CAR - OAKLEY SIDE\nAPPROX. 12 x 20 FT / 240 SF\nR21 SCHEMATIC TEST - CIRCLE SHOWN',(-0.8,-1.3,0.05),0.34)
text_obj('R34 | Option B label','PHASE 2A / OPTION B\nTWO CAR - DETACHED\nAPPROX. 20 x 22 FT / 440 SF\nSOURCE STRATEGY: 15 FT CIRCLE DOES NOT FIT', (13.2,-1.3,0.05),0.34)
text_obj('R34 | General code note','REAR YARD OPEN SPACE: 225 SF + 15 FT DIAMETER CIRCLE AT GRADE\nDRIVEWAYS DO NOT COUNT. ACCESSORY BUILDING COVERAGE LIMIT IS APPROX. 463 SF PER NOV 24 STRATEGY.\nNOT A SURVEYED SITE PLAN: NO GARAGE LOCATION, CURB CUT, SETBACK OR ENTITLEMENT IS APPROVED.',(0.0,-4.8,0.05),0.32)

cam_data=bpy.data.cameras.new('R34 | Phase 2 comparison camera data')
cam=bpy.data.objects.new('R34 | Phase 2 comparison camera',cam_data); col.objects.link(cam)
cam.location=(8.0,1.2,28.0); cam.rotation_euler=(0.0,0.0,0.0); cam_data.type='ORTHO'; cam_data.ortho_scale=24.5; cam_data.lens=50; cam_data.clip_end=100
scene.camera=cam
light_data=bpy.data.lights.new('R34 | comparison area light data','AREA'); light=bpy.data.objects.new('R34 | comparison area light',light_data); col.objects.link(light); light.location=(8,1,20); light_data.energy=1800; light_data.shape='DISK'; light_data.size=16
scene.render.engine='BLENDER_EEVEE'
scene.eevee.use_raytracing=True; scene.eevee.use_fast_gi=True; scene.eevee.taa_render_samples=96
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.view_settings.exposure=0.0
scene.render.resolution_x=2600; scene.render.resolution_y=1500; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.render.image_settings.color_depth='8'; scene.render.image_settings.compression=15
render_path=os.path.join(render_dir,'R34_Phase2A_Garage_OpenSpace_Comparison_Diagnostic.png')
scene.render.filepath=render_path

out_blend=os.path.join(out_dir,'Cullom_Phase1_R34_Integrated_Coordination_Review.blend')
bpy.context.window.scene=scene
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)

report={
 'project':'2300 W Cullom Avenue','job':'26-030','revision':'BL-R34','baseline':'BL-R33 working successor; BL-R32 preserved',
 'source_blend':src_blend,'source_blend_sha256':sha256(src_blend),'output_blend':out_blend,
 'output_blend_sha256':sha256(out_blend),'render':render_path,'render_sha256':sha256(render_path),
 'render_bytes':os.path.getsize(render_path),'scene':scene.name,'scene_objects':len(scene.objects),
 'scope':'Phase 2A one-car and two-car detached open-space comparison only; Phase 1 architecture and all other scenes retained from R33.',
 'limitations':['R21 source option diagrams are schematic and not survey located.','No site fit, setback, curb cut, driveway or entitlement is approved.','225 SF at-grade open space and 15 ft circle are source-stated criteria, not a compliance determination.','Two-car detached option is described by the Nov 24 strategy as requiring an administrative adjustment because the 15 ft circle does not fit.','Structural, foundation, CMU reinforcement, lintel, fire separation, roof drainage and waterproofing remain engineering/coordination holds.']
}
with open(os.path.join(report_dir,'R34_PHASE2_REVIEW_RECEIPT_R01.json'),'w',encoding='utf-8') as f: json.dump(report,f,indent=2)
print('R34_BLEND',out_blend,os.path.getsize(out_blend),report['output_blend_sha256'])
print('R34_RENDER',render_path,os.path.getsize(render_path),report['render_sha256'])
print('R34_SCENE_OBJECTS',len(scene.objects))
