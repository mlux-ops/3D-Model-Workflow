import bpy, json, math, hashlib
from pathlib import Path
from mathutils import Vector

ROOT=Path(bpy.data.filepath).resolve().parent.parent
OUT=ROOT/'delivery_R20'
OUT.mkdir(exist_ok=True)
SRC=Path(bpy.data.filepath).resolve()
DEST=OUT/'Cullom_Phase1_R20_Final_Property_Garage_Options.blend'
IN=0.0254
base_scene=bpy.context.scene
if base_scene.name!='01 | Phase1 Nov25 - R18 extended adjacent context':
    base_scene=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
if base_scene is None: raise RuntimeError('R19 controlling scene missing')
if bpy.context.window: bpy.context.window.scene=base_scene

def mat(name,color,rough=0.8,metal=0.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Base Color'].default_value=(*color,1)
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
    return m

def add_coll(name,parent):
    c=bpy.data.collections.new(name); parent.children.link(c); return c

def box(name,center,size,material,coll,props=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object; o.name=name; o.dimensions=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    # move object out of temporary active collection into the intended option collection
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o)
    if material: o.data.materials.append(material)
    for k,v in (props or {}).items(): o[k]=v
    return o

def cyl(name,center,radius,depth,material,coll,props=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=radius,depth=depth,location=center)
    o=bpy.context.object; o.name=name
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o)
    if material:o.data.materials.append(material)
    for k,v in (props or {}).items():o[k]=v
    return o

def label_empty(name,loc,coll,props):
    o=bpy.data.objects.new(name,None); o.empty_display_type='CUBE'; o.empty_display_size=.25; o.location=loc; coll.objects.link(o)
    o.hide_render=True
    for k,v in props.items():o[k]=v
    return o

