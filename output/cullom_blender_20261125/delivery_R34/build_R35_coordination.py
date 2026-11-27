import bpy, os, json, math, hashlib
from mathutils import Vector

src=bpy.data.filepath
root=os.path.dirname(src)
outdir=os.path.join(os.path.dirname(root),'delivery_R35')
renderdir=os.path.join(outdir,'renders')
reportdir=os.path.join(outdir,'reports')
os.makedirs(renderdir,exist_ok=True); os.makedirs(reportdir,exist_ok=True)

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()

base=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
if not base: raise RuntimeError('Controlling Phase 1 scene missing')
scene=bpy.data.scenes.new('R35 | Phase 1 roof, stair and MEP coordination - review only')
scene['release']='BL-R35'
scene['status']='WORKING DESIGN DEVELOPMENT - NOT APPROVED / NOT FOR CONSTRUCTION'
scene['basis']='Nov 25 P1_LL/P1_1F/P1_2F/P1_RF DXF and Phase1_Nov25.pdf; exact SketchUp 2025 activation pending.'
scene['coordinate_basis']='Inherited Phase1 R18 source scene project frame; CAD x = north from Cullom lot line, CAD y = west from Oakley; model metres. Placement is schematic coordination overlay only.'
scene['holds']='Doghouse target shell location/orientation and final assembly require SketchUp 2025 inspection; stair landing/guard/headroom require A6/S-101; chase clearances and terminals require SMEP/manufacturer; overflow/scuppers/crickets require plumbing/roof coordination.'
for c in base.collection.children: scene.collection.children.link(c)
overlay=bpy.data.collections.new('R35 | Source-bounded coordination overlays - not installation geometry')
scene.collection.children.link(overlay)

def mat(name,color,alpha=1.0):
 m=bpy.data.materials.get(name)
 if m is None: m=bpy.data.materials.new(name)
 m.diffuse_color=(*color,alpha); m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 if bs: bs.inputs['Base Color'].default_value=(*color,alpha); bs.inputs['Alpha'].default_value=alpha
 if alpha<1:
  m.surface_render_method='DITHERED'
 return m

red=mat('R35 | Doghouse target - amber', (0.95,0.48,0.06),0.22)
blue=mat('R35 | MEP chase envelopes - blue', (0.10,0.42,0.95),0.25)
cyan=mat('R35 | Roof drainage points - cyan', (0.05,0.78,0.85),0.9)
white=mat('R35 | Coordination labels', (0.95,0.96,0.98),1.0)
green=mat('R35 | Stair landing issue - red', (0.9,0.10,0.08),0.35)

def cube(name,center,size,material,props):
 bpy.ops.mesh.primitive_cube_add(size=1,location=center)
 o=bpy.context.object; o.name=name; o.dimensions=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection): c.objects.unlink(o)
 overlay.objects.link(o); o.data.materials.append(material)
 for k,v in props.items(): o[k]=v
 o['review_only']=True; o['not_for_construction']=True
 return o

def label(name,body,loc,size=0.24):
 cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.extrude=0
 o=bpy.data.objects.new(name,cu); overlay.objects.link(o); o.location=loc; cu.materials.append(white)
 o['review_only']=True; o['not_for_construction']=True
 return o

# Roof enclosure target: dimensions and elevations exactly from A-104; position remains
# centred on the existing R32/R33 shell pending exact native SketchUp comparison.
dh=bpy.data.objects.get('A104 | doghouse walls - 198.107SF envelope')
if not dh: raise RuntimeError('Existing doghouse source envelope not found')
bb=[dh.matrix_world @ Vector(v) for v in dh.bound_box]
oldmin=[min(v[i] for v in bb) for i in range(3)]; oldmax=[max(v[i] for v in bb) for i in range(3)]
center=[(oldmin[i]+oldmax[i])/2 for i in range(3)]
target_x=16.125*0.3048; target_y=(12+4.25/12)*0.3048; target_h=10.0*0.3048
floor_z=(27+3.25/12)*0.3048; top_z=(37+3.25/12)*0.3048
target_center=[center[0],center[1],(floor_z+top_z)/2]
target=cube('R35 | A104 H9 doghouse target envelope',target_center,[target_x,target_y,target_h],red,{
 'source':'Nov 25 A-104 H9 / rooftop zoning check',
 'target_exterior_dimensions_ft':'16 ft 1 1/2 in x 12 ft 4 1/4 in',
 'target_area_sf':199.2,'target_floor_elevation_ft':27.2708333,'target_roof_elevation_ft':37.2708333,
 'existing_shell_dimensions_m':[round(oldmax[0]-oldmin[0],5),round(oldmax[1]-oldmin[1],5),round(oldmax[2]-oldmin[2],5)],
 'position_status':'Centred on existing envelope solely for comparison; exact SKP location and orientation not inspected; not an implemented shell replacement.'})
