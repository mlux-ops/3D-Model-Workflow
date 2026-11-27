import bpy, pathlib, json, math, hashlib, collections, numpy as np
from mathutils import Vector, Matrix
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R02'; O.mkdir(exist_ok=True)
R=json.loads((P/'delivery_R01'/'conversion_receipt.json').read_text(encoding='utf8'))
S=bpy.context.scene; V=bpy.context.view_layer; FT=.3048
assert len(R['mesh_instances'])==2038
core=next(c for c in S.collection.children if c.name.startswith('01 |'))
review=next(c for c in S.collection.children if c.name.startswith('02 |'))
archive=next(c for c in S.collection.children if c.name.startswith('03 |'))
refs=next(c for c in S.collection.children if c.name.startswith('04 |'))
camcol=next(c for c in S.collection.children if c.name.startswith('05 |'))
hier=next(c for c in S.collection.children if c.name.startswith('00 |'))
changes=[];V.update()
# Work on the saved R01 file; no source geometry rebuild. Preserve all mesh positions and source identifiers.
S.name='2300 W Cullom | Design Development R02'
S['model_authority']='Nov22 ID Rev C source geometry, reconciled to Nov25 schematic scope only. House envelope, bay, openings, stair and roof geometry remain source-native, NOT dimensionally certified Phase 1. Nov25 schematic specifically requires Revit cleanup of squeezed zones.'
S['phase1_schematic']='Nov25 A101-A104 + cover | body 25ft 7in x 46ft 4in (prior 26ft 4-1/2in x 49ft 10-1/2in); bay 3ft x approx 17ft 5in; doghouse 15ft 5-3/8in x 12ft 9-3/4in, 198 SF; no garage; 30ft max height, section verification pending.'
S['finish_authority']='Source finishes retained; PT-02 flat white ceiling finish presentation correction based on Nov22 paint schedule; no geometry/rough-in assumptions. PL-R03 Sensori is selection-only, not modeled fit.'
S['finish_database']='https://app.smartsheet.com/sheets/M9qJcjMp4wcwRH73gcG43FcHg4RM9jj3rVGhxJq1'
S['plumbing_trade_budget']='PL-R03 104-row unsampled readback: active Brizo 49 component rows, $35,664 list, $17,832 estimated trade; 5 prior shower rows excluded, quote fields blank; no purchase release.'
# Use exact schedule color swatch in linear RGB. Only presentation override on actual source slab underside, no new ceiling surfaces.
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
ceiling=bpy.data.materials.new('PT-02 | Ceiling flat white - provisional visualization')
ceiling.use_nodes=True;ceiling.use_fake_user=True
c=tuple(linear(x/255) for x in (246,246,244))
ceiling.diffuse_color=(*c,1);bs=ceiling.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.88
ceiling['finish_tag']='PT-02';ceiling['source']='01_paint_wall_finish.csv, PT-02, RGB 246/246/244, flat white, exact manufacturer color TBD owner selection'
ceiling['material_override']='Visualization only: existing horizontal slab underside where source floor finish wrapped below; original SU front/back IDs retained as face attributes.'
# Apply underside-only shader. Face normal may point upward or downward; use backfacing switch to protect top face.
def one_side(old,paint_front):
 key=(old.name,paint_front)
 if key in variants:return variants[key]
 ma=old.copy();ma.name=('PT-02 underside | '+old.name)[:63];ma.use_fake_user=True;nt=ma.node_tree
 out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
 sock=out.inputs['Surface']; link=sock.links[0] if sock.is_linked else None
 if not link:return old
 orig=link.from_socket;nt.links.remove(link)
 paint=nt.nodes.new('ShaderNodeBsdfPrincipled');paint.name='PT-02 flat white';paint.label='PT-02 provisional white ceiling';paint.inputs['Base Color'].default_value=(*c,1);paint.inputs['Roughness'].default_value=.88
 ge=nt.nodes.new('ShaderNodeNewGeometry');mix=nt.nodes.new('ShaderNodeMixShader')
 nt.links.new(ge.outputs['Backfacing'],mix.inputs[0]);nt.links.new(paint.outputs[0] if paint_front else orig,mix.inputs[1]);nt.links.new(orig if paint_front else paint.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],sock)
 ma['visualization_override']='PT-02 underside only; underlying native front/back shaders preserved on other side'
 variants[key]=ma;return ma
