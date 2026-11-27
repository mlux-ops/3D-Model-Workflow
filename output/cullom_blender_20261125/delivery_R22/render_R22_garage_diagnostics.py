import bpy,json
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).resolve(); root=p.parent; out=root/'inspection'; out.mkdir(exist_ok=True)
ca=bpy.data.collections['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED']; cb=bpy.data.collections['PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']
def scene_for(c,option,center_x,center_y,scale):
 name=f'R22 | Garage Option {option} isolated elevation diagnostic'
 old=bpy.data.scenes.get(name)
 if old: bpy.data.scenes.remove(old)
 s=bpy.data.scenes.new(name); s.collection.children.link(c)
 cd=bpy.data.cameras.new(name+' Camera Data'); cam=bpy.data.objects.new(name+' Camera',cd); s.collection.objects.link(cam)
 # Overhead-door plane is the Oakley-facing Y+ side after axis correction.
 target=Vector((center_x,center_y,1.25)); cam.location=Vector((center_x,center_y+14,1.8)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); cd.type='ORTHO'; cd.ortho_scale=14 if option=='A' else 22; s.camera=cam
 ld=bpy.data.lights.new(name+' Key Light Data','AREA'); ld.energy=4500; ld.shape='DISK'; ld.size=10; lo=bpy.data.objects.new(name+' Key Light',ld); s.collection.objects.link(lo); lo.location=(center_x+2,center_y+9,8); lo.rotation_euler=(target-lo.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.view_settings.view_transform='AgX'; s.world=bpy.data.worlds.new(name+' World') if s.world is None else s.world; s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.55,.55,.55,1); s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.7
 s['R22_scope']='Isolated garage elevation diagnostic; design-intent only; not a final-property/site compliance view'; s['R22_not_for_construction']=True
 return s
# derive approximate centers from collection bounds

def center(c):
 pts=[]
 for o in c.objects:
  if o.type=='MESH': pts.extend([o.matrix_basis @ Vector(v) for v in o.bound_box])
 return ((min(v.x for v in pts)+max(v.x for v in pts))/2,(min(v.y for v in pts)+max(v.y for v in pts))/2)
ax,ay=center(ca); bx,by=center(cb)
sa=scene_for(ca,'A',ax,ay,14); sb=scene_for(cb,'B',bx,by,22)
res=[]
for s,fn in [(sa,'R22_Garage_Option_A_Elevation_Diagnostic.png'),(sb,'R22_Garage_Option_B_Elevation_Diagnostic.png')]:
 s.render.filepath=str(out/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=s.name); res.append({'scene':s.name,'file':fn,'resolution':[1600,1200],'status':'ISOLATED DIAGNOSTIC - NOT A FINAL PROPERTY VIEW'})
(root/'R22_DIAGNOSTIC_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R22','renders':res},indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(p)); print(json.dumps(res,indent=2))