def add_garage(option,footprint_x_ft,footprint_y_ft,origin_x_ft,origin_y_ft,door_width_ft,door_side='x_min'):
    # Coordinate basis follows the R19 local model: X is the long lot axis, Y is the lot width.
    # Approximate rear-yard locator is interpreted from the existing model envelope and GIS context,
    # not a signed survey. The exact location and curb cut remain design holds.
    name=f'PHASE 2 | Garage Option {option} | NOT SELECTED'
    c=add_coll(name,base_scene.collection)
    L=footprint_x_ft*0.3048; W=footprint_y_ft*0.3048
    x0=origin_x_ft*0.3048; y0=origin_y_ft*0.3048
    x1=x0+L; y1=y0+W
    z0=0.10; wall_h=2.35; roof_t=.20; wall_t=.2032
    meta={'phase':'PHASE 2','permit_scope':'Separate garage permit; excluded from Phase 1 main-building permit','option':option,'selection_status':'NOT SELECTED','evidence_class':'SCHEMATIC DESIGN-INTENT GEOMETRY','not_for_construction':True,'site_locator':'Approximate only; signed survey/site plan required','structural_status':'HOLD - no sealed garage structural design','source':'Nov 24 Phase 1/Phase 2 strategy v2; preliminary Nov 23 structural summary used only for coordination flags'}
    concrete=mat(f'R20 | Garage {option} concrete',(.43,.44,.42),.9)
    masonry=mat(f'R20 | Garage {option} CMU design intent',(.57,.57,.54),.88)
    roofmat=mat(f'R20 | Garage {option} roof membrane study',(.18,.20,.21),.7)
    door_mat=mat(f'R20 | Garage {option} overhead door',(.27,.29,.30),.65,.25)
    metal=mat(f'R20 | Garage {option} trim',(.16,.18,.19),.5,.6)
    glass=mat(f'R20 | Garage {option} glazing',(.25,.40,.47),.2,.1)
    # slab, with graphic footprint dimensions from strategy
    box(f'R20 | Garage {option} | floor slab',( (x0+x1)/2,(y0+y1)/2,z0-.10),(L,W,.20),concrete,c,{**meta,'assembly':'Schematic slab only; foundation and footing design held'})
    # rear and side wall panels; front wall broken around overhead door
    door_w=door_width_ft*.3048; door_h=2.13 # 7ft design note; track/opener conflict remains held
    if door_side=='x_min':
        # far and near long walls along X; back wall at x_max; front end wall at x_min with overhead door
        box(f'R20 | Garage {option} | north side wall',( (x0+x1)/2,y1-wall_t/2,z0+wall_h/2),(L,wall_t,wall_h),masonry,c,{**meta,'assembly':'8 in CMU concept only; reinforcement and fire rating held'})
        box(f'R20 | Garage {option} | south side wall',( (x0+x1)/2,y0+wall_t/2,z0+wall_h/2),(L,wall_t,wall_h),masonry,c,{**meta,'assembly':'8 in CMU concept only; reinforcement and fire rating held'})
        box(f'R20 | Garage {option} | rear wall',(x1-wall_t/2,(y0+y1)/2,z0+wall_h/2),(wall_t,W,wall_h),masonry,c,{**meta,'assembly':'8 in CMU concept only; footing/lot-line/fire separation held'})
        side_door_w=.9144; side_door_h=2.032
        # split front wall around 9ft/16ft overhead opening and leave head band
        side=(W-door_w)/2
        box(f'R20 | Garage {option} | front jamb wall L',(x0+wall_t/2,y0+side/2,z0+wall_h/2),(wall_t,side,wall_h),masonry,c,meta)
        box(f'R20 | Garage {option} | front jamb wall R',(x0+wall_t/2,y1-side/2,z0+wall_h/2),(wall_t,side,wall_h),masonry,c,meta)
        box(f'R20 | Garage {option} | overhead door head',(x0+wall_t/2,(y0+y1)/2,z0+door_h+(wall_h-door_h)/2),(wall_t,door_w,wall_h-door_h),masonry,c,{**meta,'assembly':'Header/lintel schematic only; engineer design required'})
        # overhead door leaf and four horizontal panel seams
        box(f'R20 | Garage {option} | overhead door leaf',(x0+wall_t/2,(y0+y1)/2,z0+door_h/2),(.055,door_w-.05,door_h-.05),door_mat,c,{**meta,'opening_width_ft':door_width_ft,'opening_height_ft':7.0,'track_opener':'HOLD - structural headroom conflict'})
        for j in range(1,4):
            box(f'R20 | Garage {option} | overhead door panel seam {j}',(x0+wall_t/2-.03,(y0+y1)/2,z0+door_h*j/4),(.018,door_w-.08,.012),metal,c,meta)
        # small side service door at rear half; its position is visual only
        sx=x0+L*.70; sy=y0+wall_t/2
        box(f'R20 | Garage {option} | side service door',(sx,sy,z0+side_door_h/2),(.90,.055,side_door_h),door_mat,c,{**meta,'opening':'Nominal 3 ft x 6 ft 8 in visual placeholder; exact schedule held'})
        # a small fixed high-level window on opposite wall, visual study only
        wx=x0+L*.68; wy=y1-wall_t/2
        box(f'R20 | Garage {option} | high window glazing',(wx,wy,z0+1.85),(.75,.04,.35),glass,c,{**meta,'window':'Visual-only; no opening schedule source'})
    # roof plane and parapet / fascia
    box(f'R20 | Garage {option} | flat roof assembly',( (x0+x1)/2,(y0+y1)/2,z0+wall_h+roof_t/2),(L+.20,W+.20,roof_t),roofmat,c,{**meta,'assembly':'Roof mass only; joists, deck, membrane, drainage and load design held'})
    # fascia trim around perimeter
    box(f'R20 | Garage {option} | front fascia',(x0,(y0+y1)/2,z0+wall_h+roof_t/2),(.08,W+.20,roof_t),metal,c,meta)
    # approach apron, conceptual; no curb cut or driveway alignment implied
    apron_l=2.4
    box(f'R20 | Garage {option} | conceptual access apron',(x0-apron_l/2,(y0+y1)/2,.025),(apron_l,W+.6,.05),concrete,c,{**meta,'access_status':'CONCEPTUAL ACCESS ZONE ONLY','curb_cut':'NOT APPROVED / NOT LOCATED'})
    # perimeter footprint witness at slab edges
    label_empty(f'R20 | Garage {option} | footprint and survey hold',( (x0+x1)/2,(y0+y1)/2,z0+.15),c,{**meta,'footprint_ft':[footprint_x_ft,footprint_y_ft],'garage_sf':footprint_x_ft*footprint_y_ft})
    # open-space and setback are independent graphic witnesses, not code certification
    label_empty(f'R20 | Garage {option} | setback/open-space review hold',(x0,y0,z0),c,{**meta,'rear_yard_open_space_circle':'15 ft circle overlay requires exact signed survey and architect/zoning confirmation','setbacks':'NOT VERIFIED'})
    return c,{'option':option,'footprint_ft':[footprint_x_ft,footprint_y_ft],'area_sf':footprint_x_ft*footprint_y_ft,'origin_local_ft':[origin_x_ft,origin_y_ft],'door_width_ft':door_width_ft,'door_height_ft':7.0,'status':'NOT SELECTED; PHASE 2 ONLY','collection':c.name}

# Existing local model context: current house slab reaches X ~= 61.9 ft; plot rear boundary is approx. 86 ft deep.
# Garage footprints start at X=65 ft, leaving a nominal 3 ft 1 in separation to the house's rear extent.
# Y origins are visual locators within the approximate 32 ft lot width; exact siting awaits signed survey.
coll_a,meta_a=add_garage('A - ONE CAR',12,20,65,6,9,'x_min')
coll_b,meta_b=add_garage('B - TWO CAR DETACHED',20,22,64,1,16,'x_min')

