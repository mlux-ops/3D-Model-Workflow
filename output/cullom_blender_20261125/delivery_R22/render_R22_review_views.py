import bpy,json
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath).resolve(); root=p.parent; out=root/'inspection'; out.mkdir(exist_ok=True)
def find(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  f=find(ch,name)
  if f:return f
 return None
for name,fn in [('R22 | Final property - Garage Option A axis corrected','R22_Final_Property_Garage_Option_A.png'),('R22 | Final property - Garage Option B axis corrected','R22_Final_Property_Garage_Option_B.png')]:
 s=bpy.data.scenes[name]
 # Remove tree canopy occlusion from these focused garage coordination views, without deleting or changing any context geometry.
 for layer in s.view_layers:
  veg=find(layer.layer_collection,'08 | Vegetation - 2025 aerial canopy interpretation')
  if veg: veg.exclude=True
  distant=find(layer.layer_collection,'05 | Distant buildings - GIS massing')
  if distant: distant.exclude=True
 # Elevated, near-plan view over the rear yard, framing both the rear of the residence and garage.
 cam=s.camera; target=Vector((23.0,7.8,0.8)); cam.location=(23.0,7.8,45.0); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=34
 s.render.engine='BLENDER_EEVEE'; s.render.resolution_x=1600; s.render.resolution_y=1200; s.render.resolution_percentage=100; s.render.filepath=str(out/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=s.name)
(root/'R22_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R22','renders':[{'scene':'R22 | Final property - Garage Option A axis corrected','file':'R22_Final_Property_Garage_Option_A.png','resolution':[1600,1200]},{'scene':'R22 | Final property - Garage Option B axis corrected','file':'R22_Final_Property_Garage_Option_B.png','resolution':[1600,1200]}],'camera':'Elevated near-plan rear-yard view; focused garage coordination; context trees and distant buildings excluded only from these review view layers'},indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(p)); print('saved updated review cameras and renders')

