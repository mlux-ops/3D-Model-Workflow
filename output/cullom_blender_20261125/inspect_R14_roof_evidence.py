import json,pathlib,numpy as np
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Polygon
from shapely import contains_xy
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';O=P/'delivery_CONTEXT_R02'
Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());R=Q['registration'];E=R['extent_epsg3435'];org=np.array(R['origin']);nu=np.array(R['north_axis']);wu=np.array(R['west_axis']);datum=R['grade_datum_source_ft']
D=np.asarray(Image.open(O/'DTM2022.tif'),dtype=float);S=np.asarray(Image.open(O/'DSM2022.tif'),dtype=float);A=Image.open(B/'CookCounty_2025_ortho.jpg').convert('RGB').resize((660,660))
yy,xx=np.indices(D.shape);east=E['xmin']+xx+.5;north=E['ymax']-yy-.5;X=(east-org[0])*nu[0]+(north-org[1])*nu[1];Y=(east-org[0])*wu[0]+(north-org[1])*wu[1]
def pix(v):
 g=org+nu*v[0]+wu*v[1];return (float(g[0]-E['xmin']),float(E['ymax']-g[1]))
a=Image.fromarray(np.uint8(np.clip((S-D)/40,0,1)*255)).convert('RGB')
# Elevation color gradient to aid roof interpretation.
h=np.clip((S-D)/40,0,1);rgb=np.stack([np.clip(2*h-.4,0,1),np.clip(1.5-abs(h-.5)*2,0,1),np.clip(1.2-1.7*h,0,1)],2);a=Image.fromarray(np.uint8(rgb*255))
bld=[r for r in Q['buildings'] if r['near']]
for im in [A,a]:
 draw=ImageDraw.Draw(im)
 for r in bld:
  for p in r['footprint']:
   pts=[pix(v) for v in p['outer']];draw.line(pts+[pts[0]],fill='#ffdd77',width=1)
   center=Polygon(p['outer']).centroid;draw.text(pix((center.x,center.y)),str(r['id'])[-3:],fill='white',stroke_width=1,stroke_fill='black')
 # subject outline
 for p in Q['subject_polygon']:
  pts=[pix(v) for v in p['outer']];draw.line(pts+[pts[0]],fill='magenta',width=2)
cx,cy=pix((45,16));bounds=(int(cx-133),int(cy-146),int(cx+133),int(cy+146));out=Image.new('RGB',(1064,584));out.paste(A.crop(bounds).resize((532,584)),(0,0));out.paste(a.crop(bounds).resize((532,584)),(532,0));out.save(O/'R14_roof_reference_review.jpg',quality=93)
for r in bld:
 if r['id'] not in (567374,567543,566782,567389,567263,569016):continue
 g=Polygon(r['footprint'][0]['outer'],r['footprint'][0]['holes']);mask=contains_xy(g.buffer(-1),X,Y);h=S[mask]-datum
 print(r['id'],r['address'],'relative elevations',np.round(np.percentile(h,[0,10,25,50,75,90,95,99,100]),2).tolist())

