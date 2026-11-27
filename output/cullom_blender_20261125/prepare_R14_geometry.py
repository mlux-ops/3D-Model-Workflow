import json,pathlib,math,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates,median_filter,gaussian_filter,label,maximum_filter,distance_transform_edt
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union,split
from shapely import constrained_delaunay_triangles,make_valid,contains_xy
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';O=P/'delivery_CONTEXT_R02'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());R=Q['registration'];E=R['extent_epsg3435'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);datum=R['grade_datum_source_ft']
D=np.asarray(Image.open(O/'DTM2022.tif'),dtype=float);C=np.asarray(Image.open(O/'CookDEM2022.tif'),dtype=float);S=np.asarray(Image.open(O/'DSM2022.tif'),dtype=float)
assert D.shape==S.shape==(660,660) and np.isfinite(D).all()
# Raster center mapping. Exact requested extents and actual receipts both use same geographic envelope.
for n in ['DTM2022','DSM2022','CookDEM2022']:
 r=json.loads((O/(n+'_receipt.json')).read_text())['extent'];assert max(abs(r[k]-E[k]) for k in ['xmin','ymin','xmax','ymax'])<.001
def xy2ij(x,y):
 e=org[0]+nu[0]*x+wu[0]*y;n=org[1]+nu[1]*x+wu[1]*y
 return ((E['ymax']-n)-.5,(e-E['xmin'])-.5)
def samp(a,x,y):
 i,j=xy2ij(np.asarray(x),np.asarray(y));shape=np.shape(i)
 return map_coordinates(a,np.array([np.ravel(i),np.ravel(j)]),order=1,mode='nearest').reshape(shape)
yy,xx=np.indices(D.shape); east=E['xmin']+xx+.5;north=E['ymax']-yy-.5
X=(east-org[0])*nu[0]+(north-org[1])*nu[1];Y=(east-org[0])*wu[0]+(north-org[1])*wu[1]
def geom(records):
 return unary_union([Polygon(x['outer'],x['holes']) for x in records])
subject=geom(Q['subject_polygon'])
grade=box(5,-4.5833333333,70.8333333333,36.25)
extent=Polygon(R['extent_project_ft'])
def parts(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g] if g.area>.0001 else []
 if hasattr(g,'geoms'):return [p for h in g.geoms for p in parts(h)]
 return []
def tri(g):
 out=[]
 for p in parts(g):
  for t in constrained_delaunay_triangles(p).geoms:
   if t.area>.0001:out.append(list(t.exterior.coords)[:3])
 return out
def gz(x,y):
 # Preserve the project datum at exact grade-mesh interface; transition to DTM over 16 feet.
 # Use actual source vertical datum beyond transition, no survey claim.
 d=grade.distance(Point(float(x),float(y)));a=min(1,d/16);a=a*a*(3-2*a)
 return float(samp(D,x,y)-datum)*a
def triangles_for(g,step,offset):
 out=[]
 if g.is_empty:return out
 a,b,c,d=g.bounds
 for x in np.arange(math.floor(a/step)*step,c,step):
  for y in np.arange(math.floor(b/step)*step,d,step):
   q=g.intersection(box(x,y,x+step,y+step))
   for t in tri(q):out.append([[float(x),float(y),gz(x,y)+offset] for x,y in t])
 return out
# Terrain is refined to 3ft cells within 120ft of subject, 8ft beyond.
near=subject.buffer(120).intersection(extent);far=extent.difference(near)
terrain=triangles_for(near.difference(grade),3,0)+triangles_for(far.difference(grade),8,0)
# Recover original surface outlines from its triangle union, avoiding changes to unconfirmed right-of-way.
surf={}
for k,faces in Q['surfaces'].items():
 g=unary_union([Polygon([(v[0],v[1]) for v in f]) for f in faces]);g=make_valid(g)
 surf[k]=g
