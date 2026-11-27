import bpy, os
from mathutils import Vector
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend'
bpy.ops.wm.open_mainfile(filepath=p)
sc=bpy.data.scenes['R33 | Source reconciliation - roof and stair review']
cam=bpy.data.objects['R33 | Roof stair review camera']
cam.location=(12.926,6.903,19.5); cam.data.ortho_scale=9.5
sc.camera=cam; bpy.context.window.scene=sc
col=bpy.data.collections['R33 | Source coordination targets - REVIEW ONLY']
# Add a visible roof-footprint outline above the existing roof plane. Its center is indicative only.
def beam(name,center,dims,mat):
 cx,cy,cz=center; dx,dy,dz=[v/2 for v in dims]
 verts=[(cx-dx,cy-dy,cz-dz),(cx+dx,cy-dy,cz-dz),(cx+dx,cy+dy,cz-dz),(cx-dx,cy+dy,cz-dz),(cx-dx,cy-dy,cz+dz),(cx+dx,cy-dy,cz+dz),(cx+dx,cy+dy,cz+dz),(cx-dx,cy+dy,cz+dz)]
 faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
 me=bpy.data.meshes.new(name+' mesh');me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);ob['review_only']=True;return ob
amber=bpy.data.materials['R33 | Amber source target'];cyan=bpy.data.materials['R33 | Cyan stair riser target'];white=bpy.data.materials['R33 | Review label white']
# top outline floats slightly above the current roof enclosure to remain visible in the plan review.
cx,cy,cz=(12.926,6.903,11.42);dx=16.125*0.3048;dy=(12+4.25/12)*0.3048;th=0.045
for y in [cy-dy/2,cy+dy/2]:beam('R33 | roof target top edge X',(cx,y,cz),(dx,th,th),amber)
for x in [cx-dx/2,cx+dx/2]:beam('R33 | roof target top edge Y',(x,cy,cz),(th,dy,th),amber)
# Add a cyan callout marker over the upper-flight endpoint; not a substitute for verified stair geometry.
marker=beam('R33 | 18R stair endpoint callout',(11.2567,6.3767,11.48),(0.34,0.34,0.08),cyan)
# Remove old tiny text and replace with readable note.
old=bpy.data.objects.get('R33 | Source review notes - not for construction')
if old: bpy.data.objects.remove(old,do_unlink=True)
td=bpy.data.curves.new('R33 | Source review notes data','FONT');td.body='R33 SOURCE REVIEW  |  NOT FOR CONSTRUCTION\nUPPER FLIGHT: 18 RISERS @ 7.625 IN  |  R32 HAS 17 RISERS\nROOF TARGET: 16 FT 1 1/2 IN x 12 FT 4 1/4 IN = 199.2 SF\nAMBER OUTLINE: APPROXIMATE CENTER ONLY  |  LOCATION UNVERIFIED'
td.size=0.29;td.extrude=0.001;td.align_x='LEFT';lab=bpy.data.objects.new('R33 | Source review notes - not for construction',td);col.objects.link(lab);lab.location=(8.5,4.15,12.0);td.materials.append(white);lab['review_only']=True
sc.render.resolution_x=2200;sc.render.resolution_y=1400;sc.render.resolution_percentage=100;sc.render.filepath=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\renders\source_reconciliation_roof_stair_review.png'
bpy.context.window.scene=sc;bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=p);print('UPDATED REVIEW SCENE',sc.name)
