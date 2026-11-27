import pathlib,sys,collections,ezdxf
from ezdxf import bbox
P=pathlib.Path(__file__).parent
doc=ezdxf.readfile(P/'manufacturer_R04'/'TOTO_AP_CT426CFG.dxf');m=doc.modelspace()
print('units',doc.units,'msp',collections.Counter(e.dxftype() for e in m),'extents',bbox.extents(m))
for b in doc.blocks:
 if len(b)>0:print('block',b.name,len(b),collections.Counter(e.dxftype() for e in b),bbox.extents(b))
for e in m:
 if e.dxftype() in ('INSERT','3DSOLID','MESH','POLYLINE'):print(e.dxftype(),e.dxf.handle,str(e.dxfattribs())[:300])