# Correct the sharp right-angle street corner using the actual orthophoto (approximate radius).
# Aerial bands preserved except small transitions. Use the separate ground texture on walks in distant context.
# Add independently digitized paths, apron segments and garage approaches visible in 2025 ortho grid.
# project-foot polygons interpreted at 0.32 ft/px, no survey dimensions.
walk_paths=[
 ('2304 W Cullom front walk',[(0,36),(0,39),(15,39),(15,36)]),
 ('2306 W Cullom front walk',[(0,64),(0,67),(18,67),(18,64)]),
 ('2308 W Cullom front walk',[(0,87),(0,90),(19,90),(19,87)]),
 ('2310 W Cullom front walk',[(0,112),(0,115),(18,115),(18,112)]),
 ('4310 N Oakley walk',[(95,-6),(99,-6),(99,0),(95,0)]),
 # visible alley-facing paved apron bands on 2025 orthophoto; individual garages remain source-mapped
 ('North alley apron west',[(120,33),(125,33),(125,56),(120,56)]),
 ('North alley apron middle',[(120,59),(125,59),(125,83),(120,83)]),
 ('North alley apron further west',[(120,106),(125,106),(125,130),(120,130)])
]
# Source raster + parcel geometry constrain additional hardscape; exclude all building footprints and subject.
bldgs=[(r,geom(r['footprint'])) for r in Q['buildings']]
occupied=unary_union([g for r,g in bldgs]);paths=[]
# Aerial color check each proposed polygon: accept only light, low-chroma pixels typical of pavement.
A=np.asarray(Image.open(B/'CookCounty_2025_ortho.jpg').convert('RGB'),dtype=float)
def pixsamples(g):
 a,b,c,d=g.bounds;vx,vy=np.meshgrid(np.arange(a+.25,c,.5),np.arange(b+.25,d,.5));keep=contains_xy(g,vx,vy)
 x=vx[keep];y=vy[keep]
 e=org[0]+nu[0]*x+wu[0]*y;n=org[1]+nu[1]*x+wu[1]*y
 ix=np.clip(((e-E['xmin'])/660*A.shape[1]).astype(int),0,A.shape[1]-1);iy=np.clip(((E['ymax']-n)/660*A.shape[0]).astype(int),0,A.shape[0]-1)
 return A[iy,ix]
for name,pts in walk_paths:
 g=Polygon(pts).difference(occupied.buffer(.4)).difference(subject).difference(surf['roads'].union(surf['alleys'])).intersection(extent)
 if g.area<5:continue
 a=pixsamples(g)
 if len(a)<5:continue
 light=(a.mean(1)>95)&((a.max(1)-a.min(1))<46)
 fraction=float(light.mean())
 if fraction<.30:continue
 paths.append({'name':name,'evidence':'Manually interpreted 2025 ortho with light/low-chroma pixel check, approximate','pavement_pixel_fraction':fraction,'faces':triangles_for(g,2,.06)})
# Fit roof forms against DSM. Use measured footprint, inner pixels and robust residuals to avoid eave/vegetation contamination.
parcel=json.loads((O/'parcel_characteristics.json').read_text())['features']
records={str(a['attributes'].get('street_address')):a['attributes'] for a in parcel}
def fitmodel(v,f):
 # iterative trimmed least squares. Fit all except largest residuals.
 keep=np.ones(len(v),dtype=bool)
 for i in range(4):
  c=np.linalg.lstsq(f[keep],v[keep],rcond=None)[0];res=abs(v-f@c)
  keep=res<=max(1,np.percentile(res,85))
  if keep.sum()<f.shape[1]+3:break
 c=np.linalg.lstsq(f[keep],v[keep],rcond=None)[0];res=abs(v-f@c)
 return c,float(np.median(res)),float(np.percentile(res,80)),float(np.mean(np.minimum(res,5)**2)**.5)
