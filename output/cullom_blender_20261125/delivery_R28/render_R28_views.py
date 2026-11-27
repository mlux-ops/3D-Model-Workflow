import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True); res=[]
for sn in ['R28 | Cullom street facade - existing camera','R28 | Oakley frontage - existing camera','R28 | Rear alley relationship - existing camera','R28 | Rooftop terrace relationship - existing camera']:
 s=bpy.data.scenes[sn]; fn=sn.split('|')[1].strip().lower().replace(' ','_').replace('-','')+'.png'; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=sn); res.append({'scene':sn,'file':fn,'resolution':[2000,1400]})
(root/'R28_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R28','renders':res},indent=2),encoding='utf-8'); bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(res,indent=2))
