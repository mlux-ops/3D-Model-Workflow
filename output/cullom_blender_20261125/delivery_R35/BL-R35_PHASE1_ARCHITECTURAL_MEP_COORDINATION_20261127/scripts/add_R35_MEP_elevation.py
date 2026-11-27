import bpy, os, math, hashlib, json
from mathutils import Vector

blend=bpy.data.filepath
root=os.path.dirname(blend)
overlay=bpy.data.collections.get('R35 | Source-bounded coordination overlays - not installation geometry')
if not overlay: raise RuntimeError('R35 overlay collection missing')
scene=bpy.data.scenes.new('R35 | MEP and roof coordination elevation - review only')
scene['status']='Source-dimensioned coordination diagram; not installation geometry.'
scene['basis']='Nov 25 P1_LL/P1_RF DXF; source coordinates converted ft to metres in inherited project axes.'
scene.collection.children.link(overlay)

camd=bpy.data.cameras.new('R35 | MEP elevation camera data')
cam=bpy.data.objects.new('R35 | MEP elevation camera',camd); scene.collection.objects.link(cam)
cam.location=(11.0,-12.0,6.0); target=Vector((11.0,5.0,4.1)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); camd.type='ORTHO'; camd.ortho_scale=18.0; camd.clip_end=100; scene.camera=cam

ld=bpy.data.lights.new('R35 | MEP elevation area light data','AREA'); light=bpy.data.objects.new('R35 | MEP elevation area light',ld); scene.collection.objects.link(light); light.location=(11,-1,15); ld.energy=1800; ld.size=12

mat=bpy.data.materials.get('R35 | Coordination labels')
def label(name,body,loc,size=0.3):
 cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.extrude=0
 o=bpy.data.objects.new(name,cu); scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0)
 if mat: cu.materials.append(mat)
 o['review_only']=True; o['not_for_construction']=True
 return o

label('R35 | elevation title','2300 W CULLOM - NOV 25 SOURCE-BOUNDED MEP CHASE / ROOF COORDINATION',(3.5,-0.2,10.4),0.34)
label('R35 | vertical basis','SCHEMATIC VERTICAL EXTENT: LL SLAB -5\'-2\" TO PARAPET +31\'-4\"; EXACT ROUTES / TERMINATIONS BY SMEP',(3.5,-0.2,9.9),0.22)
label('R35 | CH1 note','CH-1 16x8: F-1 VENT + LINE SETS',(4.0,-0.2,7.7),0.24)
label('R35 | DV1 note','DV-1 16x8: GAS DRYER + SEPARATE B-1 VENT PAIR',(10.0,-0.2,7.7),0.24)
label('R35 | DV2 note','DV-2 8x9: WH-1 2x3 PVC PAIR TO DOGHOUSE',(4.0,-0.2,6.6),0.24)
label('R35 | roof drainage note','A-104 SCUPPER STATIONS: WEST x=17 / 57 FT; EAST x=24 / 50 FT. OVERFLOW / CRICKETS / DISCHARGE NOT SHOWN.',(3.5,-0.2,-2.1),0.22)
label('R35 | doghouse note','DOGHOUSE TARGET: 16\'-1 1/2\" x 12\'-4 1/4\" x 10\'-0\"; EXISTING SHELL NOT REBUILT; SKP COMPARISON HOLD.',(3.5,-0.2,-2.7),0.22)

scene.render.engine='BLENDER_EEVEE'; scene.eevee.use_raytracing=True; scene.eevee.use_fast_gi=True; scene.eevee.taa_render_samples=96
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.render.resolution_x=2400; scene.render.resolution_y=1800; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.render.image_settings.color_depth='8'; scene.render.image_settings.compression=12
out=os.path.join(root,'renders','R35_MEP_Chase_and_Roof_Drainage_Elevation.png'); scene.render.filepath=out
bpy.context.window.scene=scene
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=blend)

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
print('R35_ELEVATION',out,os.path.getsize(out),sha(out),'OBJECTS',len(scene.objects))
