import bpy, json, math
from pathlib import Path
from mathutils import Vector

root=Path(bpy.data.filepath).resolve().parent
IN=1.0/39.37007874015748
scene=bpy.context.scene
wall=bpy.data.objects.get("P1_1F | wall assemblies - CAD profile")
if wall is None: raise RuntimeError("1F wall assembly not found")
def bounds(o,axis):
    p=[o.matrix_world @ Vector(v) for v in o.bound_box]
    return min(x[axis] for x in p),max(x[axis] for x in p)
def scale_axis(o,axis,factor,center):
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
        p=o.matrix_world @ v.co; p[axis]=center+(p[axis]-center)*factor; v.co=inv @ p
    o.data.update()
def move_axis(o,axis,delta):
    m=o.matrix_world.copy(); m.translation[axis]+=delta; o.matrix_world=m

spec={"opening_width_in":103.5,"height_in":98.0,"center_in":[656.647,49.266,113.0],"wall_depth_in":12.0}
center=[v*IN for v in spec["center_in"]]
backupc=bpy.data.collections.get("R19 | Preserved source geometry")
if backupc is None:
    backupc=bpy.data.collections.new("R19 | Preserved source geometry"); scene.collection.children.link(backupc)
backup=wall.copy(); backup.data=wall.data.copy(); backup.name="R19 | W108 original 1F wall mesh before width correction"; backupc.objects.link(backup); backup.hide_render=True; backup.hide_viewport=True; backup.hide_set(True)
wall.data=wall.data.copy()
bpy.ops.mesh.primitive_cube_add(size=1.0,location=tuple(center))
cutter=bpy.context.object; cutter.name="R19 | TEMP W108 opening cutter"
cutter.dimensions=(spec["opening_width_in"]*IN,spec["wall_depth_in"]*IN,spec["height_in"]*IN)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
mod=wall.modifiers.new("R19 | W108 owner-directed opening expansion","BOOLEAN"); mod.operation="DIFFERENCE"; mod.solver="EXACT"; mod.object=cutter
bpy.context.view_layer.objects.active=wall; bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(cutter,do_unlink=True)

head=bpy.data.objects.get("W108 | head"); sill=bpy.data.objects.get("W108 | sill"); igu=bpy.data.objects.get("W108 | IGU")
headwall=bpy.data.objects.get("W108 | head wall"); sillwall=bpy.data.objects.get("W108 | sill wall")
jambs=[bpy.data.objects.get("W108 | jamb L"),bpy.data.objects.get("W108 | jamb R")]
if not all([head,sill,igu,headwall,*jambs]): raise RuntimeError("W108 frame components incomplete")
axis=0; c=center[0]
old0,old1=bounds(head,axis); oldw=(old1-old0)/IN
target_frame=100.3
factor=target_frame/oldw
for o in [head,sill,igu]: scale_axis(o,axis,factor,c)
wall0,wall1=bounds(headwall,axis); oldwall=(wall1-wall0)/IN
for o in [headwall,sillwall]:
    if o: scale_axis(o,axis,spec["opening_width_in"]/oldwall,c)
delta=(spec["opening_width_in"]-oldw)*IN/2
for o in jambs:
    a,b=bounds(o,axis); move_axis(o,axis,(-1 if (a+b)/2<c else 1)*delta)
for o in [wall,headwall,sillwall,head,sill,igu,*jambs]:
    if o is None: continue
    o["R19_owner_directed_opening_width_in"]=spec["opening_width_in"]
    o["R19_owner_directed_frame_width_in"]=target_frame
    o["R19_centerline_preserved"]=True
    o["R19_not_for_construction"]=True

receipt={"mark":"W108","status":"APPLIED","previous_wall_opening_in":oldwall,"target_opening_width_in":spec["opening_width_in"],"previous_frame_width_in":oldw,"target_frame_width_in":target_frame,"jamb_shift_each_in":(spec["opening_width_in"]-oldw)/2,"method":"Expanded 1F wall opening with exact boolean; resized head/sill wall infill and glazing/frame, shifted jambs symmetrically. Multi-slide meeting stile retained as source component."}
(root/"R19_W108_FIX_RECEIPT.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Cullom_Phase1_R19_Architectural_Coordination.blend"))
print(json.dumps(receipt,indent=2))
