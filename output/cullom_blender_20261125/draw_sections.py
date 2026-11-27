import pathlib,json,math
from PIL import Image,ImageDraw,ImageFont
p=pathlib.Path(__file__).parent;a=json.loads((p/'section_diagnostics.json').read_text(encoding='utf8'))
im=Image.new('RGB',(1200,1060),'white');dr=ImageDraw.Draw(im)
font=ImageFont.truetype('arial.ttf',16);small=ImageFont.truetype('arial.ttf',12)
for i,(k,ss) in enumerate(a['slices'].items()):
 ox=50;oy=40+i*255;scale=16.5
 def xy(pt):return (ox+pt[0]*scale,oy+(33-pt[1])*7)
 # maintain aspect ratio in image by smaller section scale in both axes; grid ticks
 scale=15
 def xy(pt):return (ox+pt[0]*scale,oy+(33-pt[1])*7)
 dr.text((10,oy-22),k,fill='black',font=font)
 for xx in range(0,71,5):
  x,y=xy((xx,0));dr.line([xy((xx,0)),xy((xx,33))],fill='#dddddd');dr.text((x,y+3),str(xx),fill='gray',font=small)
 for yy in range(0,31,5):
  x,y=xy((0,yy));dr.line([xy((0,yy)),xy((70,yy))],fill='#dddddd');dr.text((x-20,y),str(yy),fill='gray',font=small)
 for p1,p2,n,cat in ss:
  if min(p1[0],p2[0])<0 or max(p1[0],p2[0])>70 or min(p1[1],p2[1])<0 or max(p1[1],p2[1])>33:continue
  color='#292929'
  if 'Stairs' in cat:color='#bc6529'
  elif 'Openings' in cat:color='#2466ac'
  elif 'Millwork' in cat:color='#48916c'
  elif 'Plumbing' in cat:color='#974ba8'
  dr.line([xy(p1),xy(p2)],fill=color,width=1)
im.save(p/'section_diagnostics.png')

