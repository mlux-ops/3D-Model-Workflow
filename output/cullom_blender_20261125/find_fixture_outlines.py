import sys,pathlib,json,collections
P=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import LineString,box,Polygon
from shapely.ops import unary_union,polygonize
a=json.load(open(P/'phase1_geometry_R04.json',encoding='utf8'))
regions={'P1_2F':[('primary vanity',190,195,295,230),('tub',195,230,267,285),('hall vanity',440,50,580,94),('bath1 vanity',580,280,616,320)],'P1_1F':[('island',250,198,346,292),('powder vanity',554,245,601,286),('kitchen cabinet',195,310,416,342)],'P1_LL':[('bath3',566,190,655,300)]}
for k,rs in regions.items():
 for n,x0,y0,x1,y1 in rs:
  q=box(x0,y0,x1,y1);ls=[]
  for r in a[k]['lines']:
   line=LineString(r['points'])
   if q.covers(line):ls.append(line)
  ps=list(polygonize(unary_union(ls)))
  print('REGION',k,n)
  for p in sorted(ps,key=lambda p:-p.area)[:40]:
   if p.area>12:print(round(p.area,1),[round(x,3) for x in p.bounds])

