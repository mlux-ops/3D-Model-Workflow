import sys,pathlib,collections,math
P=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'r04_deps'))
import ezdxf
from ezdxf import bbox
for f in sorted((P/'phase1_dxf').glob('*.dxf')):
 doc=ezdxf.readfile(f);m=doc.modelspace()
 print('\nFILE',f.name)
 for e in m.query('DIMENSION'):
  a=e.dxf;print('DIM',a.handle, a.text, round(e.get_measurement(),4) if isinstance(e.get_measurement(),(int,float)) else str(e.get_measurement()),tuple(a.defpoint),tuple(a.defpoint2) if a.hasattr('defpoint2') else None,tuple(a.defpoint3) if a.hasattr('defpoint3') else None)
 if f.stem=='P1_RF':
  for e in m.query('LWPOLYLINE'):
   if e.dxf.layer in ('A-DETL-HEVY','A-DETL-MEDM','A-DETL-HIDN','A-ANNO-REFR'):
    print('ROOF',e.dxf.handle,e.dxf.layer,e.closed,[(round(x,3),round(y,3)) for x,y in e.get_points('xy')])
 if f.stem=='P1_2F':
  for e in m.query('ARC'):
   a=e.dxf; x,y,_=a.center
   if 420<x<560 and 230<y<340:print('ARC',a.handle,a.layer,tuple(a.center),a.radius,a.start_angle,a.end_angle)

