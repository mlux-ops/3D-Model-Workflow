from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import random,math
p=Path(__file__).resolve().parent; random.seed(621)
N=1536; im=Image.new('RGB',(N,N),(205,199,185));dr=ImageDraw.Draw(im)
colors=[(237,232,213),(229,222,202),(215,199,176),(176,153,127),(160,150,141),(187,177,157),(199,187,169),(230,228,219),(232,224,203),(142,139,130),(195,181,155),(204,194,178),(175,170,159),(229,226,214),(242,240,224),(126,118,102)]
for count,lo,hi in [(15000,.3,2.4),(3300,2.1,7.2),(760,5,13),(115,9,19)]:
 for i in range(count):
  x,y=random.uniform(0,N),random.uniform(0,N);r=random.uniform(lo,hi); a=random.uniform(0,6.28);na=random.randrange(4,8);ay=random.uniform(.4,1.0)
  col=random.choice(colors);angles=sorted([random.uniform(0,6.28) for _ in range(na)])
  pts=[]
  for g in angles:
   s=random.uniform(.75,1.15);dx=r*math.cos(g)*s;dy=r*math.sin(g)*s*ay
   pts.append((x+dx*math.cos(a)-dy*math.sin(a),y+dx*math.sin(a)+dy*math.cos(a)))
  for xx in ([-N,0,N] if x<22 or x>N-22 else [0]):
   for yy in ([-N,0,N] if y<22 or y>N-22 else [0]):dr.polygon([(v+xx,w+yy) for v,w in pts],fill=col)
im.save(p/'R10_illustrative_terrazzo.png')
