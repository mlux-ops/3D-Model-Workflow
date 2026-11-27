import json,pathlib,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
P=pathlib.Path(__file__).resolve().parent;B=P/'delivery_CONTEXT_R01';O=P/'delivery_CONTEXT_R03'
q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());r=q['registration'];e=r['extent_epsg3435'];org=np.array(r['origin']);nu=np.array(r['north_axis']);wu=np.array(r['west_axis']);a=np.array(Image.open(B/'CookCounty_2025_ortho.jpg'))
# image top is project north; left west; local y positive left.
xmin,xmax,ymin,ymax=-100,155,-100,150;scale=4
X,Y=np.meshgrid(np.arange(ymax,ymin,-1/scale),np.arange(xmax,xmin,-1/scale));x=Y;y=X;ge=org[0]+nu[0]*x+wu[0]*y;gn=org[1]+nu[1]*x+wu[1]*y
u=(ge-e['xmin'])*2048/660-.5;v=(e['ymax']-gn)*2048/660-.5
im=Image.fromarray(np.uint8(np.stack([map_coordinates(a[:,:,i],(v,u),order=1,mode='nearest') for i in range(3)],2)))
d=ImageDraw.Draw(im);pix=lambda x,y:((ymax-y)*scale,(xmax-x)*scale)
for x in range(-100,160,10):
 d.line([pix(x,ymin),pix(x,ymax)],fill=(100,150,230),width=1);d.text(pix(x,145),str(x),fill='white',stroke_width=1,stroke_fill='black')
for y in range(-100,160,10):
 d.line([pix(xmin,y),pix(xmax,y)],fill=(100,150,230),width=1);d.text(pix(150,y),str(y),fill='white',stroke_width=1,stroke_fill='black')
for b in q['buildings']:
 for f in b['footprint']:
  pts=[pix(*v) for v in f['outer']];d.line(pts+[pts[0]],fill='orange',width=2)
for f in q['subject_polygon']:
 pts=[pix(*v) for v in f['outer']];d.line(pts+[pts[0]],fill='magenta',width=3)
im.save(O/'R15_local_ortho_grid.jpg',quality=94)

