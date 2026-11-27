import sys,pathlib,collections,json,math
P=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'r04_deps'))
import ezdxf
from ezdxf import bbox
for f in sorted((P/'phase1_dxf').glob('*.dxf')):
 d=ezdxf.readfile(f);m=d.modelspace();print('\nFILE',f.name)
 for h in m.query('HATCH'):
  if h.dxf.layer!='A-DETL-CUT':continue
  b=bbox.extents([h]); w=b.extmax.x-b.extmin.x;dep=b.extmax.y-b.extmin.y
  print(h.dxf.handle, h.dxf.pattern_name,h.dxf.color, 'paths',len(h.paths.paths),[(type(p).__name__,len(p.vertices) if hasattr(p,'vertices') else len(p.edges)) for p in h.paths.paths], 'box',tuple(round(x,3) for x in [b.extmin.x,b.extmin.y,b.extmax.x,b.extmax.y]),'size',round(w,3),round(dep,3))

