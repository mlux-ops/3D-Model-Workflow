import ezdxf, json
from pathlib import Path
from ezdxf import bbox
p=Path(r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R32\source_recovery\P1_RF.dxf'); doc=ezdxf.readfile(p); m=doc.modelspace(); out=[]
for e in m:
 if e.dxftype() in ('LWPOLYLINE','LINE','HATCH','SOLID','DIMENSION'):
  try:
   b=bbox.extents([e],fast=False)
   if not b.has_data:continue
   x0,x1=b.extmin.x,b.extmax.x; y0,y1=b.extmin.y,b.extmax.y; dx=x1-x0;dy=y1-y0
   if 130<dx<210 and 110<dy<175 and 250<x0<800 and 100<y0<500:
    out.append({'type':e.dxftype(),'layer':e.dxf.layer,'handle':e.dxf.handle,'min':[round(x0,3),round(y0,3)],'max':[round(x1,3),round(y1,3)],'size':[round(dx,3),round(dy,3)],'area':round(dx*dy,2)})
  except Exception:pass
print(json.dumps(out,indent=2))
