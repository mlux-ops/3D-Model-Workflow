import json,sys,pathlib,collections
P=pathlib.Path(__file__).parent
sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
a=json.load(open(P/'phase1_geometry_R04.json',encoding='utf8'))
def ranges(k,seg,fix,a0,a1):
 ps=[Polygon(p['outer'],p['holes']) for p in a[k]['components']]
 u=unary_union(ps)
 ln=LineString([(a0,fix),(a1,fix)]) if seg=='x' else LineString([(fix,a0),(fix,a1)])
 x=ln.difference(u);parts=list(x.geoms) if hasattr(x,'geoms') else [x]
 return [(round(min(p.coords[0][0 if seg=='x' else 1],p.coords[-1][0 if seg=='x' else 1]),3),round(max(p.coords[0][0 if seg=='x' else 1],p.coords[-1][0 if seg=='x' else 1]),3)) for p in parts if p.geom_type=='LineString' and p.length>3]
for k in ['P1_1F','P1_2F','P1_LL']:
 print(k)
 for seg,fix,p,q in [('x',49,151.2 if k!='P1_LL' else 188.7,741.7 if k!='P1_LL' else 776.7),('x',346,187.2,741.7 if k!='P1_LL' else 776.7),('y',154.5,45,200.0),('y',192.5,202,350),('y',737.5,45,350)]:
  if k=='P1_LL':
   if seg=='x':fix=50 if fix<100 else 346
   elif fix<300:fix=194;p=46;q=349
   else:fix=771
  print(seg,fix,ranges(k,seg,fix,p,q))
regions={'P1_2F':[('primary vanity',195,198,295,223),('tub',196,231,265,281),('hall vanity',440,54,578,90),('bath1 vanity',580,277,616,311)],'P1_1F':[('island',245,200,345,290),('powder vanity',554,246,598,285),('cabinet',195,315,416,342)],'P1_LL':[('bath3',566,190,655,300)]}
for k,rs in regions.items():
 for name,x0,y0,x1,y1 in rs:
  print('REGION',k,name)
  for l in a[k]['lines']:
   ps=l['points']; xs=[p[0] for p in ps];ys=[p[1] for p in ps]
   if min(xs)>=x0 and max(xs)<=x1 and min(ys)>=y0 and max(ys)<=y1 and len(ps)>3 and (max(xs)-min(xs)>5 and max(ys)-min(ys)>5):
    print(l['handle'],l['layer'],len(ps),[round(v,2) for v in (min(xs),min(ys),max(xs),max(ys))])

