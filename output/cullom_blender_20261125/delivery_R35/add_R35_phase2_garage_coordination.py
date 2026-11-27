import bpy, os, json, hashlib, math
from mathutils import Vector

blend=bpy.data.filepath; root=os.path.dirname(blend); renderdir=os.path.join(root,'renders'); reportdir=os.path.join(root,'reports')
scene=bpy.data.scenes.new('R35 | Phase 2 garage structural and fire coordination - schematic only')
scene['status']='PHASE 2 DESIGN ALTERNATIVES ONLY - neither option selected; not for permit, construction or engineering.'
scene['sources']='Nov 24 Phase 1/Phase 2 strategy v2; Nov 23 preliminary structural summary S0.1/S5.0-S5.2; Nov 23 SMEP set; Phase 2 Garage Alternatives and Source Reconciliation R01 (Nov 26).'
scene['authority']='Garage sizes and phasing: Nov 24 strategy. Structural/fire details: preliminary unsealed peer-review input only. Exact siting and assembly not approved.'
col=bpy.data.collections.new('R35 | Phase 2 garage coordination annotations - no construction geometry')
scene.collection.children.link(col)

def mat(name,color):
 m=bpy.data.materials.get(name)
 if m is None: m=bpy.data.materials.new(name)
 m.diffuse_color=(*color,1); m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 if bs: bs.inputs['Base Color'].default_value=(*color,1)
 return m
ink=mat('R35 | Garage coordination dark text',(0.10,0.13,0.17))
red=mat('R35 | Garage coordination hold red',(0.78,0.16,0.12))
amber=mat('R35 | Garage coordination preliminary amber',(0.82,0.46,0.10))
blue=mat('R35 | Garage coordination design blue',(0.12,0.34,0.62))
grey=mat('R35 | Garage coordination neutral',(0.40,0.44,0.49))

def text_obj(name,body,loc,size=0.27,material=ink):
 cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.extrude=0
 o=bpy.data.objects.new(name,cu); col.objects.link(o); o.location=loc; cu.materials.append(material)
 o['phase']='PHASE 2'; o['selected']=False; o['not_for_permit']=True; o['not_for_construction']=True; o['review_only']=True
 return o

def line(name,a,b,thick=0.025,material=grey):
 d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
 cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=thick; cu.bevel_resolution=2
 sp=cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co=(*a,1); sp.points[1].co=(*b,1)
 o=bpy.data.objects.new(name,cu); col.objects.link(o); cu.materials.append(material)
 o['phase']='PHASE 2'; o['selected']=False; o['not_for_permit']=True; o['not_for_construction']=True; o['review_only']=True
 return o

text_obj('R35 | Garage coordination title','2300 W CULLOM - PHASE 2 GARAGE STRUCTURAL / FIRE COORDINATION',(-7.2,0,7.0),0.46,blue)
text_obj('R35 | Garage coordination status','OPTIONS A + B UNSELECTED  |  SCHEMATIC / PRELIMINARY / NOT FOR CONSTRUCTION',(-7.2,0,6.45),0.25,red)

# Option A and B are presented as separate, unlocated footprint references only.
text_obj('R35 | Option A heading','OPTION A - ONE CAR',(-7.1,0,5.55),0.34,blue)
text_obj('R35 | Option A dimensions','12 ft x 20 ft = 240 SF  |  Oakley-side strategy location',(-7.1,0,5.08),0.22,ink)
text_obj('R35 | Option A coordination','8 in CMU concept: wall thickness only, no bond beam / grout / bars / footing / lintel design.\nRear-yard 15 ft open-space circle and 3 ft 8 1/2 in Oakley line remain to be verified at survey siting.',(-7.1,0,4.38),0.21,amber)

text_obj('R35 | Option B heading','OPTION B - TWO CAR DETACHED',(-7.1,0,3.15),0.34,blue)
text_obj('R35 | Option B dimensions','20 ft x 22 ft = 440 SF  |  Detached rear-yard strategy location',(-7.1,0,2.68),0.22,ink)
text_obj('R35 | Option B coordination','8 in CMU concept: wall thickness only, no bond beam / grout / bars / footing / lintel design.\nStrategy source says the 15 ft rear-yard circle is NOT maintained; administrative adjustment identified.',(-7.1,0,1.98),0.21,amber)