variants={}
# Only identified source floor assembly: upper face at 5.68ft, underside 4.68ft; source contains oak finish on underside.
for ob in list(bpy.data.objects):
 if ob.type!='MESH' or ob.get('review_disposition')!='core' or ob.get('source_instance_pid')!=6097343:continue
 me=ob.data
 if me.users>1:ob.data=me.copy();me=ob.data
 faces=[]
 for poly in me.polygons:
  coords=[ob.matrix_world@me.vertices[i].co for i in poly.vertices]; zs=[v.z/FT for v in coords]
  if max(zs)-min(zs)>.025 or abs(sum(zs)/len(zs)-4.68)>.035:continue
  normal=(ob.matrix_world.to_3x3().inverted().transposed()@poly.normal).normalized()
  if abs(normal.z)<.95:continue
  old=me.materials[poly.material_index]
  if not old or not (old.get('source_front_material_id')==20 or old.get('source_back_material_id')==20):continue
  # If negative world determinant, actual face front orientation flips in render; compensate.
  side=normal.z<0
  if ob.matrix_world.to_3x3().determinant()<0:side=not side
  ma=one_side(old,side)
  idx=next((i for i,x in enumerate(me.materials) if x==ma),None)
  if idx is None:me.materials.append(ma);idx=len(me.materials)-1
  faces.append({'face_index':poly.index,'source_face_pid':me.attributes['SU_Face_PID'].data[poly.index].value,'old_slot':poly.material_index,'new_slot':idx})
  poly.material_index=idx
 if faces:
  ob['PT02_visual_override']='Source underside finish presentation only; no added ceiling geometry. See refinement_receipt.'
  changes.append({'type':'PT02 underside finish','object':ob.name,'faces':faces})
# Clear the ambiguous original roof outline positioning; preserve the previous R01 as reference file.
# The reference dimensions are displayed in a separate view layer; not registered geometry or construction dimensions.
for ob in refs.objects:
 ob['authority']='Unregistered schematic target outline. No reliable source-to-survey registration; do not snap or model from its placement.'
 ob['not_for_construction']=True
 ob.hide_render=True
refs.name='04 | UNREGISTERED Nov25 schematic targets - reference only'
# Add an embedded selection reference, not physical fixture meshes or arbitrary locations.
t=bpy.data.texts.get('READ ME | 2300 W Cullom model authority') or bpy.data.texts.new('READ ME | 2300 W Cullom model authority')
t.clear();t.write("""2300 W CULLOM | 26-030 | BL-R02 | DESIGN DEVELOPMENT / NOV 25 2026
SOURCE: exact Nov22 ID Rev C id_source.skp native geometry. Original source and R01 preserved.
Open in view layer 01 for house/site study. View layer 02 enables source-visible prior options. Archive retains source-hidden geometry, not simultaneous display. View layer 03 enables unregistered schematic targets as wire references; not construction geometry.
The Nov25 controlling reduced Phase1 schematic expressly says the squeezed zones require Revit cleanup; body 25ft7in x 46ft4in, prior 26ft4-1/2in x 49ft10-1/2in; bay 3ft x approx17ft5in. Phase1 no garage; 198SF doghouse. Current native house, roof, stairs, windows and furniture are NOT certified to these target dimensions. Earlier garage and identified alternatives excluded from default; no destructive global scaling or invented openings. Structural, stair, guard and zoning dimensions remain held.
Original SU front/back materials, face IDs, UVs, nested transforms, shared mesh data retained. PT-02 schedule flat white (RGB 246/246/244; final owner color TBD) is an underside-only visualization override on identified upper slab, not a modeled ceiling assembly. PBR and inspection lighting are illustrative, not exact product specifications or electrical layouts.
PL-R03 Sensori upgrade in live schedule: Odin GL T66T075-GLLHP + HL6675-GL + R35000-WS; 3 T66675-GL / R35600 volume controls; 81392-GL 12in raincan + RP48986GL ceiling arm; 2 T84613-GL / SH84101-GL / R84100 HydraChoice; retained 88875-GL handshower. All new rows held for geometry, hydraulic/aggregate flow/code, backing, rough depth, water supply, drainage and waterproofing. Source fixture shapes are legacy specimens, not exact new product fit. No arbitrary mounting positions created.
Brizo live trade estimate $17,832; historical 50% list planning factor, not a supplier quote. Historical $15,365 fixture allowance not approved current Phase1 cap. No orders or release.
Finish database: https://app.smartsheet.com/sheets/M9qJcjMp4wcwRH73gcG43FcHg4RM9jj3rVGhxJq1
""")
# Clean, legible cameras based on actual source section geometry.
def setcam(name,pos,target,lens=24,shift_y=0):
 ob=bpy.data.objects.get(name)
 if ob is None:
  ca=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,ca);camcol.objects.link(ob)
 ob.location=Vector(pos)*FT;ob.rotation_euler=(Vector(target)*FT-ob.location).to_track_quat('-Z','Y').to_euler()
 ob.data.lens=lens;ob.data.shift_y=shift_y;ob.data.clip_start=.025;ob.data.clip_end=250
 ob['purpose']='Inspection camera; positions derived from native plan section, not construction coordinates'
 return ob
