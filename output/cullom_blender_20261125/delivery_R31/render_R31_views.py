import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True); renders=[]
for sn in ['R31 | Kitchen interior','R31 | Living and gallery interior','R31 | Dining interior','R31 | Powder room interior','R31 | Primary bedroom interior','R31 | Primary bathroom interior','R31 | Bath 2 interior','R31 | Lower level spa vanity interior','R31 | Bedroom 1 interior','R31 | Bedroom 2 interior','R31 | Bedroom 3 interior','R31 | Cullom street clear exterior','R31 | Oakley frontage clear exterior']:
 s=bpy.data.scenes[sn]; fn=sn.split('|')[1].strip().lower().replace(' ','_')+'.png'; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=sn); renders.append({'scene':sn,'file':fn,'resolution':[s.render.resolution_x,s.render.resolution_y]})
(root/'R31_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R31','renders':renders},indent=2),encoding='utf-8'); bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(renders,indent=2))
