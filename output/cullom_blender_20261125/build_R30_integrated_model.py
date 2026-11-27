import bpy,json
from pathlib import Path
src=Path(bpy.data.filepath).resolve(); out=src.parent.parent/'delivery_R30'; out.mkdir(exist_ok=True); dest=out/'Cullom_Phase1_R30_Integrated_Architectural_Site_Model.blend'
if dest.exists():raise RuntimeError('R30 exists')
r29=src.parent.parent/'delivery_R29'/'Cullom_Phase1_R29_Interior_Cutaway_Views.blend'
with bpy.data.libraries.load(str(r29),link=False) as (data_from,data_to):
 data_to.scenes=[n for n in data_from.scenes if n.startswith('R29 |')]
added=[s.name for s in bpy.data.scenes if s and s.name.startswith('R29 |')]
base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']; bpy.context.window.scene=base
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'R30_BUILD_RECEIPT.json').write_text(json.dumps({'revision':'BL-R30','baseline':'BL-R28 + R29 interior-view scenes','native_source':src.name,'appended_source':r29.name,'native_output':dest.name,'change':'Integrated the R28 exterior presentation scenes and four R29 interior cutaway diagnostic scenes into a single native successor that retains the complete BL-R26 project model, both garage options, and all R26 site review scenes. R27 failed orthographic elevations/plans are not promoted; they remain historical only. R29 scenes are review views, not verified interior room perspectives or fit approval.','scenes_added':added,'not_for_construction':True},indent=2),encoding='utf-8')
print(json.dumps({'saved':str(dest),'scenes_added':added,'scene_count':len(bpy.data.scenes),'object_count':len(bpy.data.objects)},indent=2))
