"""Build two North Bath4 R07 evidence boards from immutable original room images.

The diagrams depict intended wall allocation and conditional setout, never an
installed or native-rendered after view. Only R07_N4_* outputs are written.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from hashlib import sha256
import json

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[2]
BASE=REPO/"wieland_bathroom_continuation_20261122/native/delivery/review/renders/North"
NORTH=REPO/"wieland1529_tile_refinement_20261122/agents/north_compact/references"
SOURCES={
 "wet":(BASE/"North-Bath-4-shower.jpg","c25c2f47afca022b00e3dd2e5352376c76a4a83680bc42a821ef3026dd2c40fe"),
 "dry":(BASE/"North-Bath-4-overview.jpg","25381030f022c3df5a75e5643f7275047fb9e73cdfd370f52a23a1855bcbd131"),
 "clay":(NORTH/"cortar_clay_800.jpg",None),
 "bone":(NORTH/"cortar_bone_800.jpg",None),
}
OUT1=HERE/"R07_N4_BOARD_01_FIXTURE_PLANE_AND_PALE_RETURN.png"
OUT2=HERE/"R07_N4_BOARD_02_STEP_PAINT_AND_DRY_RELATION.png"
INK="#262d2d"; MUTED="#626c6a"; LINE="#c7c8c2"; BG="#f5f4ef"
CLAY="#a59886"; BONE="#e4e0d5"; WHITE="#fffefa"; STEEL="#72808a"
W,H=2400,1470

def digest(path):
 h=sha256()
 with path.open("rb") as f:
  for part in iter(lambda:f.read(1024*1024),b""):h.update(part)
 return h.hexdigest()

def font(sz,bold=False):
 choices=["C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
 for p in choices:
  if Path(p).is_file():return ImageFont.truetype(p,sz)
 return ImageFont.load_default()

def txt(d,x,y,s,sz=22,bold=False,color=INK,width=0):
 ft=font(sz,bold)
 for para in s.split("\n"):
  parts=para.split();line=""
  for part in parts:
   test=(line+" "+part).strip()
   if width and line and d.textbbox((0,0),test,font=ft)[2]>width:
    d.text((int(x),int(y)),line,font=ft,fill=color);y+=int(sz*1.37);line=part
   else:line=test
  if line:d.text((int(x),int(y)),line,font=ft,fill=color);y+=int(sz*1.37)
 return y

def base(title,subtitle,num):
 im=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(im)
 d.rectangle((0,0,W,13),fill=INK)
 txt(d,53,33,"1529 N WIELAND  /  NORTH BATH4  /  R07",23,True,MUTED)
 txt(d,53,75,title,46,True)
 txt(d,53,148,subtitle,22,False,MUTED)
 d.line((54,211,2347,211),fill=LINE,width=3)
 d.line((54,1389,2347,1389),fill=LINE,width=2)
 txt(d,55,1406,"UNCHANGED R01 RENDER + AUTHENTIC SUPPLIER COLOR REFERENCE + MEASURED SCHEMATIC | NO AFTER RENDER / NO PASS",19,True,MUTED)
 txt(d,2217,1404,f"{num:02d}/02",22,True)
 return im,d

def box(d,x,y,w,h,title):
 d.rounded_rectangle((x,y,x+w,y+h),radius=14,fill=WHITE,outline=LINE,width=2)
 txt(d,x+19,y+15,title,25,True)
 d.line((x+18,y+63,x+w-18,y+63),fill=LINE,width=2)

def add_photo(im,p,x,y,w,h):
 original=Image.open(p).convert("RGB")
 scaled=ImageOps.contain(original,(w,h),Image.Resampling.LANCZOS)
 xx=x+(w-scaled.width)//2;yy=y+(h-scaled.height)//2
 im.paste(scaled,(xx,yy))
 ImageDraw.Draw(im).rectangle((xx,yy,xx+scaled.width,yy+scaled.height),outline=LINE,width=2)

def callout(d,x,y,num,body,width):
 d.ellipse((x,y,x+34,y+34),fill=STEEL)
 txt(d,x+10,y+3,str(num),21,True,WHITE)
 txt(d,x+48,y-5,body,21,False,MUTED,width-48)

def plan(d,x,y,unit=1.0):
 # Plan relationships are indicative; the numerical spans are from r04a native
 # source and not an accepted finish mask or precise corner fabrication plan.
 q=lambda u:u*unit
 x0,y0=x,y
 a_w=q(150);rear=q(275);opp=q(150);opening=q(210)
 d.rectangle((x0+q(18),y0,x0+q(18)+rear,y0+q(28)),fill=BONE,outline=INK,width=2)
 d.rectangle((x0,y0+q(25),x0+q(24),y0+q(25)+q(250)),fill=CLAY,outline=INK,width=2)
 d.rectangle((x0+q(18)+rear,y0+q(25),x0+q(18)+rear+q(24),y0+q(25)+q(250)),fill=BONE,outline=INK,width=2)
 d.line((x0+q(24),y0+q(25)+q(250),x0+q(18)+rear,y0+q(25)+q(250)),fill="#aaaaa5",width=2)
 # stepped recess marker on back wall, existing 25.4mm step
 d.line((x0+q(18),y0+q(20),x0+q(18)+q(18),y0+q(20)),fill=INK,width=5)
 txt(d,x0-q(23),y0+q(290),"A  CLAY / FITTINGS",19,True)
 txt(d,x0+q(125),y0-q(41),"B  BONE / STEP",19,True)
 txt(d,x0+q(18)+rear+q(9),y0+q(290),"C  BONE",19,True)
 txt(d,x0+q(55),y0+q(325),"OPEN TO UNCHANGED PALE DRY ZONE",18,False,MUTED)

def elevation(d,x,y,scale=.38,material=CLAY):
 # Existing fitting wall room-local width at step: upper 958.850mm, lower984.250mm.
 w_u=958.850*scale; w_l=984.250*scale; ht=2300*scale; sy=y+ht*.48
 d.rectangle((x,y,x+w_u,sy),fill=material,outline=INK,width=2)
 d.rectangle((x,sy,x+w_l,y+ht),fill=material,outline=INK,width=2)
 d.rectangle((x,y-56,x+w_u,y-7),fill="#f2f1ed",outline=LINE,width=2)
 mx=x+w_u*.5
 # The original 598 mm body centered on original head-arm axis, no imaginary move
 for xx in (mx-299*scale,mx+299*scale):
  d.line((xx,y,xx,y+ht),fill="#7e796f",width=2)
 d.line((x,sy,x+w_l,sy),fill="#bbb3a5",width=2)
 d.ellipse((mx-24,y+110,mx+24,y+158),fill=WHITE,outline=INK,width=2)
 d.ellipse((mx-25,y+ht*.73,mx+25,y+ht*.73+50),fill=WHITE,outline=INK,width=2)
 d.line((mx,y+ht*.73+50,mx,y+ht-49),fill=WHITE,width=8)
 txt(d,x+2,y+ht+27,"984.25 mm lower / 958.85 mm upper",19,True)
 txt(d,x+2,y-89,"UPPER PAINT RETAINED",19,True,MUTED)

def board1():
 im,d=base("One Clay service wall. Two Bone wet returns.",
           "R07-N4: existing Cortar colors / flat Soft 598 x 1198 x 9 mm | one architectural corner transition",1)
 box(d,48,240,710,1106,"01  ACTUAL ORIGINAL WET ROOM")
 box(d,781,240,795,1106,"02  A / B / C ORIGINAL-PLANE LOGIC")
 box(d,1599,240,753,1106,"03  VERIFIED ELM COLOR REFERENCES")
 add_photo(im,SOURCES["wet"][0],72,333,661,493)
 txt(d,74,842,"Original charcoal grid; white fixtures and real step.",20,True)
 callout(d,75,906,1,"R07 retains original rainhead, rail, handshower and mounting. Only original existing tile faces are studied.",648)
 callout(d,75,1080,2,"The visible original angled/stepped condition remains. No new cap, niche, pan, tub or dry tile.",648)
 plan(d,892,375,1.33)
 txt(d,826,889,"Schematic A-B-C plan: color changes at genuine inside corners, never as decorative stripes.",22,True,width=701)
 txt(d,827,1001,"A = fixture service face / CLAY",22,True)
 txt(d,827,1045,"B = stepped connecting back wet liner / BONE",22,True)
 txt(d,827,1089,"C = opposite wet face / BONE",22,True)
 txt(d,827,1161,"Shared original IFC faces: room-only isolation HOLD.",21,True,MUTED,width=710)
 add_photo(im,SOURCES["clay"][0],1623,340,330,323)
 add_photo(im,SOURCES["bone"][0],1975,340,336,323)
 txt(d,1635,678,"CLAY / square swatch",20,True)
 txt(d,1981,678,"BONE / square swatch",20,True)
 txt(d,1624,763,"ELM Cortar Soft flat porcelain",23,True)
 txt(d,1624,810,"Real selected format: 598 x 1198 x 9mm",21)
 txt(d,1624,863,"Exact 598x1198 factory faces: 0 each",21,True)
 txt(d,1624,910,"Both images are genuine linked 60x60 color references, NOT full selected-size faces or a render asset.",21,False,MUTED,width=680)
 txt(d,1624,1080,"No new SKU | order codes and lot HOLD",21,True)
 txt(d,1624,1132,"Wet-area category ≠ installed membrane, mount, corner or sloped pan approval.",21,False,MUTED,width=680)
 im.save(OUT1,optimize=True)

def board2():
 im,d=base("The real step and unfinished dry-room threshold",
           "One restrained edge hierarchy, R04 598mm centered-body control, and hard original-face installation holds",2)
 box(d,48,240,715,1106,"01  ORIGINAL DRY ROOM / NO REPAIR")
 box(d,786,240,770,1106,"02  ORIGINAL WET + COURSE TRIAL")
 box(d,1579,240,773,1106,"03  ACTUAL GEOMETRY / FINISHED FACE")
 add_photo(im,SOURCES["dry"][0],71,338,663,487)
 txt(d,72,842,"Source: WC, Bone level floor, original unfinished cabinet.",21,True,width=649)
 callout(d,73,908,1,"Basin/tub selection and bathing/pan program remain unresolved. Bone wet returns do not make the dry room complete.",659)
 callout(d,73,1084,2,"Only the genuine wet faces change color. Dry walls, floor, painted upper band and cabinet block remain.",659)
 add_photo(im,SOURCES["wet"][0],810,340,717,410)
 elevation(d,938,807,.17)
 txt(d,816,1250,"598mm body over head-arm axis; 2mm provisional joints.",20,True,width=698)
 txt(d,816,1301,"Both step and terminal cuts require original mask.",20,False,MUTED,width=695)
 # measured geometry table, written as source-derived numeric data
 labels=[
  ("Step in back liner","25.400 mm; Z +0.101600 m"),
  ("Lower wet mouth-to-step","984.250 mm"),
  ("Upper wet mouth-to-step","958.850 mm"),
  ("Cross-connect run A-to-C","1098.551 mm"),
  ("Head + outlet mount offset","0 to 0.013 mm"),
  ("Opposite escutcheon offset","approx. 0.420 mm"),
  ("Joint sketch / wet corner","2mm field; separate flexible joint"),
  ("Tile + mortar behind F","NO EVIDENCED OVERLAY ALLOWANCE")
 ]
 yy=343
 for i,(a,b) in enumerate(labels):
  d.line((1608,yy-11,2315,yy-11),fill=LINE,width=2)
  txt(d,1610,yy,a,20,True)
  txt(d,1610,yy+35,b,20,False,MUTED,width=680)
  yy+=111
 txt(d,1609,1231,"B shared back-wall host: whole-material substitution STOP.",20,True,width=693)
 im.save(OUT2,optimize=True)

def main():
 for name,(path,want) in SOURCES.items():
  if not path.is_file():raise FileNotFoundError(str(path))
  if want and digest(path)!=want:raise ValueError("r01 immutable original source SHA mismatch: "+name)
 board1();board2()
 receipt={
  "concept":"North Bath4 R07 Clay Soft service-plane + Bone Soft stepped back/opposite source wet fields",
  "type":"original r01 room photographs + original ELM square source color references + author diagrams",
  "unmodifiedNorthR01ModelSHA256":"76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d",
  "sources":{k:{"file":p.name,"sha256":digest(p),"dimensions":list(Image.open(p).size)} for k,(p,_) in SOURCES.items()},
  "boards":{p.name:{"sha256":digest(p),"bytes":p.stat().st_size,"dimensions":list(Image.open(p).size)} for p in (OUT1,OUT2)},
  "holds":["ZERO genuine verified full 598x1198 printed face assets each","B shared wet host and room-only polygon/occlusion mask unverified","all wet/contact/substrate/mount/adhesive sections","bathing basin/tub and floor/pan program"],
  "noNewNativeModelSave":True,"selfGate2Pass":False,"selfGate3Pass":False
 }
 (HERE/"R07_N4_SOURCE_AND_BOARD_RECEIPT.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
 for name,r in receipt["boards"].items():print(name,r["bytes"],r["sha256"])

if __name__=="__main__":main()
