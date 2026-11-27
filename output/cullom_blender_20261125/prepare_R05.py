import sys,pathlib,json,math
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text())
O=P/'delivery_R05';O.mkdir(exist_ok=True)
def poly(p):return Polygon(p['outer'],p['holes'])
def union(p):return unary_union([poly(q) for q in p])
def enc(q):
 q=q.buffer(0);ps=[q] if q.geom_type=='Polygon' else [x for x in getattr(q,'geoms',[]) if x.geom_type=='Polygon']
 return [{'outer':list(p.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in p.interiors],'triangles':[list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(p).geoms if t.area>1e-7],'area':p.area} for p in ps if p.area>.005]
out={'grade':enc(box(60,-55,850,435).difference(box(*G['lower_level_extent_in']))),'wet':[],'slab_edges':[],'wc':[]}
for name,k,rect,tex in [('Primary bath and WC','P1_2F',[196.179,194.641,292.31,341.861],156),('Bath 2','P1_2F',[450.951,53.955,575.19,149.39],156),('Bath 1','P1_2F',[556.565,256.05,605.01,341.861],157),('Powder','P1_1F',[556.565,253.3,594.963,341.861],21),('Lower bath 3 and WC','P1_LL',[591.118,195,651.22,293.5],156)]:
 q=box(*rect).intersection(union(G['levels'][k]['floor'])).difference(union(G['levels'][k]['walls']))
 out['wet'].append({'name':name,'level':k,'tex':tex,'parts':enc(q),'area_sf':q.area/144})
# Keep cladding flush with existing envelope. Use original body boundary and a thin interior strip,
# not a dimensional addition to the building.
body=union(G['body']);band=body.difference(body.buffer(-.35,join_style=2))
out['slab_edges']=enc(band)
# Fit-study envelopes based on plan symbol direction, without installation claims.
for name,k,x,y,angle,kind in [('Primary WC','P1_2F',278,341,180,'AP'),('Powder WC','P1_1F',576,341,180,'AP'),('Bath 1 WC','P1_2F',557,303,-90,'Aquia'),('Bath 2 WC','P1_2F',573,131,90,'Aquia')]:
 w,d=(15,21.25) if kind=='AP' else (15.5,28.3125);a=math.radians(angle)
 p=Polygon([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in [(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)]])
 floor=union(G['levels'][k]['floor']);wall=union(G['levels'][k]['walls'])
 overlap=p.intersection(wall).area;out['wc'].append({'name':name,'level':k,'anchor':[x,y],'angle':angle,'kind':kind,'width':w,'depth':d,'fit':floor.buffer(.1).covers(p) and overlap<1,'wall_overlap_sq_in':overlap})
(O/'correction_geometry.json').write_text(json.dumps(out,indent=2))
print('Prepared',[(x['name'],round(x['area_sf'],2)) for x in out['wet']],'WC',out['wc'])

