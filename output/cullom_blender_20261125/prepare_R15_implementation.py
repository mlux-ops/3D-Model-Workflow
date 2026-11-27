import pathlib,json,math,hashlib
import numpy as np
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles,make_valid
from shapely.strtree import STRtree
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';C=P/'delivery_CONTEXT_R02';O=P/'delivery_CONTEXT_R03'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());G=json.loads((C/'R14_GEOMETRY.json').read_text());F=json.loads((C/'R14_CONFORMED.json').read_text());M=json.loads((O/'R15_city_matches.json').read_text());base={r['id']:r for r in Q['buildings']};fits={r['id']:r for r in G['roofs']};accepted={r['id'] for r in F['accepted']}
def parts(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g] if g.area>1e-6 else []
 if hasattr(g,'geoms'):return [p for h in g.geoms for p in parts(h)]
 return []
def tri(g):return [list(t.exterior.coords)[:3] for p in parts(g) for t in constrained_delaunay_triangles(p).geoms if t.area>1e-7]
def geom(r):return unary_union([Polygon(p['outer'],p['holes']) for p in r['footprint']])
def plane(t):
 a,b,c=np.array(t);dx=b-a;dy=c-a;det=dx[0]*dy[1]-dx[1]*dy[0]
 def z(x,y):
  u=((x-a[0])*dy[1]-(y-a[1])*dy[0])/det;v=(dx[0]*(y-a[1])-dx[1]*(x-a[0]))/det
  return float(a[2]+u*dx[2]+v*dy[2])
 return z
# Confirmed lower front-roof zones; use lower DSM quartiles and city wall plane / aerial visual break, not exact surveyed dimensions.
specs={
 567374:(17.85,1,18.2,'G0.4 main-wall setback and 2015 city footprint; 2022 DSM front quartile 18.2 ft, canopy interference. Interpret low porch/projection, main roof unchanged.'),
 567543:(17.09,1,15.2,'G0.4 front projection; 2015 city wall and DSM 14.6-15.5 ft median front strip vs 28 ft main roof.'),
 567389:(15.05,1,13.0,'2015 city wall plane; aerial front projection and DSM 11.6 ft median first strip, 19 ft mixed transition.'),
 569077:(-83.2,-1,14.2,'2022 DSM median 13.7-14.2 ft in 2-6 ft front strip vs 27.5 ft at 8-10 ft; aerial shows lower projection. City footprint does not separate porch.')
}
porches=[]
for id,(cut,sign,level,note) in specs.items():
 assert id not in accepted
 r=base[id];g=geom(r);lo,yl,hi,yh=g.bounds
 cutpoly=box(-1000,-1000,cut,1000) if sign==1 else box(cut,-1000,1000,1000)
 lower=g.intersection(cutpoly);main=g.difference(lower)
 assert lower.area>10 and main.area>0
 # keep original main roof facets, clipping only projection. Exact union of plan areas unchanged.
 rt=[]
 for t in r['roof_tris']:
  p=Polygon([x[:2] for x in t]);z=plane(t)
  for p2 in tri(p.intersection(main)):rt.append([[x,y,z(x,y)] for x,y in p2])
 # shallow porch roof slopes toward street, approximate 0.5ft over projection depth; bounded by DSM.
 def pz(x,y):return level+.5*(min(1,max(0,(x-lo)/max(.01,cut-lo))) if sign==1 else min(1,max(0,(hi-x)/max(.01,hi-cut))))
 pr=[[[x,y,pz(x,y)] for x,y in t] for t in tri(lower)]
 # all roof triangles, preserve discontinuity between lower and higher via explicit step-wall triangles.
 walls=[]
 def outer_walls(tris,sub,kind):
  edges={}
  for t in tris:
   for a,b in zip(t,t[1:]+t[:1]):
    key=tuple(sorted((tuple(round(x,5) for x in a),tuple(round(x,5) for x in b))));edges[key]=edges.get(key,0)+1
  for (a,b),cnt in edges.items():
   if cnt!=1:continue
   if sub.boundary.distance(Point((a[0]+b[0])/2,(a[1]+b[1])/2))>.025:continue
   # vertical wall only to porch roof where common cut; elsewhere extend to ground
   common=abs(a[0]-cut)<.025 and abs(b[0]-cut)<.025
   if common and kind=='lower':continue
   bottom0=pz(*a[:2]) if common else r['ground_ft']-.2
   bottom1=pz(*b[:2]) if common else r['ground_ft']-.2
   walls.append({'vertices':[[a[0],a[1],bottom0],[b[0],b[1],bottom1],list(b),list(a)],'part':'step' if common else kind})
 outer_walls(rt,main,'main');outer_walls(pr,lower,'lower')
 union=unary_union([Polygon([v[:2] for v in t]) for t in rt+pr]);assert union.symmetric_difference(g).area<.08
 oldmax=max(v[2] for t in r['roof_tris'] for v in t);newmax=max(v[2] for t in rt for v in t);assert abs(oldmax-newmax)<.001
 porches.append({'id':id,'address':r['address'],'cut_x_ft':cut,'front_sign':sign,'porch_roof_elevation_ft':level,'area_sqft':lower.area,'main_roof_tris':rt,'lower_roof_tris':pr,'walls':walls,'basis':note,'max_preserved_ft':newmax,'lower_rings':[list(p.exterior.coords) for p in parts(lower)]})
