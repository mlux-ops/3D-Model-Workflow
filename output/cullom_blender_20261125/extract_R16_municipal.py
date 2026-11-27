import json,pathlib,struct,zipfile,math,hashlib
import numpy as np
from PIL import Image,ImageDraw
from shapely.geometry import Polygon,LineString,box,Point
from shapely.ops import unary_union,polygonize,snap
from shapely import make_valid
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R04';B=P/'delivery_CONTEXT_R01';C=P/'delivery_CONTEXT_R02';R15=P/'delivery_CONTEXT_R03'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());R=Q['registration'];E=R['extent_epsg3435'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);extent=Polygon(R['extent_project_ft'])
def xy(a):
 p=np.asarray(a)-org;return np.stack([p@nu,p@wu],axis=-1)
def parts(g,typ):
 if g.is_empty:return []
 if g.geom_type==typ:return [g]
 if hasattr(g,'geoms'):return [p for q in g.geoms for p in parts(q,typ)]
 return []
def shp(name,polygon):
 z=zipfile.ZipFile(O/(name+'.zip'));n=next(x for x in z.namelist() if x.lower().endswith('.shp'));b=z.read(n);typ=struct.unpack_from('<i',b,32)[0];pos=100;features=[];total=0
 while pos+8<=len(b):
  id,size=struct.unpack_from('>ii',b,pos);p=pos+8;pos=p+size*2;total+=1
  t=struct.unpack_from('<i',b,p)[0]
  if t not in (3,5,13,15,23,25):continue
  x1,y1,x2,y2=struct.unpack_from('<4d',b,p+4)
  if x2<E['xmin']-20 or x1>E['xmax']+20 or y2<E['ymin']-20 or y1>E['ymax']+20:continue
  npa,npt=struct.unpack_from('<ii',b,p+36);ind=list(struct.unpack_from('<'+'i'*npa,b,p+44))+[npt];pts=xy(np.frombuffer(b,dtype='<f8',count=npt*2,offset=p+44+npa*4).reshape(-1,2))
  if polygon:
   g=Polygon()
   for a,d in zip(ind[:-1],ind[1:]):
    if d-a>=4:g=g.symmetric_difference(make_valid(Polygon(pts[a:d])))
   g=make_valid(g).intersection(extent)
   for q in parts(g,'Polygon'):
    if q.area>.05:features.append({'record':id,'outer':list(q.exterior.coords),'holes':[list(h.coords) for h in q.interiors]})
  else:
   for a,d in zip(ind[:-1],ind[1:]):
    if d-a<2:continue
    g=LineString(pts[a:d]).intersection(extent)
    for q in parts(g,'LineString'):
     if q.length>.05:features.append({'record':id,'line':list(q.coords)})
 print(name,'type',typ,'total',total,'selected',len(features),flush=True);return features
curbs=shp('curb_lines',False);walks=shp('sidewalks',True)
(O/'R16_municipal_local.json').write_text(json.dumps({'curbs':curbs,'sidewalks':walks,'crs':'NAD83 Illinois East US survey feet EPSG:3435; municipal native coordinates; local transform R15 unchanged','time':'curbs last published 2011; sidewalks December 2011 draft; compare 2025 aerial'},separators=(',',':')))
def pix(v):
 p=org+nu*v[0]+wu*v[1];return ((p[0]-E['xmin'])*2048/660,(E['ymax']-p[1])*2048/660)
im=Image.open(B/'CookCounty_2025_ortho.jpg').convert('RGB');d=ImageDraw.Draw(im)
for f in curbs:d.line([pix(v) for v in f['line']],fill='cyan',width=3)
for f in walks:d.line([pix(v) for v in f['outer']],fill='yellow',width=2)
for f in Q['subject_polygon']:d.line([pix(v) for v in f['outer']+[f['outer'][0]]],fill='magenta',width=3)
im.save(O/'R16_municipal_overlay_full.jpg',quality=93)
cx,cy=pix((43,16));im.crop((int(cx-500),int(cy-550),int(cx+500),int(cy+550))).save(O/'R16_municipal_overlay_near.jpg',quality=95)
# Planar polygons created from complete curb rings plus extent. Report area and sample point for choosing actual pavement.
lines=[LineString(f['line']) for f in curbs];polys=list(polygonize(unary_union(lines+[extent.boundary])));print('polygonized',len(polys),[(round(g.area),[round(x,1) for x in g.representative_point().coords[0]]) for g in sorted(polys,key=lambda p:p.area,reverse=True)[:20]],flush=True)