label('R35 | Doghouse target label','A-104 H9 TARGET 16\'-1 1/2\" x 12\'-4 1/4\" / 199.2 SF\nEXISTING SHELL RETAINED; SKETCHUP POSITION / DOOR / ROOF INTERFACE HOLD',(target_center[0]-2.0,target_center[1],top_z+0.12),0.20)

# MEP riser/chase envelopes: only the explicitly dimensioned DXF boxes and extents.
# Heights are schematic routes between listed levels; equipment/vent terminations remain held.
ft=0.3048; inch=0.0254
z_ll=-5.0-2/12; z_roof=31.0+4/12
z0=z_ll*ft; z1=z_roof*ft
y_concrete=(28+1.375/12)*ft
chase_specs=[
 {'id':'CH-1','x0':(34+10.875/12)*ft,'x1':(36+2.875/12)*ft,'y0':y_concrete-8*inch,'y1':y_concrete,'size':'16 x 8 in','service':'F-1 vent + line sets','basis':'A-101 / A-104; framing against west concrete face; no fur-out behind chase; route and termination SMEP hold'},
 {'id':'DV-1','x0':(44+3.375/12)*ft,'x1':(45+7.375/12)*ft,'y0':y_concrete-8*inch,'y1':y_concrete,'size':'16 x 8 in','service':'Gas dryer exhaust + separate B-1 vent pair','basis':'A-101 / A-104; separate dryer and boiler vents; route/offset/termination SMEP and manufacturer hold'},
 {'id':'DV-2','x0':(34+10.875/12)*ft,'x1':(35+7/12)*ft,'y0':(26+5.125/12)*ft,'y1':(27+2.125/12)*ft,'size':'8 x 9 in','service':'WH-1 tankless PVC pair to doghouse roof','basis':'A-101 / A-104; exact DXF plan box; corner proximity to helix drum field verify'}
]
chase_objects=[]
for q in chase_specs:
 o=cube('R35 | '+q['id']+' schematic route envelope',[(q['x0']+q['x1'])/2,(q['y0']+q['y1'])/2,(z0+z1)/2],[q['x1']-q['x0'],q['y1']-q['y0'],z1-z0],blue,{
  'source':'Nov 25 Phase 1 DXF A-101/A-104','chase_mark':q['id'],'plan_size':q['size'],'service':q['service'],'basis':q['basis'],
  'vertical_extent':'LL slab -5 ft 2 in to parapet top +31 ft 4 in, schematic continuity only; not a coordinated duct or pipe route.'})
 chase_objects.append(o)
 label('R35 | '+q['id']+' label',q['id']+' '+q['size']+' / '+q['service'],(q['x0'],q['y1']+0.25,z1-0.5),0.14)

# Roof drainage: locate the four scupper station targets by the source x-stations;
# edge offsets are based on the extant roof/parapet bounds, not a fabricated scupper assembly.
roof=bpy.data.objects.get('A104 | parapet cut profile')
if roof:
 rb=[roof.matrix_world @ Vector(v) for v in roof.bound_box]
 rx0=min(v.x for v in rb); rx1=max(v.x for v in rb); ry0=min(v.y for v in rb); ry1=max(v.y for v in rb)
 rz=top_z-0.18
 for side,yy in [('west',ry0),('east',ry1)]:
  for station in ([17,57] if side=='west' else [24,50]):
   xx=station*ft
   cube(f'R35 | {side} scupper station x={station}ft',[xx,yy,rz],[0.24,0.18,0.18],cyan,{
    'source':'Nov 25 A-104 drainage note','side':side,'station_from_Cullom_ft':station,
    'status':'Location marker only; scupper throat, collector, 4in downspout, overflow, cricket and discharge not modeled.'})
   label(f'R35 | {side} scupper label {station}',f'{side.upper()} SCUPPER x={station}\' (A-104)',(xx,yy,rz+0.18),0.12)