# R14 terrain remains unchanged. Refine observed Cullom bands within 5..143 ft west of Oakley; taper to R14 outside this area.
# Orthophoto grid shows north curb at approx -19 to -20, south at -50; sidewalks near x -1..-7 and -60..-65.
# Local axis: x north, y west. At y=3 use legacy bounds to preserve corner transitions. At y=145 return to legacy.
# Interpolate shift continuously across endpoints. Do not alter Oakley/other streets beyond visible evidence.
def strip(oldlo,oldhi,newlo,newhi):
 y=[3,22,121,145];lo=[oldlo,newlo,newlo,oldlo];hi=[oldhi,newhi,newhi,oldhi]
 return Polygon([(x,yy) for x,yy in zip(lo,y)]+[(x,yy) for x,yy in reversed(list(zip(hi,y)))])
patch=box(-67,3,-.2,145)
raw={k:make_valid(unary_union([Polygon([v[:2] for v in t]) for t in faces])) for k,faces in F['surfaces'].items()}
kinds=['roads','alleys','sidewalks','curbs','parkways']
localroads=strip(-47,-16,-49.6,-19.3)
localcurbs=strip(-47.55,-47,-50.15,-49.6).union(strip(-16,-15.45,-19.3,-18.75))
localwalk=strip(-11,-6,-7.2,-1.5).union(strip(-60,-55,-64.5,-59.0))
localpark=strip(-55,-47.55,-59,-50.15).union(strip(-15.45,-11,-18.75,-7.2))
new={k:raw[k].difference(patch) for k in kinds}
for k,g in [('roads',localroads),('curbs',localcurbs),('sidewalks',localwalk),('parkways',localpark)]:new[k]=new[k].union(g.intersection(patch))
# Existing six R14 paths retained; extend four north-side paths to meet newly corrected sidewalk line,
# aligned to existing trace rather than inventing new surveyed driveway extents.
paths={k:g for k,g in raw.items() if k not in kinds}
for k,g in list(paths.items()):
 if 'Cullom front walk' not in k:continue
 _,y0,_,y1=g.bounds
 # Only connect actual prior path band to sidewalk; no expansion into subject.
 paths[k]=g.union(box(-2.1,y0,.05,y1))
# Painted crosswalk lines visibly present immediately west of Oakley in 2025 aerial. Approximate trace.
markings=box(-48.8,4.3,-20.0,4.75).union(box(-48.8,-.1,-20.0,.35)).intersection(new['roads'])
# Conform changed surfaces to exact R14 terrain plane using clipped triangulation. Keep untouched R14 terrain.
layers=[('roads',new['roads']),('alleys',new['alleys']),('curbs',new['curbs'])]+list(paths.items())+[('sidewalks',new['sidewalks']),('parkways',new['parkways'])]
# Prioritize roads and curbs, paths then sidewalks/parkways; no overlapping polygons.
tree=STRtree([g for k,g in layers]);out={k:[] for k,g in layers};out['crosswalk']=[];offset={'roads':.018,'alleys':.022,'sidewalks':.075,'curbs':.18,'parkways':.04}
for t in G['terrain']:
 p=Polygon([v[:2] for v in t])
 if p.area<1e-7:continue
 ids=sorted(tree.query(p,predicate='intersects'))
 if not ids:continue
 z=plane(t);rem=p
 for i in ids:
  k,g=layers[i];part=rem.intersection(g)
  if part.is_empty:continue
  rem=rem.difference(part)
  for q in tri(part):out[k].append([[x,y,z(x,y)+offset.get(k,.075)] for x,y in q])
  if rem.is_empty:break
 if p.intersects(markings):
  for q in tri(p.intersection(markings)):out['crosswalk'].append([[x,y,z(x,y)+.025] for x,y in q])
# Source-specific city year/stories reference metadata for 21 matches, never exact window count.
result={'base_native_sha256':'eb31360170edb0dc79268dcb1d966cbe80abea7a3edfce968f5237ebf67c0c00','porches':porches,'city_matches':M,'surfaces':out,'street_trace':{'basis':'2025 aerial local grid: approximately x=-19.3 north curb, x=-49.6 south curb, north sidewalk x=-7.2..-1.5; tapered at y=3/145 to retain baseline continuity. Visible crosswalk traces near Oakley approximate. No civil design.','patch_bounds_ft':list(patch.bounds),'subject_access':'No alley access; all subject geometry untouched.'},'source_ids':{'block_survey':'G0.4 Nov17, 2026; Drive 1X3JIzJo5EAsRdYCf9RdK8PgwwJnxtaNv','city':'Chicago Data Portal syp8-uezg, 2015 footprint check; 563 records, 21 matched principal structures','county':'R14 sources retained'}}
(O/'R15_IMPLEMENTATION_GEOMETRY.json').write_text(json.dumps(result,separators=(',',':')))
print('porches',[(r['address'],round(r['area_sqft'],2),r['porch_roof_elevation_ft']) for r in porches])
print('surface counts',{k:len(v) for k,v in out.items()})

