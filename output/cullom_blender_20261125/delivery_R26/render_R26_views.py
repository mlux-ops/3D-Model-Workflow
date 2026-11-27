import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True); res=[]
for opt in ['A','B']:
 for kind in ['aerial','plan']:
  sn=f'R26 | Coordinated site {kind} - Garage Option {opt}'; fn=f'R26_Coordinated_Site_{kind.title()}_Option_{opt}.png'; s=bpy.data.scenes[sn]; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=sn); res.append({'scene':sn,'file':fn,'resolution':[2000,1400]})
(root/'R26_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R26','renders':res},indent=2),encoding='utf-8'); bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(res,indent=2))
