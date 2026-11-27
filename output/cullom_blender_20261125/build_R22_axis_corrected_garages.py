import bpy, json, math
from pathlib import Path
from mathutils import Vector, Matrix
SRC=Path(bpy.data.filepath).resolve(); ROOT=SRC.parent.parent; OUT=ROOT/'delivery_R22'; OUT.mkdir(exist_ok=True)
DEST=OUT/'Cullom_Phase1_R22_Survey_Coordination_Garage_Axis_Correction.blend'
if DEST.exists(): raise RuntimeError('R22 already exists; inspect first')
phase1=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
if not phase1: raise RuntimeError('Phase 1 scene missing')
ca=bpy.data.collections.get('PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED'); cb=bpy.data.collections.get('PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED')
if not ca or not cb: raise RuntimeError('Garage collections missing')
FT=.3048
bpy.context.view_layer.update()
def pts_for(c):
    pts=[]
    for o in c.objects:
        if o.type=='MESH': pts.extend([o.matrix_basis @ Vector(v) for v in o.bound_box])
    if not pts: raise RuntimeError('No meshes in '+c.name)
    return pts
def center_for(c):
    p=pts_for(c)
    return Vector(((min(v.x for v in p)+max(v.x for v in p))/2,(min(v.y for v in p)+max(v.y for v in p))/2,0))
def transform_option(c, target_ft, depth_ft, width_ft, option):
    bpy.context.view_layer.update(); old=center_for(c); R=Matrix.Rotation(-math.pi/2,4,'Z')
    for o in list(c.objects):
        o.location=old+(R.to_3x3()@(o.location-old))
        o.rotation_euler.rotate(R.to_3x3().to_quaternion())
    bpy.context.view_layer.update(); now=center_for(c); desired=Vector((target_ft[0]*FT,target_ft[1]*FT,0)); delta=desired-now
    for o in c.objects: o.location.x+=delta.x; o.location.y+=delta.y
    bpy.context.view_layer.update(); b=pts_for(c); bounds=[[min(v[i] for v in b) for i in range(3)],[max(v[i] for v in b) for i in range(3)]]
    dims=[bounds[1][i]-bounds[0][i] for i in range(3)]
    # Mesh dimensions are now depth along X and width along Y; fascia/roof overhang excluded from nominal slab witness.
    for o in c.objects:
        o['R22_axis_correction']='Plan axes corrected: X=lot depth, Y=lot width toward Oakley'
        o['R22_siting_status']='SCHEMATIC - NOT SURVEY LOCATED / NOT ZONING APPROVED'
        o['R22_not_for_construction']=True
    c['R22_footprint_depth_ft']=depth_ft; c['R22_footprint_width_ft']=width_ft; c['R22_footprint_sf']=depth_ft*width_ft
    c['R22_siting_status']='SCHEMATIC / NOT SURVEY LOCATED / NOT APPROVED'
    return {'option':option,'old_center_m':[round(old.x,4),round(old.y,4)],'target_center_m':[round(desired.x,4),round(desired.y,4)],'bounds_m':[[round(x,4) for x in row] for row in bounds],'bounds_dimensions_m':[round(x,4) for x in dims],'nominal_depth_ft':depth_ft,'nominal_width_ft':width_ft,'area_sf':depth_ft*width_ft}
meta_a=transform_option(ca,(76,26),20,12,'A'); meta_b=transform_option(cb,(75,15.5),22,20,'B')
# New review scenes link all base content except both alternatives, then add only the selected option.
def look_at(cam,target): cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def make_scene(name,active,center,scale):
    s=bpy.data.scenes.new(name)
    for c in list(phase1.collection.children):
        if c.name not in (ca.name,cb.name): s.collection.children.link(c)
    s.collection.children.link(active)
    cd=bpy.data.cameras.new(name+' Camera Data'); cam=bpy.data.objects.new(name+' Camera',cd); s.collection.objects.link(cam)
    target=Vector((center[0]*FT,center[1]*FT,1.2)); cam.location=target+Vector((-17,-22,24)); look_at(cam,target); cd.type='ORTHO'; cd.ortho_scale=scale; s.camera=cam
    s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'
    s['R22_scope']='Final property scene; one unselected Phase 2 garage option only'; s['R22_not_for_construction']=True
    return s