text_obj('R35 | Preliminary structural basis heading','PRELIMINARY STRUCTURAL INPUT - NOT SEALED / PEER REVIEW REQUIRED',(0.0,0,5.55),0.30,red)
text_obj('R35 | Structural basis','S0.1 / S5.0-S5.2 (11/23/26)\n- 8 in CMU concept; f\'m 2,000 psi / Type S mortar / grout 2,000 psi / 9 ga joint reinforcement @ 16 in O.C. (basis only)\n- 3,000 psf bearing assumed; geotechnical report required\n- 42 in frost depth; footing sizes and reinforcement by SE\n- Rear lot-line wall / eccentric footing / strap assumptions unresolved\n- Roof-deck live load 100 psf assumption held; verify code\n- Door lintel, wall coping, roof framing and external stair anchorage by SE', (0.0,0,4.88),0.205,ink)

text_obj('R35 | Garage fire heading','FIRE / LOT-LINE COORDINATION HOLDS',(0.0,0,2.78),0.30,red)
text_obj('R35 | Garage fire basis','No tested/listed 1-hour CMU wall assembly or penetration schedule was established by the available preliminary set.\nConfirm applicable lot-line fire separation, wall rating, continuity, opening protection, roof edge/coping, penetrations, door rating and footing projection with architect / code reviewer / SE.\nDo NOT infer that 8 in CMU alone establishes a rated assembly.',(0.0,0,2.12),0.205,red)

text_obj('R35 | Door headroom heading','OVERHEAD DOOR / TRACK / OPENER CONFLICT',(0.0,0,0.45),0.30,red)
text_obj('R35 | Door headroom source','Prior preliminary summary: ceiling approx. +7 ft 1 1/2 in; 7 ft door head leaves only 1 1/2 in above head.\nInsufficient for a conventional track/opener. Working studies: raise deck approx. 1 ft OR 6 ft 6 in door + low-headroom track. Neither approved; verify exact option applicability and supplier cut sheet.',(0.0,0,-0.2),0.205,amber)

text_obj('R35 | Site / approval holds','SITE / APPROVAL HOLDS', (0.0,0,-2.55),0.30,red)
text_obj('R35 | Site basis','No signed survey tie / spot grades; no confirmed Oakley curb cut or CDOT permit; no exact side/rear setbacks; no verified 15 ft circle; no selected garage option.\nDriveway access zones remain conceptual. No garage enters Phase 1 area / FAR or Phase 1 permit scene.',(0.0,0,-3.18),0.205,ink)

# A 1.5-inch diagram only: not a shop drawing or dimensional assertion for either option.
z=0.0; x0=6.1; x1=7.0
line('R35 | 1.5in headroom diagram datum',[x0,0,z],[x1,0,z],0.035,red)
line('R35 | 1.5in headroom dimension',[x0,0,z],[x0,0,z+0.0381],0.035,amber)
text_obj('R35 | 1.5in headroom label','1 1/2 in ONLY\n(track/opener conflict)',(5.65,0,0.38),0.22,red)

camd=bpy.data.cameras.new('R35 | Garage coordination board camera data'); cam=bpy.data.objects.new('R35 | Garage coordination board camera',camd); scene.collection.objects.link(cam)
cam.location=(0,-18,2.2); target=Vector((0,0,2.2)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); camd.type='ORTHO'; camd.ortho_scale=17.0; camd.clip_end=100; scene.camera=cam
ld=bpy.data.lights.new('R35 | Garage coordination board light data','AREA'); light=bpy.data.objects.new('R35 | Garage coordination board light',ld); scene.collection.objects.link(light); light.location=(0,-8,9); ld.energy=1800; ld.size=14
scene.render.engine='BLENDER_EEVEE'; scene.eevee.use_raytracing=True; scene.eevee.use_fast_gi=True; scene.eevee.taa_render_samples=64
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.render.resolution_x=2800; scene.render.resolution_y=1800; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.render.image_settings.color_depth='8'; scene.render.image_settings.compression=12
out=os.path.join(renderdir,'R35_Phase2_Garage_Structural_Fire_Coordination.png'); scene.render.filepath=out
bpy.context.window.scene=scene
bpy.ops.wm.save_as_mainfile(filepath=blend); bpy.ops.render.render(write_still=True); bpy.ops.wm.save_as_mainfile(filepath=blend)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
receipt={'scene':scene.name,'objects':len(scene.objects),'render':out,'render_bytes':os.path.getsize(out),'render_sha256':sha(out),'status':'Phase 2 schematic coordination only; no structural/fire engineering approval or selected alternative.'}
with open(os.path.join(reportdir,'R35_PHASE2_GARAGE_COORDINATION_RECEIPT_R01.json'),'w',encoding='utf-8') as f: json.dump(receipt,f,indent=2)
print('R35_GARAGE_COORD',json.dumps(receipt))
