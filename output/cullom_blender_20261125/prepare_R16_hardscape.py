import json,pathlib,math
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from shapely.geometry import Polygon,LineString,box
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles,make_valid
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R04';B=P/'delivery_CONTEXT_R01';C=P/'delivery_CONTEXT_R02'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());R=Q['registration'];E=R['extent_epsg3435'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);datum=R['grade_datum_source_ft']
M=json.loads((O/'R16_municipal_local.json').read_text())
D=np.asarray(Image.open(C/'DTM2022.tif'),float);yy,xx=np.indices(D.shape);east=E['xmin']+xx+.5;north=E['ymax']-yy-.5;X=(east-org[0])*nu[0]+(north-org[1])*nu[1];Y=(east-org[0])*wu[0]+(north-org[1])*wu[1]
def samp(x,y):
 p=org+nu*x+wu*y;i=E['ymax']-p[1]-.5;j=p[0]-E['xmin']-.5
 return float(map_coordinates(D,[[i],[j]],order=1,mode='nearest')[0]-datum)
def parts(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g] if g.area>.05 else []
 if hasattr(g,'geoms'):return [p for h in g.geoms for p in parts(h)]
 return []
def tris(g,step=3):
 out=[];a,b,c,d=g.bounds
 if not all(math.isfinite(v) for v in (a,b,c,d)):return out
 for x in np.arange(math.floor(a/step)*step,c,step):
  for y in np.arange(math.floor(b/step)*step,d,step):
   q=g.intersection(box(x,y,x+step,y+step))
   for p in parts(q):
    for t in constrained_delaunay_triangles(p).geoms:
     if t.area>.01:
      z=[]
      for x0,y0 in list(t.exterior.coords)[:3]:
       # preserve exact existing building/site grade near the subject; smooth DTM transition
       dist=Polygon(Q['subject_polygon'][0]['outer']).distance(__import__('shapely').geometry.Point(x0,y0))
       a0=min(1,dist/16);a0=a0*a0*(3-2*a0);z0=samp(x0,y0)*a0
       z.append([float(x0),float(y0),z0])
      out.append(z)
 return out
ext=Polygon(R['extent_project_ft']);focus=Polygon(Q['subject_polygon'][0]['outer']).buffer(190)
walks=[]
for f in M['sidewalks']:
 g=Polygon(f['outer'],f['holes']);g=make_valid(g).intersection(ext).intersection(focus)
 if g.area<2:continue
 walks.extend(tris(g,3))
curbs=[]
for f in M['curbs']:
 coords=[v for v in f['line'] if len(v)>=2 and all(math.isfinite(float(a)) for a in v[:2])]
 if len(coords)<2:continue
 line=LineString(coords).intersection(ext)
 for seg in ([line] if line.geom_type=='LineString' else getattr(line,'geoms',[])):
  if seg.length<5:continue
  # Narrow curb cap on the mapped curb line, 0.36 ft visualization width.
  g=seg.buffer(.18,cap_style=2,join_style=2).intersection(focus)
  curbs.extend(tris(g,2))
# Keep curb strip geometry separate and raised slightly above the mapped ground.
for f in curbs:
 for v in f:v[2]+=.16
result={'registration':R,'sidewalk_faces':walks,'curb_faces':curbs,'sidewalk_source':'City of Chicago Sidewalks 77cn-6x4c; Dec 2011 draft, original shapefile NAD83 Illinois East US survey feet; transformed to local EPSG:3435. Compared to 2025 ortho. Existing mapped sidewalk polygons are preserved where supported; not construction survey.','curb_source':'City of Chicago Boundaries - Curb Lines 5gv8-ktcg; 2011 curb face line; 0.36ft visual cap width and 0.16ft raised visualization, not surveyed curb section.','extent':'190ft around project','walk_count':len(M['sidewalks']),'curb_count':len(M['curbs'])}
(O/'R16_HARDSCAPE_GEOMETRY.json').write_text(json.dumps(result,separators=(',',':')))
print('R16 mesh faces',len(walks),len(curbs),'areas',sum(np.linalg.norm(np.cross(np.array(f[1])-f[0],np.array(f[2])-f[0]))/2 for f in walks),sum(np.linalg.norm(np.cross(np.array(f[1])-f[0],np.array(f[2])-f[0]))/2 for f in curbs),flush=True)

