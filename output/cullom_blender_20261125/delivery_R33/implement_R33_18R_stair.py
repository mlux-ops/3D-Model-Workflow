import bpy, os, json, math, hashlib
from mathutils import Vector
root=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33'
blend=os.path.join(root,'Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend')
bpy.ops.wm.open_mainfile(filepath=blend)
# Explicit Nov 25 A-103/A-104 drawing note: top flight 18R @ 7 5/8 in, 2F to roof.
# Existing BL-R32 flight contains 17 treads/risers. Extend its straight terminal run by the
# established tread pitch and rise. Keep the existing flight unchanged and add R33 geometry.
dy=-0.284702  # 11.22 in straight-run tread pitch, derived from tread 16/17 spacing
dz=7.625/12.0*0.3048  # 7 5/8 in = 0.193675 m
created=[]
for old_name,new_name in [('2F to roof | tread 17','2F to roof | tread 18'),('2F to roof | riser 17','2F to roof | riser 18'),('2F to roof | tread 17.001','2F to roof | tread 18.001'),('2F to roof | riser 17.001','2F to roof | riser 18.001')]:
    if bpy.data.objects.get(new_name):
        created.append(bpy.data.objects[new_name]); continue
    src=bpy.data.objects.get(old_name)
    if not src or src.type!='MESH': raise RuntimeError('Missing source geometry: '+old_name)
    ob=src.copy(); ob.data=src.data.copy(); ob.name=new_name
    for v in ob.data.vertices:
        v.co.y += dy
        v.co.z += dz
    ob['release']='BL-R33'
    ob['source']='Nov 25 Phase 1 DXF/PDF A-103/A-104 explicit 18R @ 7 5/8 in'
    ob['change']='New 18th terminal tread/riser; derived from R32 tread 17 and 11.22in straight run pitch'
    ob['not_for_construction']=True
    for c in src.users_collection: c.objects.link(ob)
    created.append(ob)
# Add explicit release coordination metadata to the flight collection.
for cname in ['2F to roof | stair flight','2F to roof | stair flight.001']:
    c=bpy.data.collections.get(cname)
    if c:
        c['BL-R33_note']='18R top flight @ 7 5/8 in per Nov25 A-103/A-104. Original 17R R32 flight preserved; R33 adds terminal 18th step.'
# Keep the existing review scene, but update its diagnostic annotation to state the step is now modeled.
sc=bpy.data.scenes.get('R33 | Upper stair 18R diagnostic')
if sc:
    lab=bpy.data.objects.get('R33 | Stair diagnostic annotation')
    if lab:
        lab.data.body='BL-R33 UPPER FLIGHT\n18 RISERS @ 7 5/8 IN\nR32 HAD 17; R33 ADDS TERMINAL STEP 18\nGUARD / HANDRAIL AND HEADROOM COORDINATION REMAIN OPEN'
    # Remove previous cyan marker so the actual step is visible without an overlay marker.
    marker=bpy.data.objects.get('R33 | 18R final-riser endpoint marker - not geometry')
    if marker:
        bpy.data.objects.remove(marker,do_unlink=True)
    # Keep the 18R diagnostic scene, but its collection contains the original flight. Link the new R33 step copies.
    c=bpy.data.collections.get('R33 | Upper stair diagnostic geometry')
    if c:
        for ob in created:
            if ob.name not in c.objects: c.objects.link(ob)
    # Frame updated top flight.
    cam=bpy.data.objects.get('R33 | Upper stair diagnostic camera')
    if cam: cam.data.ortho_scale=5.0
    sc.render.filepath=os.path.join(root,'renders','upper_stair_18R_diagnostic.png')
    bpy.context.window.scene=sc
    bpy.ops.render.render(write_still=True)
# Update build manifest with verified stair correction.
mp=os.path.join(root,'R33_BUILD_MANIFEST.json')
m=json.load(open(mp,encoding='utf-8-sig'))
m['geometry_changes']=[{'element':'2F-to-roof helical stair','change':'Added terminal 18th tread and riser in both preserved source collection instances','rise_in':7.625,'run_in':dy/0.0254,'source':'Nov25 Phase1 DXF/PDF A-103/A-104 notes: 18R @ 7 5/8 in','status':'implemented in BL-R33; stair guard/handrail/headroom remain coordination holds'}]
m['review_only_targets']=[x for x in m.get('review_only_targets',[]) if not x.startswith('18th upper-stair')]
m['sketchup_native_inspection']='Pending SketchUp 2025 license activation; exact Nov25 saved SKP recovered and hash-verified. Stair change independently supported by later Nov25 DXF/PDF.'
m['nov25_source_identity']={'drive_file_id':'18T1fVA_Gm8QBz-nsmTxuec_xBhip1nqm','sha256':'BD3D8F22A37B9AA77AAA75B66EEE76BE2891B7A5E6D067798DFF2CF2B77BB91D','note':'Nov25 saved SKP is byte-identical to earlier V2 revE binary.'}
open(mp,'w',encoding='utf-8').write(json.dumps(m,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=blend)
print('R33 stair correction saved',blend)
print('created',[(o.name,tuple(round(v,6) for v in o.dimensions)) for o in created])
