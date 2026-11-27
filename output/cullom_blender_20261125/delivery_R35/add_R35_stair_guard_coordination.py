import bpy,os,math,hashlib
from mathutils import Vector
blend=bpy.data.filepath; root=os.path.dirname(blend); scene=bpy.data.scenes.new('R35 | Stair landing guard and headroom coordination - schematic only')
scene['status']='Source-coordination board only. Stair design / shop drawings by stair specialist; not approved for construction.'
scene['sources']='Nov 25 A-102 DXF and A-104 H5; Nov 23 trade set general notes / stair coordination notes; A6.1-A6.4 stair-agent content is not in the available package.'
scene['holds']='Do not move or resize stair, drum, opening or powder wall without native SketchUp 2025 comparison and coordinated architect/stair-agent/SE resolution.'
col=bpy.data.collections.new('R35 | Stair coordination annotations - no stair geometry edits'); scene.collection.children.link(col)
def mat(n,c):
 m=bpy.data.materials.get(n)
 if m is None:m=bpy.data.materials.new(n)
 m.diffuse_color=(*c,1); m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF')
 if bs:bs.inputs['Base Color'].default_value=(*c,1)
 return m
blue=mat('R35 | Stair coordination blue',(0.13,0.35,0.62)); red=mat('R35 | Stair coordination hold red',(0.78,0.15,0.12)); amber=mat('R35 | Stair coordination amber',(0.82,0.46,0.10)); grey=mat('R35 | Stair coordination grey',(0.40,0.44,0.49))
def label(name,body,loc,size,material):
 cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size
 o=bpy.data.objects.new(name,cu); col.objects.link(o); o.location=loc; o.rotation_euler=(math.pi/2,0,0); cu.materials.append(material); o['review_only']=True; o['not_for_construction']=True; return o
label('R35 | Stair board title','2300 W CULLOM - STAIR / LANDING / GUARD / HEADROOM COORDINATION',(-7.4,0,7.0),0.34,blue)
label('R35 | Stair board status','SOURCE-BOUNDED REVIEW ONLY  |  NO STAIR GEOMETRY CHANGED',(-7.4,0,6.48),0.19,red)
label('R35 | Helix heading','UPPER HELICAL STAIR - 2F TO ROOF',(-7.3,0,5.55),0.25,blue)
label('R35 | Helix source','A-104 H5 / 11-23 trade notes\n18 risers @ 7 5/8 in; 17 treads\nApprox. 15.9 degree plan rotation; walkline tread approx. 9 3/8 in\n36 in clear width; handrail 34-38 in at outer side\n36 in min guard at landings / well; openings < 4-3/8 in\nHeadroom: 80 in min per general stair note\nStair design + shop drawings by specialty stair agent.',(-7.3,0,4.95),0.15,grey)
label('R35 | Rear stair heading','REAR STAIR / POWDER LANDING', (0.2,0,5.55),0.25,blue)
label('R35 | Rear stair source','11-23 trade set / S-101 coordination note\n9 risers @ 7 1/8 in; 8 treads @ 11 in\n7 ft 4 in run; 40 in wide\nTop landing 3 ft from powder north wall to top riser\nat x=53 ft 1 in: less than the stated 40 in stair width\n36 in min guard at 1F well; handrail 34-38 in\n80 in min headroom per general stair note.',(0.2,0,4.95),0.15,grey)
label('R35 | Landing hold heading','LANDING CONFLICT - OPEN', (0.2,0,2.65),0.23,red)
label('R35 | Landing hold','Nov 25 A-102 repeats 3 ft landing geometry.\nSource note says 36 in alternate path if applicable;\nNov 23 owner note: shift stair approx. 6 in north OR\nnarrow to 36 in. Neither option is selected / resolved.\nDo not shift powder wall or stair from this note alone.',(0.2,0,2.05),0.15,amber)
label('R35 | Required source hold','MISSING / REQUIRED FOR FINAL COORDINATION',(-7.3,0,1.55),0.22,red)
label('R35 | Required source detail','A6.1 plans, A6.2 sections, A6.3 details, A6.4 framing\nare identified as stair-agent content in the trade-set index;\nthose sheets and the exact Nov 25 SketchUp 2025 comparison\nare not available/inspected in this turn.\nVerify clear width, walkline, rise/run, headroom envelope,\nlanding geometry, guard/handrail returns, opening protection,\nstructural support, opening/trimmer framing and fireblocking.',(-7.3,0,0.95),0.15,grey)
label('R35 | No geometry edit','NO GEOMETRY EDIT / NO CODE APPROVAL', (0.2,0,-0.1),0.22,red)
label('R35 | Disposition','R33 terminal 18th tread/riser remains preserved.\nR35 adds only this source-coordination scene.\nA6/stair-agent + architect + structural coordination required.',(0.2,0,-0.65),0.15,grey)
camd=bpy.data.cameras.new('R35 | Stair coordination board camera data'); cam=bpy.data.objects.new('R35 | Stair coordination board camera',camd); scene.collection.objects.link(cam); cam.location=(0,-18,2.2); cam.rotation_euler=(Vector((0,0,2.2))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); camd.type='ORTHO'; camd.ortho_scale=17; camd.clip_end=100; scene.camera=cam
ld=bpy.data.lights.new('R35 | Stair coordination board light data','AREA'); light=bpy.data.objects.new('R35 | Stair coordination board light',ld); scene.collection.objects.link(light); light.location=(0,-8,9); ld.energy=1600; ld.size=14
scene.render.engine='BLENDER_EEVEE'; scene.eevee.use_raytracing=True; scene.eevee.use_fast_gi=True; scene.eevee.taa_render_samples=64; scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'; scene.render.resolution_x=2800; scene.render.resolution_y=1800; scene.render.resolution_percentage=100; scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'; scene.render.image_settings.color_depth='8'; scene.render.image_settings.compression=12
out=os.path.join(root,'renders','R35_Stair_Landing_Guard_Headroom_Coordination.png'); scene.render.filepath=out; bpy.context.window.scene=scene; bpy.ops.wm.save_as_mainfile(filepath=blend); bpy.ops.render.render(write_still=True); bpy.ops.wm.save_as_mainfile(filepath=blend)
h=hashlib.sha256(open(out,'rb').read()).hexdigest(); print('STAIR_BOARD',out,os.path.getsize(out),h,'objects',len(scene.objects))
