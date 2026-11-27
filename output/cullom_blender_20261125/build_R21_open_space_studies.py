import bpy, json
from pathlib import Path
from mathutils import Vector

SRC=Path(bpy.data.filepath).resolve()
OUT=SRC.parent.parent/'delivery_R21'; OUT.mkdir(exist_ok=True)
DEST=OUT/'Cullom_Phase1_R21_Final_Property_Open_Space_Studies.blend'
base=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
if base is None: raise RuntimeError('R20 Phase 1 scene not found')

def mat(name,color,rough=.8,metal=0):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 if bs: bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metal
 return m

def box(name,loc,dims,ma,coll):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=dims
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection): c.objects.unlink(o)
 coll.objects.link(o); o.data.materials.append(ma); return o

def curve_line(name,coords,bevel,ma,coll,cyclic=False):
 cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=bevel; cu.bevel_resolution=2
 sp=cu.splines.new('POLY'); sp.points.add(len(coords)-1)
 for p,co in zip(sp.points,coords): p.co=(*co,1)
 sp.use_cyclic_u=cyclic
 ob=bpy.data.objects.new(name,cu); coll.objects.link(ob); ob.data.materials.append(ma); return ob

def txt(name,body,loc,size,ma,coll):
 cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.extrude=0
 ob=bpy.data.objects.new(name,cu); ob.location=loc; coll.objects.link(ob); ob.data.materials.append(ma); return ob

def add_diagram(scene_name,option):
 s=bpy.data.scenes.new(scene_name)
 c=bpy.data.collections.new('R21 | Zoning diagram | '+option); s.collection.children.link(c)
 # Source dimensions from Phase 1 / Phase 2 plan v2, converted to meters.
 ft=.3048; yard_w=32.06*ft; yard_d=24.08*ft; garage_w=(12 if option=='A' else 20)*ft; garage_d=(20 if option=='A' else 22)*ft
 garage_color=mat('R21 | Diagram garage '+option,(.28,.32,.35),.75)
 yard_edge=mat('R21 | Diagram yard boundary',(.18,.20,.22),.8)
 open_fill=mat('R21 | Diagram 225SF open space',(.36,.58,.43),.9)
 circle_mat=mat('R21 | Diagram 15ft circle',(.95,.58,.12),.45,.15)
 zone_edge=mat('R21 | Diagram open space outline',(.20,.46,.30),.7)
 text_mat=mat('R21 | Diagram annotation',(.08,.09,.10),.9)
 ground=mat('R21 | Diagram background',(.91,.91,.88),.95)
 box('R21 | diagram background',(yard_w/2,yard_d/2,-.16),(yard_w+2,yard_d+2,.12),ground,c)
 box('R21 | required rear yard envelope',(yard_w/2,yard_d/2,-.075),(yard_w,yard_d,.08),None,c).data.materials.append(ground)
 yard_pts=[(0,0,.01),(yard_w,0,.01),(yard_w,yard_d,.01),(0,yard_d,.01)]
 curve_line('R21 | rear yard boundary - schematic',yard_pts,.035,yard_edge,c,True)
 # Garage is placed on the Oakley-side half in this zoning fit diagram. The opposite side is kept clear.
 box('R21 | garage footprint '+option,(garage_w/2,yard_d/2,.04),(garage_w,garage_d,.08),garage_color,c)
 # 15x15 ft clear open-space test square and a 15 ft diameter circle; source requires 225 SF + 15 ft circle.
 zone=15*ft; zc_x=garage_w+(yard_w-garage_w)/2; zc_y=yard_d/2
 box('R21 | 225 SF clear open-space test area',(zc_x,zc_y,.015),(zone,zone,.035),open_fill,c)
 corners=[(zc_x-zone/2,zc_y-zone/2,.06),(zc_x+zone/2,zc_y-zone/2,.06),(zc_x+zone/2,zc_y+zone/2,.06),(zc_x-zone/2,zc_y+zone/2,.06)]
 curve_line('R21 | 225 SF open-space boundary',corners,.025,zone_edge,c,True)
 r=7.5*ft
 pts=[(zc_x+r*__import__('math').cos(i*2*__import__('math').pi/96),zc_y+r*__import__('math').sin(i*2*__import__('math').pi/96),.10) for i in range(96)]
 curve_line('R21 | 15 ft diameter open-space circle',pts,.035,circle_mat,c,True)
 # Dimension witness lines around the 15x15 clear zone.
 curve_line('R21 | 15 ft zone dimension horizontal',[(zc_x-zone/2,zc_y-zone/2-.28,.1),(zc_x+zone/2,zc_y-zone/2-.28,.1)],.012,text_mat,c)
 curve_line('R21 | 15 ft zone dimension vertical',[(zc_x+zone/2+.28,zc_y-zone/2,.1),(zc_x+zone/2+.28,zc_y+zone/2,.1)],.012,text_mat,c)
 txt('R21 | title','PHASE 2A - REAR YARD OPEN-SPACE TEST',(.2,yard_d+1.15,.03),.35,text_mat,c)
 txt('R21 | lot label','Required rear yard: 32.06 ft x 24.08 ft (Nov 24 strategy)',(.2,yard_d+.65,.03),.22,text_mat,c)
 txt('R21 | garage label',f'GARAGE OPTION {option}: {12 if option=="A" else 20} ft x {20 if option=="A" else 22} ft',(.2,yard_d+.25,.03),.22,text_mat,c)
 txt('R21 | open space label','225 SF CLEAR AREA + 15 FT DIAMETER CIRCLE',(zc_x-zone/2,zc_y-zone/2-.85,.12),.18,text_mat,c)
 txt('R21 | disclaimer','SCHEMATIC FIT DIAGRAM - NOT A SURVEY / NOT A SETBACK OR ZONING APPROVAL',(.2,-.35,.03),.16,text_mat,c)
 txt('R21 | conclusion',('STRATEGY: 15 FT CIRCLE CAN FIT IN REMAINING WEST-SIDE AREA' if option=='A' else 'STRATEGY: 15 FT CIRCLE DOES NOT FIT; ADMINISTRATIVE ADJUSTMENT REQUIRED'),(.2,-.72,.03),.18,text_mat,c)
 # Camera and orthographic framing
 camd=bpy.data.cameras.new(scene_name+' Camera Data'); cam=bpy.data.objects.new(scene_name+' Camera',camd); s.collection.objects.link(cam)
 cam.location=(yard_w/2,yard_d/2,35); target=Vector((yard_w/2,yard_d/2,0)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=max(yard_w+3,(yard_d+3.6)*1.5)
 ld=bpy.data.lights.new(scene_name+' Area Light Data','AREA'); ld.energy=9000; ld.shape='DISK'; ld.size=22
 lo=bpy.data.objects.new(scene_name+' Area Light',ld); lo.location=(yard_w/2,yard_d/2,22); s.collection.objects.link(lo); lo.rotation_euler=(Vector((yard_w/2,yard_d/2,0))-lo.location).to_track_quat('-Z','Y').to_euler()
 s.world=bpy.data.worlds.new(scene_name+' World') if s.world is None else s.world
 s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.8,.8,.8,1); s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.8
 s.camera=cam; s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=1800; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'
 s['source']='2300 W Cullom Phase 1 and Phase 2 plan v2, Nov 24 2026, Section 6 Phase 2A'; s['source_status']='Planning direction, not issued permit; dimensions from source plan'; s['not_for_construction']=True
 s['yard_dimensions_ft']=[32.06,24.08]; s['garage_dimensions_ft']=[12,20] if option=='A' else [20,22]; s['open_space_area_sf']=225; s['open_space_circle_diameter_ft']=15; s['status']='schematic zoning fit test; exact siting not survey-located'
 return s

