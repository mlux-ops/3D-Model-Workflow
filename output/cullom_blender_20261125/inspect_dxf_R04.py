import sys,pathlib,collections,json
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'r04_deps'))
import ezdxf
from ezdxf import bbox
for f in sorted((P/'phase1_dxf').glob('*.dxf')):
 doc=ezdxf.readfile(f); m=doc.modelspace(); print('\nFILE',f.name,'units',doc.units,'bounds',bbox.extents(m),flush=True)
 g=collections.defaultdict(list)
 for e in m:g[e.dxf.layer].append(e)
 for l,es in g.items():
  b=bbox.extents(es)
  print('LAYER',l,len(es),dict(collections.Counter(e.dxftype() for e in es)),str(b),flush=True)
 for e in m.query('TEXT MTEXT'):
  t=e.plain_text() if hasattr(e,'plain_text') else e.dxf.text
  print('TEXT',e.dxf.layer,tuple(e.dxf.insert),t.replace('\n',' / '),flush=True)
 print('BLOCKS',[(b.name,len(b)) for b in doc.blocks if not b.name.startswith('*')][:100],flush=True)