sc_a=make_scene('R22 | Final property - Garage Option A axis corrected',ca,(76,26),34)
sc_b=make_scene('R22 | Final property - Garage Option B axis corrected',cb,(75,15.5),40)
# Phase 1 root never links either garage collection.
for c in (ca,cb):
    if c.name in phase1.collection.children: phase1.collection.children.unlink(c)
phase1['R22_phase1_scope']='Main building only; both Phase 2 garage alternatives excluded'
receipt={'revision':'BL-R22','baseline':'BL-R21','native_source':SRC.name,'native_output':DEST.name,'change_summary':'Corrected garage plan axes so X follows lot depth and Y follows lot width toward Oakley. New mutually exclusive R22 final-property scenes link only their selected garage option. Phase 1 root excludes both garage alternatives. R18-R21 release files are untouched.','coordinate_basis':{'X':'lot depth from Cullom frontage toward rear','Y':'lot width toward Oakley side','status':'schematic local registration; not a survey coordinate transformation'},'garage_options':[meta_a,meta_b],'scenes':[sc_a.name,sc_b.name],'phase1':{'scene':phase1.name,'garage_A_linked':False,'garage_B_linked':False},'source_authority':{'Nov24_strategy_v2':'32.06 x 86 ft lot; options 12 x 20 and 20 x 22 ft','Nov19_plat_pdf':'retrieved and inspected, SHA-256 63127D58947989CB235D215A10049AD25C6A65FA246D399477C3B083B8BA01F4; no local EPSG:3435 registration yet','G0.6':'explicit surveyor placeholder','G0.7':'GIS-derived block exhibit, approximate / field verify'},'holds':['Exact survey coordinate transformation and parcel corner placement','Oakley curb cut/CDOT permit','225 SF / 15 ft circle compliance at final surveyed siting','Side/rear setbacks and 4310 N Oakley reversed-corner interpretation','Garage structure, reinforcement, lintels, roof drainage, foundations and fire separation','Overhead door track/opener headroom','Owner selection'],'not_for_construction':True}
(OUT/'R22_BUILD_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
(OUT/'R22_SOURCE_RECONCILIATION.md').write_text('''# BL-R22 Source Reconciliation and Garage Axis Correction\n\nBL-R22 is built from BL-R21 and corrects the inherited garage plan axes. X follows lot depth from Cullom toward the rear; Y follows the lot width toward Oakley. Option A is 20 ft deep x 12 ft wide (240 SF); Option B is 22 ft deep x 20 ft wide (440 SF). Two new review scenes link only one option each. The Phase 1 root excludes both.\n\nThe Nov 24 strategy v2 supplies the current option dimensions and 32.06 x 86 ft planning lot. The separately retrieved Nov 19 plat PDF was inspected (SHA-256 `63127D58947989CB235D215A10049AD25C6A65FA246D399477C3B083B8BA01F4`) but has not been georeferenced into the Blender local coordinate system. Permit-set G0.6 explicitly states a licensed surveyor plat is to be provided; G0.7 is explicitly GIS-derived, approximate and to be field verified. Therefore all R22 garage coordinates remain schematic.\n\nOutstanding: exact survey transformation, final parcel corners, side/rear setbacks, Oakley curb-cut/CDOT, 15 ft circle and 225 SF open space at actual siting, 4310 N Oakley reversed-corner review, structural/foundation/fire/roof coordination, door track/opener headroom and owner option selection. Not for construction.\n''',encoding='utf-8')
bpy.context.window.scene=phase1
bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
print(json.dumps(receipt,indent=2))