# Stair landing source discrepancy marker: 36in shown on plan vs 40in trigger cited by the drawing.
# Place marker at the exact DXF x station; width datum is deliberately not resolved to a finished edge.
landing_x=(50+1/12)*ft
landing_z=5+4/12 # first floor datum in ft, convert below
cube('R35 | Rear stair landing 36in vs 40in issue marker',[landing_x,6.2,landing_z*ft],[0.10,0.92,0.08],green,{
 'source':'Nov 25 P1_1F.dxf note: top landing 3 ft from powder north wall x=50 ft 1 in to top riser x=53 ft 1 in',
 'plan_landing_depth_in':36,'comparison_width_in':40,'alternate_minimum_in':36,
 'status':'Source identifies a 40in stair-width landing failure and an alternative 36in path subject to applicable code/architect decision. Do not move powder wall or stair without approved resolution.'})
label('R35 | Rear stair landing label','A-102 REAR STAIR: 36\" SOURCE LANDING vs 40\" WIDTH NOTE\nOWNER / ARCHITECT RESOLUTION + A6 / S-101 DETAIL REQUIRED',(landing_x,6.7,landing_z*ft+0.25),0.18)

# Dedicated axonometric review camera and light.
camd=bpy.data.cameras.new('R35 | Coordination axon camera data'); cam=bpy.data.objects.new('R35 | Coordination axon camera',camd); overlay.objects.link(cam)
cam.location=(14.5,17.0,15.0); target_pt=Vector((10.5,5.2,6.0)); direction=target_pt-Vector(cam.location); cam.rotation_euler=direction.to_track_quat('-Z','Y').to_euler(); camd.type='ORTHO'; camd.ortho_scale=23.0; camd.lens=50; camd.clip_end=150
scene.camera=cam
ld=bpy.data.lights.new('R35 | Coordination area light data','AREA'); light=bpy.data.objects.new('R35 | Coordination area light',ld); overlay.objects.link(light); light.location=(8,9,19); ld.energy=2200; ld.shape='DISK'; ld.size=12
scene.render.engine='BLENDER_EEVEE'; scene.eevee.use_raytracing=True; scene.eevee.use_fast_gi=True; scene.eevee.taa_render_samples=96
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.view_settings.exposure=0
scene.render.resolution_x=2400; scene.render.resolution_y=1800; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.render.image_settings.color_depth='8'; scene.render.image_settings.compression=12
render=os.path.join(renderdir,'R35_Phase1_Roof_Stair_MEP_Coordination.png'); scene.render.filepath=render

outblend=os.path.join(outdir,'Cullom_Phase1_R35_Architectural_MEP_Coordination.blend')
bpy.context.window.scene=scene
bpy.ops.wm.save_as_mainfile(filepath=outblend)
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=outblend)

receipt={'project':'2300 W Cullom Avenue','job':'26-030','revision':'BL-R35','parent_revision':'BL-R34','source_blend':src,'source_sha256':sha(src),'native_blend':outblend,'native_sha256':sha(outblend),'native_bytes':os.path.getsize(outblend),'scene':scene.name,'scene_objects':len(scene.objects),'render':render,'render_sha256':sha(render),'render_bytes':os.path.getsize(render),'implemented_overlays':['A-104 doghouse target envelope 16 ft 1 1/2 in x 12 ft 4 1/4 in x 10 ft high, centred only for visual discrepancy review; original shell retained','A-101/A-104 CH-1, DV-1 and DV-2 source-dimensioned plan envelopes with schematic vertical extents; no equipment/duct connection or manufacturer clearances claimed','A-104 four roof scupper station markers at west x=17/57 ft and east x=24/50 ft; no scupper/collector/downspout/overflow assembly inferred','A-102 rear stair landing 36 in vs 40 in note marker at source x=50 ft 1 in; no wall/stair movement'], 'holds':['Exact SketchUp 2025 activation and element comparison pending human request ur_8ec6xkn9r7ce.','Doghouse target is not a relocated or rebuilt shell; exact SKP placement, door, roof, floor and helix interface remain held.','Stair landing, guard, handrail, nosing, support and headroom require owner/architect and A6/S-101 resolution.','MEP riser routes are dimension-bounded envelopes only; terminations, appliance positions, offsets, clearances, flow, condensate and firestopping require SMEP/manufacturer.','Scupper station markers do not establish capacity, overflow, collector, downspout or discharge.','No zoning, survey or engineering approval is implied.']}
with open(os.path.join(reportdir,'R35_IMPLEMENTATION_RECEIPT_R01.json'),'w',encoding='utf-8') as f: json.dump(receipt,f,indent=2)
print('R35_NATIVE',outblend,os.path.getsize(outblend),receipt['native_sha256'])
print('R35_RENDER',render,os.path.getsize(render),receipt['render_sha256'])
print('R35_OBJECTS',len(scene.objects))
