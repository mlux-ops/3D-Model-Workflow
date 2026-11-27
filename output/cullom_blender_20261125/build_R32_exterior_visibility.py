import bpy,json
from pathlib import Path
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R32'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R32_Interior_Exterior_Presentation.blend'
if dest.exists():raise RuntimeError('R32 exists')
scenes=['R31 | Cullom street clear exterior','R31 | Oakley frontage clear exterior']
def find(layer,name):
 if layer is None:return None
 if layer.collection and layer.collection.name==name:return layer
 for ch in layer.children:
  x=find(ch,name)
  if x:return x
 return None
changes=[]
for sn in scenes:
 s=bpy.data.scenes[sn]
 for vl in s.view_layers:
  for name in ['08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']:
   x=find(vl.layer_collection,name)
   if x:
    x.exclude=True; changes.append({'scene':sn,'collection':name,'exclude':x.exclude})
# Also add a second exterior view per direction with the complete neighborhood context excluded only if the layer exclusion check above fails.
for sn in scenes:
 s=bpy.data.scenes[sn]
 s.render.resolution_x=2200; s.render.resolution_y=1400; s.render.resolution_percentage=100
# Preserve all R30/R31 content and set the original R30 base scene active.
bpy.context.window.scene=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R32_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R32','baseline':'BL-R31 (BL-R30/BL-R26 preserved)','native_source':src.name,'native_output':dest.name,'changes':changes,'purpose':'Correct exterior presentation view-layer exclusions after scene layer trees were materialized on reopen. Hide interpreted vegetation canopy and distant GIS massing in the two exterior presentation scenes only. All original geometry and all other scenes are preserved.','not_for_construction':True},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'changes':changes},indent=2))
