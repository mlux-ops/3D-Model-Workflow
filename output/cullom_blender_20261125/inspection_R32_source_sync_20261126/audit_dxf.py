import ezdxf, json, collections
from pathlib import Path
from ezdxf import bbox
root=Path(r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R32\source_recovery')
out={}
for fn in ['P1_LL.dxf','P1_1F.dxf','P1_2F.dxf','P1_RF.dxf']:
 doc=ezdxf.readfile(root/fn); m=doc.modelspace(); layers=collections.Counter(); types=collections.Counter(); texts=[]
 for e in m:
  layers[e.dxf.layer]+=1; types[e.dxftype()]+=1
  if e.dxftype() in ('TEXT','MTEXT','ATTRIB','ATTDEF'):
   txt=e.dxf.text if e.dxftype()=='TEXT' else (e.text if e.dxftype()=='MTEXT' else getattr(e.dxf,'text',''))
   if txt and txt.strip(): texts.append(txt.replace('\\P',' ').strip())
 ext=bbox.extents(m,fast=False)
 box=None if not ext.has_data else {'min':[ext.extmin.x,ext.extmin.y,ext.extmin.z],'max':[ext.extmax.x,ext.extmax.y,ext.extmax.z],'size':[ext.size.x,ext.size.y,ext.size.z]}
 out[fn]={'version':doc.dxfversion,'entities':len(m),'types':dict(types),'layers':dict(layers),'bbox':box,'texts':texts[:500]}
p=root.parent/'..'/'inspection_R32_source_sync_20261126'/'NOV25_DXF_AUDIT.json'; p.write_text(json.dumps(out,indent=2),encoding='utf-8'); print(json.dumps({k:{'entities':v['entities'],'types':v['types'],'bbox':v['bbox'],'layers':v['layers'],'texts':v['texts'][:80]} for k,v in out.items()},indent=2))