cams={}
cams['01_Exterior_Corner']=setcam('01 Exterior | Cullom and Oakley',(-27,-41,19),(30,15,16),33)
cams['02_Exterior_Oakley']=setcam('02 Exterior | Oakley elevation',(34,-72,18),(34,15,16),39)
cams['03_Kitchen']=setcam('03 Interior | Kitchen and dining',(32,13,10.65),(18,23,9.7),23)
cams['04_Stair']=setcam('04 Interior | Helix stair',(40.0,14.4,10.65),(41.5,24.8,12.1),22)
cams['05_Living']=setcam('05 Interior | Living / gallery',(55,9.2,10.7),(39,16.5,10.3),23)
cams['06_Lower_Level']=setcam('06 Interior | Lower-level rec room',(41.5,7.7,-.05),(26.6,14.2,-.6),22)
cams['07_Primary_Bath']=setcam('07 Interior | Primary bathroom - source geometry',(20.5,18.8,21.0),(13.4,23.1,19.7),21)
cams['08_Second_Floor']=setcam('08 Interior | Primary bedroom',(23.4,12.4,21.0),(15.9,6.9,19.8),23)
# Adjust lighting for neutral source material review; temporary lights isolated.
def area(name,loc,target,power,size):
 ob=bpy.data.objects.get(name)
 if not ob:
  l=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,l);camcol.objects.link(ob)
 l=ob.data;l.energy=power;l.shape='DISK';l.size=size;l.color=(1.0,.96,.90)
 ob.location=Vector(loc)*FT;ob.rotation_euler=(Vector(target)*FT-ob.location).to_track_quat('-Z','Y').to_euler();ob['purpose']='Temporary render illumination; not a scheduled fixture'
 return ob
area('Daylight fill - temporary',(-12,-18,36),(28,15,12),2400,15)
area('Kitchen inspection fill',(23,16,13.8),(22,22,8.7),145,2.2)
area('Stair inspection fill',(39.5,16.6,13.5),(41,23.2,11),130,1.6)
area('Living inspection fill',(53,11,14.1),(46,14,9.5),155,2.3)
area('Lower-level inspection fill',(37,12,3.35),(28,13,-3),180,2.0)
area('Primary bath inspection fill',(18.9,19.1,24.6),(15,23,19),110,1.0)
area('Primary bedroom inspection fill',(19.7,12,24.8),(15,8,19.0),135,1.8)
sun=bpy.data.lights.get('Inspection daylight');sun.energy=2.4;sun.angle=math.radians(12)
S.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.86,.90,1,1);S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.4
S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True
S.render.resolution_x=1400;S.render.resolution_y=950;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG';S.render.film_transparent=False
S.view_settings.view_transform='AgX';S.camera=cams['01_Exterior_Corner']
# Add a coordination view layer; preserve native and default visibility.
coord=S.view_layers.get('03 Schematic coordination - unregistered') or S.view_layers.new('03 Schematic coordination - unregistered')
for layer in coord.layer_collection.children:
 layer.exclude=layer.collection in (review,archive)
coord.use=False
for vl in S.view_layers:
 if vl!=V:vl.use=False
V.use=True
# Source hierarchy empties remain visible to preserve parenting but not distracting in viewport.
for sc in bpy.data.screens:
 for ar in sc.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.overlay.show_extras=False;sp.region_3d.view_location=Vector((30,15,15))*FT;sp.region_3d.view_rotation=cams['01_Exterior_Corner'].rotation_euler.to_quaternion();sp.region_3d.view_distance=32;sp.region_3d.view_perspective='PERSP'
   sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
   sp.clip_start=.025;sp.clip_end=250
S['inspection_camera_names']=json.dumps({k:o.name for k,o in cams.items()})
bpy.ops.file.pack_all()
# Portable relative render path, saved camera and default layer.
S.render.filepath='//inspection/'
V.update()
dest=O/'Cullom_Design_Development_R02.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
receipt={'revision':'BL-R02','source_blend_sha256':hashlib.sha256((P/'delivery_R01'/'Cullom_Native_Design_R01.blend').read_bytes()).hexdigest(),'file':dest.name,'file_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'material_overrides':changes,'camera_names':{k:o.name for k,o in cams.items()},'native_geometry_records':len(R['mesh_instances']),'source_reconciliation':'Nov25 schematic is controlling but explicitly provisional; no unsupported envelope or roof rescaling. Prior garage/options segregated, native hidden preserved. PT-02 from verified paint schedule.','packed_images':sum(1 for i in bpy.data.images if i.source=='FILE' and i.packed_file)}
(O/'refinement_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
print('SAVED R02',dest.stat().st_size,'PT02 faces',sum(len(x['faces']) for x in changes),'packed',receipt['packed_images'],flush=True)

