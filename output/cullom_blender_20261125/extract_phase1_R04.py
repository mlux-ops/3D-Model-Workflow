import sys,pathlib,collections,json,math
P=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'r04_deps'))
import ezdxf
from ezdxf import bbox
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
def hpoly(h):
 out=[]
 for p in h.paths.paths:
  if hasattr(p,'vertices'):
   pts=[(float(q[0]),float(q[1])) for q in p.vertices]
   if len(pts)>=3:
    a=Polygon(pts)
    if not a.is_valid:a=a.buffer(0)
    if a.area>0.0001:out.append(a)
  else:print('NONPOLY',h.dxf.handle)
 # Use symmetric difference for holes; source paths normally disjoint.
 a=Polygon()
 for p in out:a=a.symmetric_difference(p)
 return a
def polys(p):
 if p.is_empty:return []
 if p.geom_type=='Polygon':return [p]
 if hasattr(p,'geoms'):return [q for q in p.geoms if q.geom_type=='Polygon']
 return []
def coords(p):
 return {'outer':list(p.exterior.coords)[:-1],'holes':[list(r.coords)[:-1] for r in p.interiors],'area':p.area,'bounds':p.bounds}
result={}
for f in sorted((P/'phase1_dxf').glob('*.dxf')):
 doc=ezdxf.readfile(f);m=doc.modelspace();hs=[];ls=[];notes=[]
 for e in m:
  l=e.dxf.layer
  if e.dxftype()=='HATCH' and l in ('A-DETL-CUT','A-DETL-FILL'):
   p=hpoly(e)
   if p.is_empty:continue
   hs.append({'handle':e.dxf.handle,'layer':l,'polygons':[coords(q) for q in polys(p)]})
  elif l.startswith('A-DETL') and e.dxftype() in ('LINE','LWPOLYLINE','ARC'):
   if e.dxftype()=='LINE':pts=[tuple(e.dxf.start)[:2],tuple(e.dxf.end)[:2]]
   elif e.dxftype()=='LWPOLYLINE':pts=[tuple(q)[:2] for q in e.get_points('xy')];pts+=([pts[0]] if e.closed else [])
   else:
    st=e.dxf.start_angle;en=e.dxf.end_angle
    if en<st:en+=360
    n=max(4,int((en-st)/5)+1)
    pts=[(e.dxf.center.x+e.dxf.radius*math.cos(math.radians(st+(en-st)*i/n)),e.dxf.center.y+e.dxf.radius*math.sin(math.radians(st+(en-st)*i/n))) for i in range(n+1)]
   if all(100<x<810 and 0<y<380 for x,y in pts):
    ls.append({'handle':e.dxf.handle,'layer':l,'points':pts})
  elif e.dxftype() in ('TEXT','MTEXT'):
   p=tuple(e.dxf.insert)[:2];t=e.plain_text() if hasattr(e,'plain_text') else e.dxf.text
   notes.append({'handle':e.dxf.handle,'layer':l,'point':p,'text':t})
 cuts=[Polygon(q['outer'],q['holes']) for h in hs if h['layer']=='A-DETL-CUT' for q in h['polygons']]
 union=unary_union(cuts)
 comp=sorted(polys(union),key=lambda p:-p.area)
 print(f.name,'hatch polygons',len(cuts),'union components',len(comp))
 for i,p in enumerate(comp[:40]):print(i,round(p.area,1),tuple(round(x,2) for x in p.bounds))
 im=Image.new('RGB',(1400,800),'white');dr=ImageDraw.Draw(im)
 def xy(p):return ((p[0]-125)*2.05,740-(p[1]-20)*2.05)
 for a in ls:
  col='#999999' if a['layer']=='A-DETL-FINE' else '#bbbbbb'
  dr.line([xy(p) for p in a['points']],fill=col,width=1)
 for i,p in enumerate(comp):
  dr.polygon([xy(q) for q in p.exterior.coords],fill='#282d35')
  for h in p.interiors:dr.polygon([xy(q) for q in h.coords],fill='white')
  pt=p.representative_point();dr.text(xy((pt.x,pt.y)),str(i),fill='#d43824',stroke_width=1,stroke_fill='white')
 for n in notes:
  x,y=n['point'];t=n['text']
  if 150<x<745 and 42<y<351 and len(t)<70 and n['layer']=='A-ANNO-NOTE':dr.text(xy((x,y)),t.split('\n')[0][:30],fill='#227d9c')
 im.save(P/('plan_'+f.stem+'.png'))
 result[f.stem]={'source':f.name,'hatches':hs,'lines':ls,'notes':notes,'components':[coords(p) for p in comp]}
(P/'phase1_geometry_R04.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf8')

