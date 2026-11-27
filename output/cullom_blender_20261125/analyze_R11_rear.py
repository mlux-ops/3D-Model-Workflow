import json,pathlib
from shapely.geometry import Polygon,LineString,box,Point
from shapely.ops import unary_union
P=pathlib.Path(__file__).resolve().parent
G=json.loads((P/'delivery_R04/phase1_schematic_geometry.json').read_text()); A=json.loads((P/'phase1_geometry_R04.json').read_text());Q=json.loads((P/'delivery_R07/R07_geometry.json').read_text())
def u(p):return unary_union([Polygon(q['outer'],q.get('holes',[])) for q in p])
W=u(G['levels']['P1_1F']['walls']);F=u(Q['rear']['floor']);R=Q['rear']['rect']; X,Y,X2,Y2=R
for y in (Y+.05,Y+1,(Y+Y2)/2,Y2-1,Y2-.05):
    a=LineString([(590,y),(750,y)])
    print('y',y,'walls',W.intersection(a).wkt,'floor',F.intersection(a).wkt)
for l in A['P1_1F']['lines']:
    p=LineString(l['points']); x,y,X,Y=p.bounds
    if x>=710 and X<=750 and y>=290 and Y<=350 and p.length>1: print(l['handle'],l.get('layer'),[round(v,3) for v in p.bounds])
print('W206',next(w for w in G['levels']['P1_2F']['windows'] if w['mark']=='W206'))
print('rear',R)
