import bpy, os
from mathutils import Vector
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\Cullom_Phase1_R33_Source_Reconciled_Visual_Refinement.blend'; bpy.ops.wm.open_mainfile(filepath=p); root=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33'; renders=os.path.join(root,'renders')
# Roof review: smaller annotation and slightly wider frame.
rv=bpy.data.scenes['R33 | Source reconciliation - roof and stair review']; cam=bpy.data.objects['R33 | Roof stair review camera']; cam.data.ortho_scale=12.5
lab=bpy.data.objects.get('R33 | Source review notes - not for construction')
if lab:
 lab.data.size=0.16; lab.location=(9.0,9.5,12.0); lab.data.body='R33 SOURCE REVIEW | NOT FOR CONSTRUCTION\n18R UPPER FLIGHT @ 7.625 IN; R32 HAS 17\nROOF TARGET 199.2 SF; POSITION UNVERIFIED'
rv.render.filepath=os.path.join(renders,'source_reconciliation_roof_stair_review.png')
# Stair diagnostic: remove oversized text and replace it with a small cyan endpoint marker.
sc=bpy.data.scenes['R33 | Upper stair 18R diagnostic']; col=bpy.data.collections['R33 | Upper stair diagnostic geometry']
for name in ['R33 | 18th riser target @ 7.625in','R33 | Stair diagnostic annotation']:
 ob=bpy.data.objects.get(name)
 if ob: bpy.data.objects.remove(ob,do_unlink=True)
t17=bpy.data.objects['2F to roof | tread 17']; pts=[t17.matrix_world @ Vector(v) for v in t17.bound_box]; mn=[min(v[i] for v in pts) for i in range(3)]; mx=[max(v[i] for v in pts) for i in range(3)]; x=(mn[0]+mx[0])/2; y=mn[1]; z=mx[2]+0.10
mat=bpy.data.materials['R33 | Stair target cyan']
# small bright cube is a location callout only, not the actual riser geometry
cx,cy,cz=x,y,z;d=0.18;dx=d/2;verts=[(cx-dx,cy-dx,cz-dx),(cx+dx,cy-dx,cz-dx),(cx+dx,cy+dx,cz-dx),(cx-dx,cy+dx,cz-dx),(cx-dx,cy-dx,cz+dx),(cx+dx,cy-dx,cz+dx),(cx+dx,cy+dx,cz+dx),(cx-dx,cy+dx,cz+dx)];faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];me=bpy.data.meshes.new('R33 upper stair marker mesh');me.from_pydata(verts,[],faces);me.materials.append(mat);me.update();ob=bpy.data.objects.new('R33 | 18R final-riser endpoint marker - not geometry',me);col.objects.link(ob);ob['review_only']=True;ob['not_for_construction']=True
cam=bpy.data.objects['R33 | Upper stair diagnostic camera'];cam.data.ortho_scale=4.5;sc.render.filepath=os.path.join(renders,'upper_stair_18R_diagnostic.png')
for s in [rv,sc]: bpy.context.window.scene=s; bpy.ops.render.render(write_still=True); print('RENDERED',s.name)
bpy.ops.wm.save_as_mainfile(filepath=p);print('SAVED')
