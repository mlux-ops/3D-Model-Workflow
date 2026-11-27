import pathlib,json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from shapely.geometry import Polygon,Point
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_CONTEXT_R01'
def read(n):return json.loads((O/n).read_text())
r=np.array(read('subject_parcel.json')['features'][0]['geometry']['rings'][0]);origin=r[0];north=(r[3]-r[0]);north/=np.linalg.norm(north);west=np.array([-north[1],north[0]])
def xy(v): return [float(np.dot(np.array(v)-origin,north)),float(np.dot(np.array(v)-origin,west))]
def geo(x,y):return origin+north*x+west*y
ex=read('ortho_receipt.json')['extent']; im=Image.open(O/'CookCounty_2025_ortho.jpg').convert('RGB')
def pix(v):return ((v[0]-ex['xmin'])/(ex['xmax']-ex['xmin'])*im.width,(ex['ymax']-v[1])/(ex['ymax']-ex['ymin'])*im.height)
draw=ImageDraw.Draw(im); font=ImageFont.truetype('arial.ttf',17); sm=ImageFont.truetype('arial.ttf',12)
for f in read('buildings_2022.json')['features']:
 ring=f['geometry']['rings'][0];poly=Polygon(ring); cent=poly.centroid; x,y=xy(cent.coords[0]); pts=[pix(v) for v in ring];draw.line(pts,fill='#ffa34c',width=2)
 if -150<x<245 and -160<y<230:
  a=f['attributes'];px,py=pix(cent.coords[0]);draw.text((px,py),str(a['OBJECTID'])[-4:],font=sm,fill='white',stroke_width=2,stroke_fill='black',anchor='mm')
for x in range(-300,401,20):
 draw.line([pix(geo(x,-350)),pix(geo(x,400))],fill='#58b5ef',width=1)
for y in range(-350,401,20):
 draw.line([pix(geo(-350,y)),pix(geo(400,y))],fill='#58b5ef',width=1)
for x in range(-300,401,40):
 for y in range(-350,401,40):
  px,py=pix(geo(x,y))
  if 0<px<2048 and 0<py<2048:draw.text((px,py),f'{x},{y}',font=sm,fill='#ffffff',stroke_width=1,stroke_fill='black')
draw.line([pix(v) for v in r],fill='yellow',width=4)
im.save(O/'context_reference_grid.jpg',quality=92)
print('origin north west',origin.tolist(),north.tolist(),west.tolist())
print('subject local', [xy(v) for v in r])
print('nearby')
for f in read('buildings_2022.json')['features']:
 p=Polygon(f['geometry']['rings'][0]);x,y=xy(p.centroid.coords[0]);a=f['attributes']
 if -120<x<180 and -100<y<130: print(a['OBJECTID'],round(x,1),round(y,1),round(a['Height'],1),round(a['Area_SQFT']),round(a['Ground_Z'],2))

