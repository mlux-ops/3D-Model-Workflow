import pathlib,json,hashlib,math
import numpy as np
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,maximum_filter,distance_transform_edt
from shapely.geometry import Polygon,MultiPolygon,box,Point,LineString
from shapely.ops import unary_union,transform,split
from shapely import constrained_delaunay_triangles,make_valid
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_CONTEXT_R01'; B=P/'delivery_R12'
def rd(n):return json.loads((O/n).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
N=json.loads((B/'R12_refinement_receipt.json').read_text())
assert sha(B/N['file'])==N['sha256']
s=rd('subject_parcel.json')['features'][0];r=np.array(s['geometry']['rings'][0]);origin=r[0];north=r[3]-r[0];north/=np.linalg.norm(north);west=np.array([-north[1],north[0]])
def xy(v):
 v=np.asarray(v)-origin;return [float(v@north),float(v@west)]
def sp(x,y):return origin+north*x+west*y
def pparts(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g] if g.area>.02 else []
 if hasattr(g,'geoms'):return [p for q in g.geoms for p in pparts(q)]
 return []
def poly(f):
 rings=[Polygon([xy(v) for v in r]) for r in f['geometry']['rings'] if len(r)>=4]
 # ArcGIS may contain multiple exteriors and holes. symmetric difference respects nested rings.
 g=Polygon()
 for q in rings:g=g.symmetric_difference(make_valid(q))
 return make_valid(g)
ex=rd('ortho_receipt.json')['extent']; extent=Polygon([xy(v) for v in [(ex['xmin'],ex['ymin']),(ex['xmax'],ex['ymin']),(ex['xmax'],ex['ymax']),(ex['xmin'],ex['ymax'])]])
subject=poly(s); sources=rd('buildings_2022.json')['features']; parcels=rd('parcels.json')['features']
def pixels(p):
 v=sp(*p);return [(v[0]-ex['xmin'])/(ex['xmax']-ex['xmin'])*2048,(ex['ymax']-v[1])/(ex['ymax']-ex['ymin'])*2048]
im=Image.open(O/'CookCounty_2025_ortho.jpg').convert('RGB');assert im.size==(2048,2048)
arr=np.array(im)
allb=[(f,poly(f)) for f in sources]
# Ground elevations are LiDAR-derived building-ground samples, not a surveyed DTM.
datum=594.944
samples=np.array([[g.centroid.x,g.centroid.y,float(f['attributes']['Ground_Z'])-datum] for f,g in allb if f['attributes'].get('Ground_Z') is not None and not g.is_empty and abs(float(f['attributes']['Ground_Z'])-datum)<12])
tree=cKDTree(samples[:,:2])
def z(x,y):
 d,ix=tree.query([x,y],k=8);wt=1/np.maximum(d,5)**2; zz=float(np.dot(wt,samples[ix,2])/sum(wt))
 # Blend to the established grade datum around the subject; no surveyed level claim.
 return zz*min(1,subject.distance(Point(x,y))/24)
def triangles(g):
 out=[]
 for q in pparts(g):
  for t in constrained_delaunay_triangles(q).geoms:
   if t.area>.001:out.append([list(v) for v in list(t.exterior.coords)[:3]])
 return out
def roofcolor(g):
 p=g.buffer(-1)
 if p.is_empty:p=g
 mask=Image.new('1',im.size); d=ImageDraw.Draw(mask)
 for q in pparts(p):
  d.polygon([tuple(pixels(v)) for v in q.exterior.coords],fill=1)
  for h in q.interiors:d.polygon([tuple(pixels(v)) for v in h.coords],fill=0)
 c=arr[np.asarray(mask)]
 if len(c)==0:return [0.29,0.29,0.28]
 med=np.median(c,axis=0)/255
 return [float(v) for v in np.clip(med,.12,.86)]
def records(g):return [{'outer':list(q.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in q.interiors],'tris':triangles(q)} for q in pparts(g)]
# Aerial-interpreted street and alley bands in project feet, approximate curb lines.
# Full image is the precise EPSG3435 square; street polygons clipped to image extent.
a,b,c,d=extent.bounds
def X(lo,hi,y0=b,y1=d):return box(lo,y0,hi,y1)
def Y(lo,hi,x0=a,x1=c):return box(x0,lo,x1,hi)
roads=unary_union([X(-47,-16),Y(-47,-16),Y(271,301)]).intersection(extent)
alleys=unary_union([X(125,141),X(-204,-188),Y(126,142,141,c),Y(126,142,a,-204),Y(-205,-189,141,c),Y(-205,-189,a,-204)]).intersection(extent).difference(roads)
# Sidewalks on either side of the mapped streets, cut at roadway crossings.
walks=unary_union([X(-11,-6),X(-60,-55),Y(-11,-6),Y(-58,-53),Y(260,265),Y(307,312)]).intersection(extent).difference(roads.union(alleys))
# Curb strips from approximate digitized street edge, no ADA/civil certification.
curbs=roads.buffer(.55,join_style=2).difference(roads).intersection(extent).difference(alleys)
parkways=unary_union([X(-16,-11),X(-55,-47),Y(-16,-11),Y(-53,-47),Y(265,271),Y(301,307)]).intersection(extent).difference(roads.union(alleys).union(walks).union(curbs))
# Ground texture keeps actual 2025 aerial coverage. Mask the historical subject parcel/roof pixels to neutral grass, not old buildings.
mask=Image.new('L',im.size); dr=ImageDraw.Draw(mask)
for q in pparts(subject.buffer(1.0)):
 dr.polygon([tuple(pixels(v)) for v in q.exterior.coords],fill=255)
# mask both exact historical footprints including eaves
for f,g in allb:
 if f['attributes']['OBJECTID'] in (567200,567517):
  for q in pparts(g.buffer(.75)):dr.polygon([tuple(pixels(v)) for v in q.exterior.coords],fill=255)
im.paste((102,113,75),(0,0,2048,2048),mask);im.save(O/'CookCounty_2025_context_underlay.jpg',quality=94)
# Preserve subject architectural grade mesh; terrain hole follows its exact bounding rectangle.
grade=box(5,-4.5833333333,70.8333333333,36.25)
# Grid terrain cells, clipped at exact GIS square and existing grade. Faces may be triangles near edges.
terrain=[]
for x in np.arange(math.floor(a/10)*10,c,10):
 for y in np.arange(math.floor(b/10)*10,d,10):
  g=box(x,y,x+10,y+10).intersection(extent).difference(grade)
  for t in triangles(g):terrain.append([[xx,yy,z(xx,yy)] for xx,yy in t])
# Shape-preserving subdivided surface polygons over interpolation grid.
def surf(g,offset):
 out=[]
 for x in np.arange(math.floor(g.bounds[0]/10)*10,g.bounds[2],10):
  for y in np.arange(math.floor(g.bounds[1]/10)*10,g.bounds[3],10):
   for t in triangles(g.intersection(box(x,y,x+10,y+10))):
    out.append([[xx,yy,z(xx,yy)+offset] for xx,yy in t])
 return out
# Source footprints remain full within the coverage, clipped only at boundary. Exclude historical subject IDs.
roofmap={567374:'gable',567543:'gable',567389:'gable',567263:'gable',566782:'hip',566337:'gable',567166:'flat',569016:'flat',569077:'gable',568998:'gable',569019:'flat',569024:'gable',569089:'gable'}
# Determine associated parcel by largest intersection, and classify small secondary structures as likely accessory.
pp=[(f,poly(f)) for f in parcels];bl=[]
for f,g in allb:
 ident=f['attributes']['OBJECTID'];at=f['attributes']
 if ident in (567200,567517):continue
 for j,q in enumerate(pparts(g.intersection(extent))):
  if q.area<3:continue
  cent=q.centroid; near=cent.distance(subject)<155; h=float(at.get('Height') or 0)
  if not 3<h<100: h=12 if q.area<700 else 25;hs='fallback nominal, missing/invalid source height'
  else:hs='GIS LiDAR Height'
  closest=max(pp,key=lambda p:p[1].intersection(q).area)
  address=closest[0]['attributes'].get('street_address') or 'unaddressed'; accessory=q.area<850 and h<19
  roof=roofmap.get(ident,'flat')
  # Most distant footprints deliberately remain generalized flat massing; selected near roofs are visual interpretations only.
  if accessory and near and ident in (566776,566787,566799,566758):roof='gable'
  col=roofcolor(q)
  mrr=q.minimum_rotated_rectangle; corners=np.array(list(mrr.exterior.coords)[:4]);edges=np.roll(corners,-1,axis=0)-corners; length=np.linalg.norm(edges,axis=1);u=edges[np.argmax(length)]/max(length);v=np.array([-u[1],u[0]])
  cc=np.array(cent.coords[0]);coords=np.array(list(q.exterior.coords)[:-1]);vv=(coords-cc)@v;uu=(coords-cc)@u
  roofrise=min(7,max(2,float(vv.max()-vv.min())*.23),h*.26) if roof!='flat' else 0
  ground=float(at['Ground_Z'])-datum if at.get('Ground_Z') is not None and abs(float(at['Ground_Z'])-datum)<12 else z(cent.x,cent.y)
  # Roof triangulation split at ridge for gable; hip uses apex/roof edge fan if convex, gable for nonconvex.
  base=ground+h-roofrise; apex=ground+h
  rt=[]
  if roof=='gable':
   mid=(float(vv.max())+float(vv.min()))/2; ridge=cc+v*mid; line=LineString([ridge-u*1000,ridge+u*1000])
   try:parts=pparts(split(q,line))
   except:parts=[q]
   half=(float(vv.max()-vv.min())/2)
   def rz(x,y):return base+roofrise*max(0,1-abs((np.array([x,y])-cc)@v-mid)/half)
   for g2 in parts:
    for t in triangles(g2):rt.append([[x,y,rz(x,y)] for x,y in t])
   def wallz(x,y):return rz(x,y)
  elif roof=='hip' and q.equals(q.convex_hull):
   for a1,b1 in zip(list(q.exterior.coords)[:-1],list(q.exterior.coords)[1:]):
    rt.append([[*a1,base],[*b1,base],[cent.x,cent.y,apex]])
   def wallz(x,y):return base
  else:
   roof='flat';roofrise=0;base=apex
   for t in triangles(q):rt.append([[x,y,apex] for x,y in t])
   def wallz(x,y):return apex
  walls=[]
  for ring in [q.exterior,*q.interiors]:
   vtx=list(ring.coords)
   for a1,b1 in zip(vtx[:-1],vtx[1:]):
    # Split wall edges at gable ridge intersections so the ends close to the roof.
    pts=[a1,b1]
    if roof=='gable':
     da=float((np.array(a1)-cc)@v-mid);db=float((np.array(b1)-cc)@v-mid)
     if da*db<0:
      f0=da/(da-db);pts=[a1,tuple(np.array(a1)+(np.array(b1)-a1)*f0),b1]
    for p0,p1 in zip(pts[:-1],pts[1:]):
     if math.dist(p0,p1)>.01:
      low=min(ground-.3,z(*p0)-.1,z(*p1)-.1)
      walls.append([[*p0,low],[*p1,low],[*p1,wallz(*p1)],[*p0,wallz(*p0)]])
  bl.append({'id':ident,'part':j,'address':address,'near':near,'accessory_interpreted':accessory,'ground_ft':ground,'height_ft':h,'height_basis':hs,'roof':roof,'roof_color_srgb':col,'footprint_area_sqft':q.area,'subject_overlap_sqft':q.intersection(subject).area,'footprint':records(q),'walls':walls,'roof_tris':rt})
# Vegetation: hand-observed large visible canopies from the gridded ortho; positions approximate and species/height interpreted.
manual=[(15,-13,12),(38,-12,13),(62,-15,15),(86,-16,14),(104,-12,14),(163,-12,12),(210,-13,14),(258,-12,14),(292,-12,16),(335,-14,14),(366,-13,15),(-13,41,12),(-10,90,11),(-12,155,10),(-12,226,12),(-11,275,14),(-58,12,12),(-57,69,10),(-58,129,12),(-57,211,13),(-57,262,14),(-60,-38,13),(-12,-70,12),(-13,-101,12),(-12,-150,15),(-12,-216,13),(-11,-270,15),(53,-55,16),(82,-55,14),(111,-57,14),(151,-55,14),(220,-55,13),(287,-55,13),(-110,-14,14),(-149,-14,15),(-170,-56,13),(-211,-14,14),(-250,-55,12),(160,263,12),(228,266,15),(305,263,14),(-90,263,13),(-145,263,16),(-230,263,12)]
# Keep only centers actually vegetated in imagery and not in buildings/roads/sidewalks. If a candidate lands in a shadow or nonvegetated pixel,
# find strongest nearby green canopy pixel with local vegetation density, keeping displacement <= 8ft.
blocked=unary_union([q for f,q in allb if f['attributes']['OBJECTID'] not in (567200,567517)]).union(roads).union(alleys).union(walks).union(subject)
rgb=arr.astype(float);green=(rgb[:,:,1]>rgb[:,:,0]*1.035)&(rgb[:,:,1]>rgb[:,:,2]*1.075)&(rgb[:,:,1]>55)
density=gaussian_filter(green.astype(float),sigma=5)
trees=[]
for x,y,r0 in manual:
 best=None
 for dx in range(-8,9,2):
  for dy in range(-8,9,2):
   xx,yy=x+dx,y+dy;px,py=pixels((xx,yy));i,j=int(px),int(py)
   if 5<i<2043 and 5<j<2043 and extent.covers(Point(xx,yy)) and blocked.distance(Point(xx,yy))>1.5:
    score=float(density[j,i])-.007*math.hypot(dx,dy)
    if best is None or score>best[0]:best=(score,xx,yy)
 if best is None or best[0]<.15:continue
 _,xx,yy=best
 if any(math.hypot(t['x']-xx,t['y']-yy)<10 for t in trees):continue
 trees.append({'x':xx,'y':yy,'radius_ft':r0,'height_ft':r0*2.1+5,'ground_ft':z(xx,yy),'basis':'visually selected canopy; center adjusted to nearby green pixel; radius/height approximate'})
# Add additional distant green connected peaks, but do not assert each as a verified tree.
maskb=Image.new('1',im.size);db=ImageDraw.Draw(maskb)
for q in pparts(blocked.buffer(2)):
 db.polygon([tuple(pixels(v)) for v in q.exterior.coords],fill=1)
 for h in q.interiors:db.polygon([tuple(pixels(v)) for v in h.coords],fill=0)
valid=(density>.58)&(~np.asarray(maskb));dist=distance_transform_edt(valid);peaks=(dist==maximum_filter(dist,size=45))&(dist>12)
ys,xs=np.where(peaks)
for j,i in sorted(zip(ys,xs),key=lambda ij:dist[ij],reverse=True):
 e=ex['xmin']+i/2048*(ex['xmax']-ex['xmin']);n=ex['ymax']-j/2048*(ex['ymax']-ex['ymin']);x,y=xy([e,n])
 if subject.distance(Point(x,y))<28 or any(math.hypot(t['x']-x,t['y']-y)<24 for t in trees):continue
 radius=float(np.clip(dist[j,i]*660/2048*1.3,7,15))
 trees.append({'x':x,'y':y,'radius_ft':radius,'height_ft':radius*2.1+5,'ground_ft':z(x,y),'basis':'aerial green-canopy candidate; approximate, not tree inventory'})
 if len(trees)>=65:break
# Parcel wire boundaries hidden by default. Only subject line is additionally visible in a diagnostic if requested.
parcel_records=[{'pin':f['attributes']['PIN14'],'address':f['attributes'].get('street_address'),'rings':[[list(v) for v in q.exterior.coords] for q in pparts(g.intersection(extent))]} for f,g in pp]
result={'source_R12_sha256':N['sha256'],'registration':{'epsg':3435,'units':'US survey feet GIS; project model feet converted to SI','origin':origin.tolist(),'north_axis':north.tolist(),'west_axis':west.tolist(),'subject_corners_project_ft':[xy(v) for v in r],'extent_epsg3435':ex,'extent_project_ft':list(extent.exterior.coords),'grade_datum_source_ft':datum,'grade_method':'IDW 8 nearby LiDAR Ground_Z samples; blended to project datum within 24ft of parcel; not survey DTM'},'source_sha256':{n:sha(O/n) for n in ['subject_parcel.json','parcels.json','buildings_2022.json','CookCounty_2025_ortho.jpg','ortho_receipt.json','CookCounty_2025_context_underlay.jpg']},'excluded_ids':[567200,567517],'historical_subject_footprint_removed_from_texture':True,'buildings':bl,'parcels':parcel_records,'terrain':terrain,'surfaces':{'roads':surf(roads,.02),'alleys':surf(alleys,.05),'sidewalks':surf(walks,.30),'curbs':surf(curbs,.37),'parkways':surf(parkways,.18)},'trees':trees,'subject_polygon':records(subject),'source_road_note':'Approximate manual interpretation of orthophoto curb/sidewalk/alley alignments; no survey-grade claim. Aerial texture remains exact georegistered except subject masking. No pavement/drainage/ADA engineering.'}
(O/'CONTEXT_GEOMETRY_R01.json').write_text(json.dumps(result,separators=(',',':')))
print('prepared',len(bl),'building parts',len({b['id'] for b in bl}),'unique',len(parcel_records),'parcels',len(terrain),'terrain tris',len(trees),'vegetation candidates','ground range',samples[:,2].min(),samples[:,2].max())
print('neighbor boundary crossing',[(q['id'],q['address'],q['subject_overlap_sqft']) for q in bl if q['subject_overlap_sqft']>.1])
print('roads', {k:len(v) for k,v in result['surfaces'].items()})