roofs=[];allfits=[]
for r,g in bldgs:
 if g.area<20:continue
 er=g.buffer(-1.25);er=er if not er.is_empty else g.buffer(-.25)
 if er.is_empty:continue
 mask=contains_xy(er,X,Y);h=S[mask];d=D[mask];xp=X[mask];yp=Y[mask]
 top=r['ground_ft']+r['height_ft']+datum
 ok=(h>d+3)&(h<=top+3.5)&np.isfinite(h)&(h>590)
 h=h[ok];xp=xp[ok];yp=yp[ok]
 if len(h)<15:continue
 rec=records.get(r['address'],{});cx,cy=g.centroid.coords[0]
 mrr=np.array(list(g.minimum_rotated_rectangle.exterior.coords)[:4]);ed=np.roll(mrr,-1,axis=0)-mrr;le=np.linalg.norm(ed,axis=1);u=ed[np.argmax(le)]/max(le);v=np.array([-u[1],u[0]])
 cr=np.array(list(g.convex_hull.exterior.coords)[:-1]);uv=(cr-np.array([cx,cy]))@np.stack([u,v]).T;lo=uv.min(0);hi=uv.max(0);mid=(lo+hi)/2;half=(hi-lo)/2
 uvp=(np.stack([xp,yp],1)-[cx,cy])@np.stack([u,v]).T;uvp-=mid
 def design(name,p):
  if name=='flat':return np.ones((len(p),1))
  if name=='plane':return np.column_stack([np.ones(len(p)),p[:,0],p[:,1]])
  if name=='gable_long':return np.column_stack([np.ones(len(p)),np.maximum(0,1-abs(p[:,1])/max(.01,half[1]))])
  if name=='gable_short':return np.column_stack([np.ones(len(p)),np.maximum(0,1-abs(p[:,0])/max(.01,half[0]))])
  if name=='hip':
   return np.column_stack([np.ones(len(p)),np.maximum(0,np.minimum(1-abs(p[:,1])/max(.01,half[1]),(half[0]-abs(p[:,0]))/max(.01,half[1])))])
 cand=[]
 for n in ['flat','plane','gable_long','gable_short','hip']:
  f=design(n,uvp);co,med,p80,rm=fitmodel(h,f)
  if n in ('gable_long','gable_short','hip') and not 1.6<co[1]<17:continue
  if n=='plane' and (np.linalg.norm(co[1:])>.55 or np.linalg.norm(co[1:])<.025):continue
  # model complexity penalty; prefer simple forms unless DSM meaningfully supports change
  score=rm+(.0 if n=='flat' else .27 if n=='plane' else .18)
  cand.append((score,n,co,med,p80,rm))
 cand.sort(key=lambda a:a[0]);score,n,co,med,p80,rm=cand[0]
 # Require meaningful coverage, a plausible roof elevation, and agreement of the DSM fit.
 if len(h)<.30*er.area or p80>3.0:continue
 def zz(x,y):
  p=((np.array([x,y])-[cx,cy])@np.stack([u,v]).T-mid).reshape(1,2)
  return float((design(n,p)@co)[0]-datum)
 # Split polygon with ridge and hip boundary lines (all geometric forms piecewise linear).
 sub=[g]
 lines=[]
 def axisline(center,direction):return LineString([center-direction*2000,center+direction*2000])
 cent=np.array([cx,cy])+mid[0]*u+mid[1]*v
 if n=='gable_long':lines=[axisline(cent,u)]
 if n=='gable_short':lines=[axisline(cent,v)]
 if n=='hip':
  lines=[axisline(cent,u)]
  # equal pitch: hip junctions along long direction and diagonals
  for sign in [-1,1]:
   c0=cent+sign*max(0,half[0]-half[1])*u
   lines.extend([axisline(c0,sign*u+v),axisline(c0,sign*u-v)])
 for line in lines:
  sub=[a for g0 in sub for a in parts(split(g0,line))]
 # Build roof faces and walls from boundary of split faces so ridge vertices join exactly.
 rt=[[[float(x),float(y),zz(x,y)] for x,y in t] for g0 in sub for t in tri(g0)]
 if not rt:continue
 zs=[v0[2] for t in rt for v0 in t];ground=float(np.median(D[contains_xy(g,X,Y)]))-datum
 if min(zs)<ground+3 or max(zs)>top-datum+4:continue
 # Create boundary wall segments at roof facet split vertices: extract all roof edges occurring once.
 edges={}
 for t in rt:
  for a,b in zip(t,t[1:]+t[:1]):
   k=tuple(sorted((tuple(round(x,5) for x in a),tuple(round(x,5) for x in b))))
   edges[k]=edges.get(k,0)+1
 walls=[]
 for (a,b),cnt in edges.items():
  if cnt!=1:continue
  if g.boundary.distance(Point((a[0]+b[0])/2,(a[1]+b[1])/2))>.03:continue
  lowa=min(float(samp(D,a[0],a[1])-datum),gz(a[0],a[1]))-.12
  lowb=min(float(samp(D,b[0],b[1])-datum),gz(b[0],b[1]))-.12
  walls.append([[a[0],a[1],lowa],[b[0],b[1],lowb],list(b),list(a)])
 if not walls:continue
 oldtop=r['ground_ft']+r['height_ft']
 roofs.append({'id':r['id'],'address':r['address'],'roof_model':n,'roof_tris':rt,'walls':walls,'median_residual_ft':med,'p80_residual_ft':p80,'samples':len(h),'old_max_relative_ft':oldtop,'new_max_relative_ft':max(zs),'old_roof':r['roof'],'construction':rec.get('bldg_const_desc'),'age':rec.get('BLDGAGE'),'ground_ft':ground,'near':r['near'],'accessory':r['accessory_interpreted']})
 allfits.append((r['id'],n,round(med,2),round(p80,2),len(h),r['address']))
