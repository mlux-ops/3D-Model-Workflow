import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True); res=[]
for label in ['Lower level','First floor','Second floor','Roof']:
 sn=f'R29 | {label} interior cutaway'; s=bpy.data.scenes[sn]; fn=label.lower().replace(' ','_')+'_interior_cutaway.png'; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=sn); res.append({'scene':sn,'file':fn,'resolution':[2000,1400]})
(root/'R29_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R29','renders':res},indent=2),encoding='utf-8'); bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(res,indent=2))