# Phase 2 model index and scope metadata, plus separate render scenes with one option visible at a time.
base_scene['R20_phase_strategy']='Phase 1 main building permit separate from Phase 2 garage permit; Blender represents final-property composition.'
base_scene['R20_garage_options']='Option A and Option B stored as mutually exclusive collections and separate review scenes; neither selected.'

def link_base_scene(scene):
    for c in list(base_scene.collection.children):
        if c.name not in scene.collection.children.keys(): scene.collection.children.link(c)

def layer_by_name(layer,name):
    if layer is None:return None
    if layer.collection.name==name:return layer
    for child in layer.children:
        found=layer_by_name(child,name)
        if found:return found
    return None

def new_option_scene(scene_name,show_a):
    s=bpy.data.scenes.new(scene_name)
    link_base_scene(s)
    if bpy.context.window: bpy.context.window.scene=s
    bpy.context.view_layer.update()
    la=layer_by_name(s.view_layers[0].layer_collection,coll_a.name)
    lb=layer_by_name(s.view_layers[0].layer_collection,coll_b.name)
    if la:la.exclude=not show_a
    if lb:lb.exclude=show_a
    s.render.engine='BLENDER_EEVEE'
    s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='AgX'
    # Create orthographic option camera looking from front / southeast toward the property.
    cam_data=bpy.data.cameras.new(scene_name+' Camera')
    cam=bpy.data.objects.new(scene_name+' Camera',cam_data); s.collection.objects.link(cam)
    target=Vector((14.5,4.9,1.8))
    cam.location=(14.5,4.9,38.0)
    direction=target-Vector(cam.location); cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'; cam.data.ortho_scale=29.0
    s.camera=cam
    return s

scene_a=new_option_scene('R20 | Final property - Phase 2 Garage Option A',True)
scene_b=new_option_scene('R20 | Final property - Phase 2 Garage Option B',False)

# Base R19 scene is kept as Phase 1/main-building scene with both Phase 2 alternatives excluded.
for layer in base_scene.view_layers:
    la=layer_by_name(layer.layer_collection,coll_a.name); lb=layer_by_name(layer.layer_collection,coll_b.name)
    if la:la.exclude=True
    if lb:lb.exclude=True

receipt={'revision':'BL-R20','baseline':'BL-R19','source_native':SRC.name,'phase_strategy':'Owner direction 2026-11-26: Phase 1 main building only; Phase 2 separate garage permit; Blender master represents final property.','garage_options':[meta_a,meta_b],
         'integration':'Two separate mutually exclusive garage option collections, each with a separate final-property review scene. Existing R19 main building, doors, W104/W108/W113, roof pavers, covered-roof design intent, context, cameras, materials and packed images retained.',
         'siting_basis':'Approximate local rear-yard locator inferred from existing model extents and Nov 24 strategy; not signed survey. Footprints and access apron are schematic; no curb cut or setbacks asserted.',
         'not_for_construction':True,'holds':['Exact siting and 15 ft rear-yard open-space circle','Setbacks and Oakley-side access','CDOT curb cut and driveway alignment','Garage wall/footing/fire separation/lot-line conditions','Overhead door track/opener headroom','Roof structure, drainage and foundation','Owner/architect selection between A and B']}
(OUT/'R20_GARAGE_OPTIONS_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
(OUT/'R20_GARAGE_OPTIONS_SOURCE_RECONCILIATION.md').write_text('''# BL-R20 Phase 2 Garage Option Integration\n\nThe owner clarified on 2026-11-26 that the main building and garage are permitted separately: Phase 1 is the main building only; Phase 2 adds the garage; the Blender master represents the final property.\n\nTwo mutually exclusive Phase 2 alternatives are integrated as separate collections and separate final-property review scenes:\n\n- Option A: 12 x 20 ft, one-car, Oakley-side strategy option (240 SF).\n- Option B: 20 x 22 ft, two-car detached strategy option (440 SF).\n\nThe approximate local model placement is schematic and based on the existing site/building extents, not a signed survey. The model includes floor slab, perimeter walls, overhead door, service door, high window, flat-roof mass, fascia and conceptual access apron. The 8 in CMU concept is a visual design-intent representation only; no reinforcement, footing, lintel, track/opener, fire-rating or structural design is asserted.\n\nThe Nov 24 Phase 1/Phase 2 strategy v2 controls the option dimensions. The older Nov 17 CS-5A/CS-5B are superseded design history for these option footprints. The preliminary Nov 23 structural summary is used only to record headroom and lot-line/fire/footing holds.\n\nPhase 1 permit scene excludes both options. The Blender final-property option scenes include one garage alternative at a time. Neither is selected or approved.\n''',encoding='utf-8')

bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
print(json.dumps({'saved':str(DEST),'objects_added':sum(1 for o in bpy.data.objects if o.name.startswith('R20 |')),'scenes':[s.name for s in bpy.data.scenes],'options':[meta_a,meta_b],'receipt':str(OUT/'R20_GARAGE_OPTIONS_RECEIPT.json')},indent=2))