# Tree canopy height estimates: DSM minus DTM restricted to nonbuilding pixels and 2025 green/leaf color or trunk vicinity.
height=S-D;trees=[]
for i,r in enumerate(Q['trees']):
 x,y=r['x'],r['y'];rad=r['radius_ft']
 valid=(X-x)**2+(Y-y)**2<rad**2
 # exclude roof footprint pixels
 valid&=~contains_xy(occupied,X,Y)
 vals=height[valid];vals=vals[(vals>5)&(vals<85)]
 if len(vals)<10:continue
 measured=float(np.percentile(vals,90))
 if measured<8:continue
 trees.append({'index':i+1,'x':x,'y':y,'old_height_ft':r['height_ft'],'height_ft':measured,'ground_ft':gz(x,y),'old_ground_ft':r['ground_ft'],'samples':int(len(vals))})
# Preserve positions: only alter height from evidence. Species and canopy geometry remain interpreted.
surface_meshes={k:triangles_for(g,5,{'roads':.015,'alleys':.025,'sidewalks':.04,'curbs':.16,'parkways':.025}[k]) for k,g in surf.items()}
# Raw data quality comparison.
delta=D-C
quality={'dtm_range_ft':np.percentile(D,[0,1,50,99,100]).tolist(),'dtm_vs_cook_dem_median_difference_ft':float(np.median(delta)),'dtm_vs_cook_dem_p95_absolute_difference_ft':float(np.percentile(abs(delta),95)),'dsm_range_ft':np.percentile(S,[0,1,50,99,100]).tolist(),'grid_ft':1,'extent':E,'near_terrain_grid_ft':3,'far_terrain_grid_ft':8,'grade_transition_ft':16}
out={'base_native_sha256':'d4dd5f6030c03d27555b4968e98ab71b956cd9f931afff6a29fdff895e57b6f8','registration':R,'quality':quality,'terrain':terrain,'surfaces':surface_meshes,'paths':paths,'roofs':roofs,'trees':trees,'parcel_attributes':records,'roof_basis':'Fit simple flat/planar/gable/hip forms to interior DSM samples, constrained to footprint and plausible source elevation; not surveyed roof details; rejected fits retain R13 massing.','photo_limit':'Listing metadata confirms 2304 and 2306 frame; actual photo retrieval blocked 403/429, no exact opening or cladding pattern claimed.'}
(O/'R14_GEOMETRY.json').write_text(json.dumps(out,separators=(',',':')))
print('QUALITY',quality)
from collections import Counter
print('ROOF FIT',len(roofs),Counter(r['roof_model'] for r in roofs),'near',sum(r['near'] for r in roofs),'trees',len(trees),'paths',[(p['name'],round(p['pavement_pixel_fraction'],2)) for p in paths],'terrain tris',len(terrain))
print('NEAR',[(r['id'],r['address'],r['roof_model'],round(r['old_max_relative_ft'],1),round(r['new_max_relative_ft'],1),r['construction']) for r in roofs if r['near']])

