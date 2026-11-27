import json,pathlib,math
import numpy as np
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, make_valid
from shapely.strtree import STRtree
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';O=P/'delivery_CONTEXT_R02'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());R=json.loads((O/'R14_GEOMETRY.json').read_text())
base={r['id']:r for r in Q['buildings']}
def geom(records):return unary_union([Polygon(x['outer'],x['holes']) for x in records])
def polys(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g] if g.area>1e-7 else []
 if hasattr(g,'geoms'):return [p for x in g.geoms for p in polys(x)]
 return []
# Validate prepared candidate roof surfaces against unchanged footprint and authoritative height.
accepted=[];rejected=[]
for f in R['roofs']:
 b=base[f['id']];g=geom(b['footprint'])
 gs=[Polygon([(v[0],v[1]) for v in t]) for t in f['roof_tris']]
 union=unary_union(gs);area_delta=union.symmetric_difference(g).area
 over=sum(x.area for x in gs)-union.area
 delta=f['new_max_relative_ft']-f['old_max_relative_ft']
 reason=[]
 if area_delta>max(.1,g.area*.0005):reason.append('footprint difference')
 if over>max(.1,g.area*.0005):reason.append('overlapping roof triangles')
 if abs(delta)>max(3.5,min(5,b['height_ft']*.15)):reason.append('whole-building maximum inconsistent with GIS height')
 if f['p80_residual_ft']>2.65:reason.append('roof fit residual > 2.65 ft')
 if not f['walls']:reason.append('no wall faces')
 # Coverage of boundary by bottom wall segments, tolerate split rounding.
 from shapely.geometry import LineString
 wall_len=sum(math.dist(w[0][:2],w[1][:2]) for w in f['walls'])
 if abs(wall_len-g.length)>max(.15,g.length*.002):reason.append('wall boundary incomplete')
 rr={'id':f['id'],'address':f['address'],'roof_model':f['roof_model'],'difference_from_GIS_max_ft':delta,'area_difference_sqft':area_delta,'overlap_sqft':over,'wall_length_error_ft':wall_len-g.length,'p80_ft':f['p80_residual_ft'],'reasons':reason}
 (rejected if reason else accepted).append(rr)
# Exact shared elevation plane for hardscape. Split existing prepared triangles against the prior aerial-traced shapes;
# keep terrain continuous and place overlay on the same triangle planes, avoiding uneven intersecting surfaces.
kinds=['roads','alleys','sidewalks','curbs','parkways']
layers=[]
for k in kinds:
 g=make_valid(unary_union([Polygon([v[:2] for v in t]) for t in Q['surfaces'][k]]))
 layers.append((k,g))
for p in R['paths']:
 g=make_valid(unary_union([Polygon([v[:2] for v in t]) for t in p['faces']]))
 layers.append((p['name'],g))
# Lower-offset roadway, curb/sidewalk relief schematic; no engineered design dimensions.
offset={'roads':.018,'alleys':.022,'sidewalks':.075,'curbs':.18,'parkways':.04}
# keep each terrain triangle and conform every overlay to its interpolation. Priority avoids coincident paths.
out={k:[] for k,g in layers}
idx=STRtree([g for k,g in layers])
for f in R['terrain']:
 t=Polygon([v[:2] for v in f])
 if t.area<1e-7:continue
 candidates=sorted(idx.query(t,predicate='intersects'))
 if not candidates:continue
 a,b,c=np.array(f,dtype=float)
 d1=b-a;d2=c-a;det=d1[0]*d2[1]-d1[1]*d2[0]
 if abs(det)<1e-10:continue
 def zz(x,y):
  dx=x-a[0];dy=y-a[1]
  u=(dx*d2[1]-dy*d2[0])/det;v=(d1[0]*dy-d1[1]*dx)/det
  return float(a[2]+u*d1[2]+v*d2[2])
 rem=t
 # explicit paths take priority over parkway, sidewalk; roads/alleys stay first.
 order=sorted(candidates,key=lambda i:0 if i<2 else 1 if i==3 else 2 if i>=5 else 3 if i==2 else 4)
 for i in order:
  name,g=layers[i];part=rem.intersection(g)
  if part.is_empty:continue
  rem=rem.difference(part)
  for poly in polys(part):
   for tr in constrained_delaunay_triangles(poly).geoms:
    if tr.area<=1e-6:continue
    out[name].append([[float(x),float(y),zz(x,y)+offset.get(name,.075)] for x,y in list(tr.exterior.coords)[:3]])
  if rem.is_empty:break
rec={'accepted':accepted,'rejected':rejected,'surfaces':out,'terrain_surface_relation':'Each hardscape face lies on its original prepared terrain triangle plane plus visualization offset; layers are disjoint in plan. Project datum transition retained. Six additional paths included where they survive clipping.'}
(O/'R14_CONFORMED.json').write_text(json.dumps(rec,separators=(',',':')))
print('roof accepted',len(accepted),'rejected',len(rejected))
print('near rejected',[(x['id'],x['reasons']) for x in rejected if base[x['id']]['near']])
print('surface counts',{k:len(v) for k,v in out.items()},flush=True)

