import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True); rows=[]
for sn,fn in [('R31 | Cullom street clear exterior','cullom_street_clear_exterior.png'),('R31 | Oakley frontage clear exterior','oakley_frontage_clear_exterior.png')]:
 s=bpy.data.scenes[sn]; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=sn); rows.append({'scene':sn,'file':fn})
(root/'R32_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R32','renders':rows},indent=2),encoding='utf-8'); bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(rows,indent=2))
