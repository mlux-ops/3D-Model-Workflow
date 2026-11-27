import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True); res=[]
for name in ['R27 | Cullom street elevation - Phase 1','R27 | Oakley side elevation - Phase 1','R27 | Rear yard elevation - Phase 1','R27 | Lower level plan - Phase 1','R27 | First floor plan - Phase 1','R27 | Second floor plan - Phase 1','R27 | Roof plan - Phase 1']:
 s=bpy.data.scenes[name]; fn=name.split('|')[1].strip().lower().replace(' ','_').replace('-','')+'.png'; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=name); res.append({'scene':name,'file':fn,'resolution':[2000,1400]})
(root/'R27_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R27','renders':res},indent=2),encoding='utf-8'); bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(res,indent=2))
