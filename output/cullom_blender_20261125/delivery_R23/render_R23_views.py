import bpy,json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent; insp=root/'inspection'; insp.mkdir(exist_ok=True)
items=[('R23 | Integrated site aerial - Garage Option A','R23_Integrated_Site_Aerial_Option_A.png'),('R23 | Integrated site aerial - Garage Option B','R23_Integrated_Site_Aerial_Option_B.png'),('R23 | Site plan - Garage Option A','R23_Site_Plan_Option_A.png'),('R23 | Site plan - Garage Option B','R23_Site_Plan_Option_B.png')]
res=[]
for sn,fn in items:
 s=bpy.data.scenes[sn]; s.render.filepath=str(insp/fn); bpy.context.window.scene=s; bpy.ops.render.render(write_still=True,scene=s.name); res.append({'scene':sn,'file':fn,'resolution':[2000,1400]})
(root/'R23_RENDER_RECEIPT.json').write_text(json.dumps({'revision':'BL-R23','renders':res,'note':'All views rendered from the R23 native file. The vegetation canopy and distant GIS massing are hidden only in these dedicated review view layers; underlying model content remains preserved.'},indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(Path(bpy.data.filepath))); print(json.dumps(res,indent=2))
