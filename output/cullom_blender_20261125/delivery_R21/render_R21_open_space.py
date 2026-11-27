import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; out=root/'inspection'; out.mkdir(exist_ok=True); rows=[]
for n,f in [('R21 | Phase 2A open-space test - Garage A','R21_Phase2A_OpenSpace_Garage_A.png'),('R21 | Phase 2A open-space test - Garage B','R21_Phase2A_OpenSpace_Garage_B.png')]:
 s=bpy.data.scenes[n]; s.render.filepath=str(out/f); bpy.ops.render.render(write_still=True,scene=s.name); rows.append({'scene':n,'file':f,'resolution':[1800,1200]})
(root/'R21_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R21','renders':rows},indent=2),encoding='utf-8'); print(json.dumps(rows,indent=2))
