import pathlib,json,math,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
from shapely.geometry import shape,Polygon,box,Point
from shapely.ops import transform,unary_union
from shapely import contains_xy,make_valid
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R03';B=P/'delivery_CONTEXT_R01';C=P/'delivery_CONTEXT_R02'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());R=Q['registration'];E=R['extent_epsg3435'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);datum=R['grade_datum_source_ft']
# EPSG:3435 Transverse Mercator (GRS80), geographic WGS84 treated as NAD83 for city source; model-level tolerance.
a=6378137.;e2=2/298.257222101-1/298.257222101**2;ep=e2/(1-e2);k=.999975
def mer(p):return a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p)-35*e2**3/3072*np.sin(6*p))
def project(lon,lat):
 p=np.radians(lat);lam=np.radians(lon+88+1/3);N=a/np.sqrt(1-e2*np.sin(p)**2);T=np.tan(p)**2;C=ep*np.cos(p)**2;A=np.cos(p)*lam
 east=300000+k*N*(A+(1-T+C)*A**3/6+(5-18*T+T*T+72*C-58*ep)*A**5/120)
 north=k*(mer(p)-mer(math.radians(36+2/3))+N*np.tan(p)*(A*A/2+(5-T+9*C+4*C*C)*A**4/24+(61-58*T+T*T+600*C-330*ep)*A**6/720))
 return east*3937/1200,north*3937/1200
def xy(lon,lat,z=None):
 x,y=project(np.asarray(lon),np.asarray(lat));dx=x-org[0];dy=y-org[1];return dx*nu[0]+dy*nu[1],dx*wu[0]+dy*wu[1]
print('projection test',project(-87.686391,41.959739));assert np.linalg.norm(np.array(project(-87.686391,41.959739))-[1160208.37772,1928582.97483])<.03
D=np.asarray(Image.open(C/'DTM2022.tif'),float);S=np.asarray(Image.open(C/'DSM2022.tif'),float);yy,xx=np.indices(D.shape);east=E['xmin']+xx+.5;north=E['ymax']-yy-.5
X=(east-org[0])*nu[0]+(north-org[1])*nu[1];Y=(east-org[0])*wu[0]+(north-org[1])*wu[1]
def pix(v):
 p=org+nu*v[0]+wu*v[1];return ((p[0]-E['xmin'])*2048/660,(E['ymax']-p[1])*2048/660)
def geom(r):return unary_union([Polygon(p['outer'],p['holes']) for p in r['footprint']])
def hstats(g):
 v=S[contains_xy(g,X,Y)]-datum
 return [round(float(x),2) for x in np.percentile(v,[10,25,50,75,90])] if len(v)>3 else []
city=json.loads((O/'city_footprints.json').read_text());results=[]
im=Image.open(B/'CookCounty_2025_ortho.jpg').convert('RGB');dr=ImageDraw.Draw(im)
for r in Q['buildings']:
 if r['accessory_interpreted'] or not r['near']:continue
 fields=r['address'].split();a0,d0,n0=fields[:3]
 matches=[f for f in city if f.get('f_add1')==a0 and f.get('pre_dir1')==d0 and f.get('st_name1')==n0 and f.get('bldg_statu')=='ACTIVE']
 if len(matches)!=1:continue
 f=matches[0];cg=make_valid(transform(xy,shape(f['the_geom'])));g=geom(r);ov=g.intersection(cg).area
 if ov<cg.area*.55 or ov<g.area*.38:continue
 item={'id':r['id'],'address':r['address'],'city_id':f['bldg_id'],'city_stories':f.get('stories'),'city_year':f.get('year_built'),'county_bounds':list(g.bounds),'city_bounds':list(cg.bounds),'overlap_sqft':ov,'city_area_sqft':cg.area,'county_area_sqft':g.area,'city_rings':[list(p.exterior.coords) for p in (cg.geoms if hasattr(cg,'geoms') else [cg]) if p.geom_type=='Polygon']}
 # DSM cross sections near primary street; list medians for each 2ft interval, to identify actual porch roofs and lower attachments.
 axis=0 if n0=='CULLOM' else 1;low=(g.bounds[axis] if (n0=='OAKLEY' and g.centroid.y>0) or (n0=='CULLOM' and g.centroid.x>0) else -g.bounds[axis+2]);sign=1 if (n0=='OAKLEY' and g.centroid.y>0) or (n0=='CULLOM' and g.centroid.x>0) else -1
 v=X if axis==0 else Y;mask=contains_xy(g.buffer(-.6),X,Y)
 hs=[]
 for b0 in range(0,18,2):
  vals=S[mask&(sign*v>=low+b0)&(sign*v<low+b0+2)]-datum
  hs.append([b0,len(vals),[round(float(t),1) for t in np.percentile(vals,[25,50,75])] if len(vals)>3 else []])
 item['front_depth_DSM']=hs;results.append(item)
 for r0 in item['city_rings']:dr.line([pix(v) for v in r0],fill='cyan',width=3)
 for p in r['footprint']:
  pts=[pix(v) for v in p['outer']];dr.line(pts+[pts[0]],fill='orange',width=2)
 dr.text(pix((g.centroid.x,g.centroid.y)),str(r['id'])[-3:],fill='white',stroke_width=2,stroke_fill='black')
 if r['id'] in (567374,567543,566782,567166,567389,569016,569077,566337,566055):print(item['address'],'city',item['city_id'],'county',np.round(g.bounds,2).tolist(),'city bounds',np.round(cg.bounds,2).tolist(),'overlap',round(ov/g.area,2),'DSM',hs)
(O/'R15_city_matches.json').write_text(json.dumps(results,indent=2))
cx,cy=pix((43,16));im.crop((int(cx-480),int(cy-525),int(cx+480),int(cy+525))).save(O/'R15_city_county_overlay.jpg',quality=95)
print('matched',len(results))

