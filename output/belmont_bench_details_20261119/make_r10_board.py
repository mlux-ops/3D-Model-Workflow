from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
p=Path(__file__).resolve().parent
W,H=2160,1380;im=Image.new('RGB',(W,H),'#f9f8f4');d=ImageDraw.Draw(im)
ink='#192a2b';mut='#536361';teal='#1f6559';line='#c8ceca';base='#f9f8f4'
fonts=Path('C:/Windows/Fonts')
def tx(x,y,t,sz=28,b=False,cl=ink,reg=None):
 f=ImageFont.truetype(str(fonts/(reg or ('segoeuib.ttf' if b else 'segoeui.ttf'))),sz)
 d.text((x,y),t,fill=cl,font=f,anchor='lt')
def l(a,b,col=line,w=2):d.line([a,b],fill=col,width=w)
tx(82,52,'SHB STUDIO   /   651 W BELMONT   /   PENTHOUSE PRIMARY BATH',24,True,teal)
tx(82,111,'What changes with a two-tile bench?',63,True)
tx(83,202,'Same camera and scale. Both seats are 17″ deep, 18″ high at the front, and 1½″ clear of the finished wall.',28,False,mut)
l((82,270),(2078,270))
for i,(x,key,label,title,desc) in enumerate([(82,'54','A   /   CURRENT REVIEW SET','54″ finished width','Three cap pieces  ·  two joints  ·  two side-by-side places at 27″ each.'),(1100,'48','B   /   LOWER-TRIM OPTION','48⅛″ example width','Two cap pieces  ·  one joint  ·  approximately 24″ of width per person.')]):
 tx(x,310,label,24,True,teal);tx(x,355,title,48,True)
 pic=Image.open(p/f'R10_render_{key}.png').convert('RGB');pic.thumbnail((978,482),Image.Resampling.LANCZOS);im.paste(pic,(x,438))
 tx(x,944,desc,24,False,ink)
l((82,1008),(2078,1008));l((1070,1056),(1070,1270))
tx(83,1045,'Keep the tile width, not the full square.',33,True)
tx(84,1102,'Two nominal 24″ tiles still need depth cuts to make a 17″ seat.',25)
tx(84,1147,'The exposed edges are mitered; the inside recess stays square-butted.',25)
tx(84,1192,'Compared with 54″, the example gives up 5⅞″ of seating width.',25)
tx(1100,1045,'Set the finished width from the actual lot.',33,True)
tx(1101,1103,'2 × usable tile width after edge prep + approved joint',27,True,teal)
tx(1101,1152,'Example: 24″ + ⅛″ + 24″ = 48⅛″. Measure the long points after',25)
tx(1101,1192,'squaring and mitering; do not deduct the saw kerf twice.',25)
l((82,1295),(2078,1295));tx(82,1323,'BLENDER DESIGN STUDY  /  ILLUSTRATIVE FINISH  /  NOT FOR FABRICATION OR CONSTRUCTION',20,True,mut)
tx(1803,1323,'R10   /   19 NOV 2026',20,True,mut)
im.save(p/'651_Belmont_Two_Tile_Bench_Comparison_R10.png',optimize=True)
im.thumbnail((1440,920),Image.Resampling.LANCZOS);im.save(p/'R10_comparison_preview.png')