scene_a=add_diagram('R21 | Phase 2A open-space test - Garage A', 'A')
scene_b=add_diagram('R21 | Phase 2A open-space test - Garage B', 'B')
# Preserve R20 model scenes and all accepted geometry. Set active scene to the original Phase 1 scene.
if bpy.context.window: bpy.context.window.scene=base
receipt={'revision':'BL-R21','baseline':'BL-R20','native_source':SRC.name,'change':'Added two separate, dimensionally scaled Phase 2A rear-yard open-space test scenes based on Nov 24 strategy v2 Section 6. No geometry in the R20 building or garage alternatives was moved or approved.','source_dimensions':{'rear_yard_ft':[32.06,24.08],'required_open_space_sf':225,'required_circle_diameter_ft':15,'option_A_garage_ft':[12,20],'option_B_garage_ft':[20,22]},'scenes':[scene_a.name,scene_b.name],'limitations':['The diagram tests the source-stated dimensional fit only; it is not a surveyed site layout.','Exact lot orientation, 15 ft circle location, setbacks, driveway access, curb cut and zoning interpretation remain professional coordination holds.','Option A is source-described as fitting by right subject to Oakley side line and west-side open area; Option B is source-described as needing administrative adjustment because no 15 ft circle remains.','No owner option selection, zoning approval or permit approval is implied.']}
(OUT/'R21_OPEN_SPACE_STUDY_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
(OUT/'README_R21.md').write_text('''# BL-R21 — Phase 2A Rear-Yard Open-Space Test\n\nBL-R21 is a successor to BL-R20. It retains the native R20 building, site context, both unselected garage alternatives and all existing scenes. The only new geometry is two separate diagram scenes that test the source-stated Phase 2A rear-yard dimensions.\n\nSource: `2300 W Cullom Phase 1 and Phase 2 plan v2 (Nov 24)`, Section 6. It states a 32.06 ft x 24.08 ft required rear yard, 225 SF of open space with a 15 ft circle, a 12 ft x 20 ft one-car garage that fits by right if the Oakley side line is maintained and the circle stays west, and a 20 ft x 22 ft detached two-car garage that leaves no room for the circle and requires an administrative adjustment.\n\nThe new scenes are dimensionally scaled diagrams, not a survey-based siting proposal. They deliberately do not claim setback, curb-cut, zoning or permit compliance.\n\nScenes: `R21 | Phase 2A open-space test - Garage A` and `R21 | Phase 2A open-space test - Garage B`.\n''',encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
print(json.dumps({'saved':str(DEST),'scenes':[s.name for s in bpy.data.scenes if s.name.startswith('R21 |')],'objects':len(bpy.data.objects),'receipt':str(OUT/'R21_OPEN_SPACE_STUDY_RECEIPT.json')},indent=2))
