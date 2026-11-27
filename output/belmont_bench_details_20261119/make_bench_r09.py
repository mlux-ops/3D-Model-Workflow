from pathlib import Path
import math, random
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, black,white,HexColor
import pymupdf as f
p=Path(__file__).parent
W,D,H,P=54,17,18,7.5
PW,PD=52.5,15.5
L=.75; R=.75; F=.75; G=1.5; S=D/48
Z=18/25.4; B=.125; C=.5; T=2.125; V=1.875 # rough setout allowances; actual stone and board thicknesses unchanged
FW=PW-2*V; FD=PD-2*V; station=[0,9.5,19,28.25,37.75,47.25]; assert station[-1]+1.5==FW
c=canvas.Canvas(str(p/'R09_vector_views.pdf'),pagesize=(2592,1728))
ink=HexColor('#161616'); mid=HexColor('#6a6a6a'); red=HexColor('#cd1b24'); g=HexColor('#d5d5d5'); light=HexColor('#efefef');wood=HexColor('#fafafa')
def text(x,y,t,sz=17,col=ink,b=False,align='left'):
 c.setFillColor(col);c.setFont('Helvetica-Bold' if b else 'Helvetica',sz);{'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,t)
def lines(x,y,arr,sz=16,pitch=22,**kw):
 for i,t in enumerate(arr):text(x,y-i*pitch,t,sz,**kw)
def ln(a,b,w=.8,col=ink,dash=None):
 c.setLineWidth(w);c.setStrokeColor(col);c.setDash(dash or []);c.line(*a,*b);c.setDash([])
def poly(q,w=1.3,fill=None,col=ink):
 c.setStrokeColor(col);c.setLineWidth(w);v=c.beginPath();v.moveTo(*q[0])
 for t in q[1:]:v.lineTo(*t)
 v.close();c.setFillColor(fill or white);c.drawPath(v,fill=int(fill!=None))
def rect(x,y,w,h,lw=1.3,fill=None,col=ink):
 poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],lw,fill,col)
def circ(x,y,r,w=.8,fill=white):
 c.setStrokeColor(ink);c.setFillColor(fill);c.setLineWidth(w);c.circle(x,y,r,fill=1)
def tit(x,y,n,t,scale):
 circ(x+15,y,15);text(x+15,y-6,str(n),17,align='center');text(x+39,y+4,t,23);ln((x+32,y),(x+max(520,c.stringWidth(t,'Helvetica',23)+55),y),.7,mid);text(x+40,y-20,scale,13)
def head(t):
 text(220,1586,t,29,b=True);text(220,1554,'651 W BELMONT AVE   /   PENTHOUSE PRIMARY BATH   /   REVIEW DRAFT R09',15)
 text(2255,1586,'NOT FOR CONSTRUCTION',19,b=True,align='right');ln((220,1532),(2260,1532),1)
def notes(x,y,head,arr,w=670):
 text(x,y,head,18,b=True);ln((x,y-8),(x+w,y-8),.65,mid);lines(x,y-36,arr,16,23)
def foot(left,right):
 ln((220,201),(2260,201),.65,mid);text(220,173,left,13,mid);text(2260,173,right,13,mid,align='right')
def dh(x,X,real,y,t,col=ink):
 for a in [x,X]:
  ln((a,real),(a,y+6 if y>real else y-6),.45,col);ln((a-4,y-4),(a+4,y+4),1.25,col)
 ln((x-6,y),(X+6,y),.6,col);text((x+X)/2,y+7,t,15,col,align='center')
def dv(y,Y,real,x,t,col=ink):
 for a in [y,Y]:
  ln((real,a),(x+5 if x>real else x-5,a),.45,col);ln((x-4,a-4),(x+4,a+4),1.25,col)
 ln((x,y-5),(x,Y+5),.6,col);c.saveState();c.translate(x-6,(Y+y)/2);c.rotate(90);text(0,0,t,15,col,align='center');c.restoreState()
def leader(point,elbow,tip,t,arr=None):
 ln(point,elbow,.65);ln(elbow,tip,.65);c.setFillColor(ink);c.circle(*point,1.7,stroke=0,fill=1)
 if tip[0]>=elbow[0]: tx=tip[0]+5;al='left'
 else:tx=tip[0]-5;al='right'
 lines(tx,tip[1]-4,[t]+(arr or []),14,18,align=al)
def arrow(a,b,col=ink):
 ln(a,b,1.2,col);dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy);u,v=dx/l,dy/l
 for i in [-1,1]:ln(b,(b[0]-12*u+i*5*v,b[1]-12*v-i*5*u),1.2,col)
def fillpattern(polypts,mode='stone',step=18):
 xs,ys=zip(*polypts);l,r,b,t=min(xs),max(xs),min(ys),max(ys);c.saveState();q=c.beginPath();q.moveTo(*polypts[0])
 for a in polypts[1:]:q.lineTo(*a)
 q.close();c.clipPath(q,stroke=0);rng=random.Random(3201)
 if mode=='stone':
  for _ in range(int((r-l)*(t-b)/(step**2))):
   x=rng.uniform(l,r);y=rng.uniform(b,t);k=rng.uniform(.8,2.4);poly([(x,y),(x+1.5*k,y+.6*k),(x+.3*k,y+1.1*k)],.25,g,mid)
 else:
  for i in range(int((r-l+t-b)/step)+2):
   x=l-(t-b)+i*step;ln((x,b),(x+t-b,t),.45,g)
 c.restoreState()
def finish(q,texture=True):
 poly(q,1.65,white)
 if texture:fillpattern(q,'stone',17)
 poly(q,1.65)
def body(q):poly(q,1.4,wood)
def xcut(x,y,w,h):
 rect(x,y,w,h,1.4,wood);ln((x,y),(x+w,y+h),.65,mid);ln((x+w,y),(x,y+h),.65,mid)
def iso(x,y,k):
 def ps(a,b,h):return x+k*(a+.57*b),y+k*(h+.38*b-.12*a)
 def face(lst,fill):poly([ps(*v) for v in lst],1.25,fill)
 def box(a,b,h,w,d,z,shade=False):
  face([(a+w,b,h),(a+w,b+d,h),(a+w,b+d,h+z),(a+w,b,h+z)],HexColor('#e3e3e3'))
  face([(a,b,h),(a+w,b,h),(a+w,b,h+z),(a,b,h+z)],HexColor('#f2f2f2') if shade else white)
  face([(a,b,h+z),(a+w,b,h+z),(a+w,b+d,h+z),(a,b+d,h+z)],white)
 return ps,face,box
def tag(x,y,n,sh):
 circ(x,y,21);ln((x-20,y),(x+20,y),.55);text(x,y+3,n,13,align='center');text(x,y-13,sh,9,align='center')
def dat(x,y,w):
 ln((x,y),(x+w,y),.8,mid);text(x+w-2,y-20,'LOCAL FINISHED SHOWER FLOOR',13,mid,align='right')
def hdash(x,y,w,h):
 for a,b in [((x,y),(x+w,y)),((x+w,y),(x+w,y+h)),((x+w,y+h),(x,y+h)),((x,y+h),(x,y))]:ln(a,b,.8,mid,[8,4])
# FINISHED SETOUT
head('SHOWER BENCH  /  FINISHED SETOUT')
x,y,k=290,1028,18
rect(x,y,W*k,D*k,2.2)
for st in [18,36]: ln((x+st*k,y),(x+st*k,y+D*k),.7,mid)
hdash(x+L*k,y+F*k,PW*k,PD*k)
ln((x-15,y+(D+G)*k),(x+W*k+15,y+(D+G)*k),1.3,mid)
dh(x,x+W*k,y+(D+G)*k,1440,'4\'-6"   FINISHED')
dv(y,y+D*k,x,x-44,'1\'-5"   FINISHED')
for a in [x+188,x+748]:arrow((a,y+222),(a,y+90))
text(x+W*k/2,y+150,'1/4" PER FT TO FRONT',16,align='center');text(x+W*k/2,y+118,'PLINTH BELOW: 52 1/2" x 15 1/2"',14,mid,align='center')
text(x+W*k/2,y-27,'FRONT / LOW EDGE',15,align='center')
leader((x+760,y+(D+G)*k),(x+790,1394),(x+812,1394),'FINISHED WALL')
# short section indications bracket, no axis through notes
lineX=x+W*k*.68
for yy,sg in [(y, -1),(y+D*k,1)]:
 ln((lineX,yy),(lineX,yy+sg*29),.65);ln((lineX,yy+sg*28),(lineX+24,yy+sg*28),1.4)
tag(lineX+45,y-28,'4','BD1.0')
tit(230,910,1,'FINISHED PLAN','3" = 1\'-0"  |  DASHED LINE: PLINTH BELOW')
px,py,box=iso(1410,1070,12.9)
box(L,F,0,PW,PD,P,True)
pt=lambda a,b,h:px(a,b,h)
faces=[([(0,0,P),(W,0,P),(W,0,H),(0,0,H)],HexColor('#efefef')), ([(W,0,P),(W,D,P),(W,D,H+S),(W,0,H)],HexColor('#e4e4e4')), ([(0,0,H),(W,0,H),(W,D,H+S),(0,D,H+S)],white)]
for vs,cl in faces:
 q=[pt(*v) for v in vs];poly(q,1.7,cl);fillpattern(q,step=20)
for st in [18,36]:
 ln(pt(st,0,H),pt(st,D,H+S),.9,mid);ln(pt(st,0,P),pt(st,0,H),.9,mid);ln(pt(st,F,0),pt(st,F,P),.9,mid)
leader(pt(W*.59,F,3.7),(1985,957),(2010,957),'RECESSED PLINTH')
tit(1375,910,2,'FINISHED BENCH','AXONOMETRIC  |  NOT TO SCALE')
# Front and side are plotted on common datum
x,y,k=290,432,18
finish([(x+L*k,y),(x+(W-R)*k,y),(x+(W-R)*k,y+P*k),(x+L*k,y+P*k)])
finish([(x,y+P*k),(x+W*k,y+P*k),(x+W*k,y+H*k),(x,y+H*k)])
for st in [18,36]:
 ln((x+st*k,y+P*k),(x+st*k,y+H*k),.8,mid);ln((x+st*k,y),(x+st*k,y+P*k),.8,mid)
dat(x-14,y,W*k+32)
dv(y,y+H*k,x,x-45,'1\'-6" FRONT')
dv(y,y+P*k,x+W*k,x+W*k+48,'7 1/2" PLINTH')
tit(230,345,3,'FRONT ELEVATION','3" = 1\'-0"  |  OUTSIDE MITERS: BD1.3  |  TILE SETOUT: BD1.4')
x,y,k=1510,432,18
finish([(x+F*k,y),(x+(D-F)*k,y),(x+(D-F)*k,y+P*k),(x+F*k,y+P*k)])
finish([(x,y+P*k),(x+D*k,y+P*k),(x+D*k,y+H*k),(x,y+(H+S)*k)])
ln((x-G*k,y),(x-G*k,y+410),1.15,mid)
dat(x-22,y,425)
leader((x+.4,y+(H+S)*k),(x+100,822),(x+135,822),'REAR: ABOUT 18 3/8"')
leader((x+D*k,y+H*k),(x+366,805),(x+397,805),'FRONT: 18"')
dh(x-G*k,x,y+325,808,'');leader((x-G*k/2,808),(x-40,836),(x-54,836),'1 1/2" CLR.')
text(x+390,680,'1 1/2" CLEAR TO FINISHED WALL',15,b=True)
lines(x+390,655,['MOUNT INDEPENDENTLY OF WALL.', 'VERIFY ACCESS AND DRAINAGE.'],14,18)
tit(1375,345,4,'TRANSVERSE FINISH PROFILE','3" = 1\'-0"  |  FRONT TO RIGHT')
lines(230,274,['Bench is independent of the wall. Set the 18" front edge from the local finished floor, not the structural subfloor.', 'Keep model width centerline; allow about 5/16" more at each end and 5/8" more at front. Maintain 3/4" plinth recess on all four sides.'],16,23)
foot('FIT CHECK: NO OVERLAP WITH 19 NEARBY MODELED WALL BOUNDS  |  FIELD-CHECK GLASS, DRAIN, FIXTURES AND OPERATING CLEARANCES','DIMENSIONS IN BLACK: FINISHED FACES  |  PRINT 36 x 24 AT 100%')
c.showPage()
# FRAMING STUDY
head('SHOWER BENCH  /  FREESTANDING WOOD FRAME')
x,y,k=325,1040,18
hdash(x-(L+V)*k,y-(F+V)*k,W*k,D*k)
for yy in [y,y+(FD-1.5)*k]:rect(x,yy,FW*k,1.5*k,1.6,wood)
for i in range(6):
 xx=x+station[i]*k;rect(xx,y+1.5*k,1.5*k,(FD-3)*k,1.35,wood)
 for yy in [y,y+(FD-3.5)*k]:hdash(xx,yy,1.5*k,3.5*k)
dh(x,x+FW*k,y+FD*k,1442,'48 3/4"   O/S FRAME*',red)
for a,b in zip(station,station[1:]): dh(x+(.75+a)*k,x+(.75+b)*k,y+FD*k,1362,'9 1/2"' if b-a==9.5 else '9 1/4"',red)
text(x+FW*k/2,1311,'MEMBER CENTERLINES',13,red,align='center')
dv(y,y+FD*k,x,x-79,'11 3/4" O/S*',red)
text(x+FW*k/2,956,'DASHED OUTLINE: 54" x 17" FINISHED CAP ABOVE',14,align='center')
tit(230,890,1,'TOP FRAME PLAN','3" = 1\'-0"  |  F1: TWO RIMS AND SIX TRANSVERSE MEMBERS')
# Axonometry: back row before front; candidate 2x4 frame has aligned posts at six stations
ps,face,box=iso(1410,1060,12.4)
upper=14.65 # not a setout height; diagram only
for b in [FD-3.5,0]:
 box(0,b,0,FW,3.5,1.5)
 for i in range(5,-1,-1):box(station[i],b,1.5,1.5,3.5,upper-3.5-1.5)
for b in [FD-1.5]:box(0,b,upper-3.5,FW,1.5,3.5)
for i in range(5,-1,-1):box(station[i],1.5,upper-3.5,1.5,FD-3,3.5)
box(0,0,upper-3.5,FW,1.5,3.5)
leader(ps(FW-1,FD/2,upper),(2070,1315),(2090,1315),'F1 / TOP FRAME')
leader(ps(FW,1,6),(2130,1165),(2155,1165),'F2 / POST')
leader(ps(FW,1,1),(2130,1005),(2155,1005),'F3 / BASE')
tit(1375,890,2,'BARE FRAMING','AXONOMETRIC  |  SHEATHING AND DECK OMITTED')
# Front longitudinal
x,y,k=322,472,18
sf=50;top=(H-T)*k
rect(x,y-sf,FW*k,1.5*k,1.65,wood)
for i in range(6):rect(x+station[i]*k,y-sf+1.5*k,1.5*k,top-3.5*k+sf-1.5*k,1.45,wood)
rect(x,y+top-3.5*k,FW*k,3.5*k,1.65,wood)
rect(x-L*k,y+top,(FW+L+R)*k,.75*k,1.2,light)
ln((x-40,y),(x+FW*k+45,y),.6,mid,[12,4]);ln((x-40,y-sf),(x+FW*k+45,y-sf),1.7)
text(x+FW*k*.50,y+9,'LOCAL FINISHED FLOOR',13,mid,align='center')
text(x+FW*k*.50,y-sf-22,'STRUCTURAL BEARING LEVEL: FIELD VERIFY',13,align='center')
tit(230,327,3,'FRONT FRAMING ELEVATION','3" = 1\'-0" HORIZONTAL  |  STRUCTURAL BEARING DATUM SCHEMATIC')
# transverse framing mate
x,y,k=1510,472,18;sf=50;top=(H-T)*k
for b in [FD-3.5,0]:
 rect(x+b*k,y-sf,3.5*k,1.5*k,1.65,wood)
 rect(x+b*k,y-sf+1.5*k,3.5*k,top-3.5*k+sf-1.5*k,1.6,wood)
for b in [0,FD-1.5]:xcut(x+b*k,y+top-3.5*k,1.5*k,3.5*k)
rect(x+1.5*k,y+top-3.5*k,(FD-3)*k,3.5*k,1.6,wood)
# full bearing top pitched blocking under sloped deck: exaggerated here, engineering hold
poly([(x-F*k,y+top),(x+(FD+F)*k,y+top),(x+(FD+F)*k,y+top+2),(x-F*k,y+top+2+S*k)],1,light)
poly([(x-F*k,y+top+2+S*k),(x+(FD+F)*k,y+top+2),(x+(FD+F)*k,y+top+2+.75*k),(x-F*k,y+top+2+S*k+.75*k)],1.2,white)
ln((x-48,y-sf),(x+FD*k+48,y-sf),1.6);ln((x-48,y),(x+FD*k+48,y),.65,mid,[8,4])
leader((x+130,y+top+10),(1840,829),(1870,829),'SLOPED, CONTINUOUS DECK', ['FORM FALL IN STRUCTURAL SUPPORT.'])
leader((x+FD*k-12,y+top-20),(1840,737),(1870,737),'RIM / TRANSVERSE MEMBER', ['BEARING AND CONNECTION BY ENGINEER.'])
leader((x+FD*k-20,y+72),(1840,580),(1870,580),'POST DIRECTLY OVER BASE PLATE')
leader((x+FD*k-10,y-sf+8),(1840,457),(1870,457),'BASE ON VERIFIED BLOCKING', ['ANCHOR DETAIL NOT ESTABLISHED.'])
tit(1375,327,4,'TRANSVERSE FRAME AT POST','3" = 1\'-0" HORIZONTAL  |  BASE DATUM SCHEMATIC')
lines(230,267,['*Trial frame: 52 1/2" x 15 1/2" plinth less 1 7/8" each face. Verify finished sample before cutting frame.', 'F1, F2 and F3: nominal 2x4 candidates only. Brace with supported side/end sheathing; verify grade, fasteners and edge bearing.'],15,22)
lines(1375,267,['Allow 2 1/8" from finish to top of support: 15 7/8" at the front finish line, projected.', 'Adjust frame to measured assembly and surveyed subfloor. Keep finished sizes and slope fixed.'],15,22)
foot('ENGINEER: TWO-PERSON EDGE & LATERAL LOADS, DEFLECTION, OVERTURNING, ANCHORS AND TRUSS LOAD PATH','RED DIMENSIONS: PROPOSED FRAMING ONLY  |  NOT A CUT LIST')
c.showPage()
# ENLARGED JUNCTIONS
head('SHOWER BENCH  /  FINISH AND WATERPROOFING')
# Transverse assembly -- local y = inches above finish, b = distance back -> front
x,y,k=365,566,32
def pt(b,h):return (x+b*k,y+h*k)
def qp(arr):return [pt(*a) for a in arr]
def cc(arr,w=1.0,col=ink,ds=None):
 for a,b in zip(arr,arr[1:]):ln(pt(*a),pt(*b),w,col,ds)
def material(arr,mode):
 q=qp(arr);poly(q,1.2,white);fillpattern(q,mode,14 if mode=='stone' else 9);poly(q,1.2)
def ht(b):return H+(D-b)/48
# top layers, cut edges turn down at side face; core proposal diagram
def cap(a,b,down,thick,mode=None):
 q=[(a,ht(a)-down),(b,ht(b)-down),(b,ht(b)-down-thick),(a,ht(a)-down-thick)]
 if mode:material(q,mode)
 else:poly(qp(q),.85,white)
material([(0,ht(0)),(D,ht(D)),(D-Z,ht(D-Z)-Z),(Z,ht(Z)-Z)],'stone');cap(Z,D-Z,Z,B);cap(Z+B,D-Z-B,Z+B,C,'board');cap(V,D-V,Z+B+C,.75,'ply')
# finish facade in schematic side cuts
for side in [0,1]:
 at=lambda dep:dep if side==0 else D-dep
 for inn,out,mode in [(0,Z,'stone'),(Z,Z+B,None),(Z+B,Z+B+C,'board'),(Z+B+C,V,'ply')]:
  # closed L section upper to lower face; return depth too close to tile thickness to detail edge cut
  q=[(at(inn),ht(at(inn))-Z),(at(out),ht(at(out))-Z),(at(out),P+out),(at(F+out),P+out),(at(F+out),0),(at(F+inn),0),(at(F+inn),P+inn),(at(inn),P+inn)]
  if mode=='stone': q[0]=(at(inn),ht(at(inn))); q[1]=(at(out),ht(at(out))-Z)
  if mode:material(q,mode)
  else:poly(qp(q),.65,white)
  if mode=='stone':
   cc([(at(0),P),(at(Z),P+Z)],1.0);cc([(at(F),P),(at(F+Z),P)],1.0)
 # concept membrane wraps backer contour, then pan
 a=Z+B
 cc([(at(a),ht(at(a))-a),(at(a),P+a),(at(F+a),P+a),(at(F+a),-.25),(at(-G if side==0 else -1.4),-.25)],2.5,ink,[9,3])
cc([(Z+B,ht(Z+B)-Z-B),(D-Z-B,ht(D-Z-B)-Z-B)],2.5,ink,[9,3])
# top frame sits in plinth core with nominal furring above step
a=F+V;b=D-F-V;hh=H-T-.12
for start in [a,b-3.5]:
 xcut(*pt(start,-1.1),3.5*k,1.5*k)
 rect(*pt(start,.4),3.5*k,(hh-3.5-.4)*k,1.3,wood)
for start in [a,b-1.5]:xcut(*pt(start,hh-3.5),1.5*k,3.5*k)
rect(*pt(a+1.5,hh-3.5),(b-a-3)*k,3.5*k,1.3,wood)
for start in [V,b]:
 rect(*pt(start,P+V),F*k,(hh-P-V)*k,1.15,wood)
poly(qp([(V,hh),(D-V,hh),(D-V,ht(D-V)-T),(V,ht(V)-T)]),.8,light)
# adjacent wall with thin vertical section, unlike R05 gap shown true
rect(*pt(-G-.42,-.55),.42*k,24*k,1.4,light);cc([(-G,23.45),(-G,-.55)],1.3)
cc([(-1.6,0),(F,0)],.7,mid);cc([(D-F,0),(D+2.9,0)],.7,mid)
cc([(-1.6,-1.1),(D+2.9,-1.1)],1.0,mid)
# Short callout groups to avoid R05 fan of nine leaders
leader(pt(4.2,ht(4.2)-.3),(558,1260),(590,1260),'18 mm TERRAZZO FINISH')
leader(pt(10,ht(10)-Z-B),(753,1222),(780,1222),'BONDED MEMBRANE')
leader(pt(15.2,ht(15.2)-1.08),(920,1180),(949,1180),'1/2" BACKER')
leader(pt(12.3,ht(12.3)-1.8),(945,1095),(970,1095),'3/4" DECK')
leader(pt(D-.5,P+.4),(945,864),(965,864),'RECESS: SEE 3')
leader(pt(D-F-Z-B,.4),(940,632),(966,632),'BASE: SEE 4')
leader(pt(-G/2,17),(312,1288),(293,1288),'SEE 2')
text(300,1356,'REAR',14,b=True);text(906,1356,'FRONT',14,b=True)
arrow((504,1338),(825,1331));text(662,1353,'FALL TO FRONT',14,align='center')
tit(230,435,1,'TRANSVERSE ASSEMBLY SECTION','5 1/3" = 1\'-0"  |  ASSEMBLY SHOWN BEFORE PRODUCT APPROVAL; BASE DATUM SCHEMATIC')
lines(230,368,['Proposed stack, not an approved assembly: 18 mm terrazzo, 1/8" mortar allowance, membrane and 1/2" cement backer.', 'Provide structural plywood: 3/4" at deck, 1/2" at faces; board alone does not brace the frame.', 'Hold 1 7/8" nominal at faces and 2 1/8" at deck. Verify actual built sample, including membrane and bond coats.'],15,23)
# Three isolated typical details at right -- local short direct leaders; sheet status as hold
def detail(x,y,num,title_,sub):tit(x,y,num,title_,sub)
# 2 rear slot sections parallel. x=1390..1635, typical 28 pt/in but cut for clarity
sx,sy=1440,1275
rect(sx,sy-84,19,164,1.2,light);rect(sx+55,sy-84,25,125,1.25,light);rect(sx+55,sy+41,155,14,1.3,white)
ln((sx+67,sy-84),(sx+67,sy+37),2.2,ink,[7,3]);ln((sx+67,sy+37),(sx+204,sy+33),2.2,ink,[7,3])
ln((sx+19,sy-80),(sx+47,sy-80),1.2);dh(sx+19,sx+55,sy+60,sy+104,'1 1/2" CLR.')
leader((sx+39,sy+8),(sx+106,sy-52),(sx+141,sy-52),'REAR SLOT')
lines(1740,1402,['REAR ACCESS / HOLD', 'Set bench rear finish 1 1/2" clear of wall finish.', 'Do not use wall as support. Demonstrate access', 'for sealing the back and tying into the pan.', 'Confirm drainage, test sequence and cleaning', 'before concealment. No wall ledger.'],16,23)
detail(1375,1130,2,'REAR WALL AT BENCH','SCHEMATIC ENLARGEMENT  |  CLEAR FINISHED FACE TO FINISHED FACE')
# 3 recess corner detail
sx,sy=1450,916
q=[(sx,sy-66),(sx+38,sy-66),(sx+38,sy+16),(sx+75,sy+16),(sx+75,sy+98),(sx+36,sy+98),(sx+36,sy+56),(sx,sy+56)]
poly(q,1.5,white);fillpattern(q);ln((sx+75,sy+16),(sx+36,sy+56),1.1);ln((sx+38,sy+16),(sx,sy+16),1.1);ln((sx-7,sy-66),(sx-7,sy+63),2.1,ink,[6,3]);ln((sx-7,sy+63),(sx+29,sy+63),2.1,ink,[6,3]);ln((sx+29,sy+63),(sx+29,sy+98),2.1,ink,[6,3])
dh(sx+38,sx+75,sy+16,sy-23,'');leader((sx+56,sy-23),(sx+97,sy-4),(sx+125,sy-4),'3/4"')
lines(1740,1025,['PLINTH RETURN / HOLD', '3/4" return is only about 1 mm deeper than', 'the proposed 18 mm terrazzo finish.', 'Miter outer fascia to return. At plinth, use a', 'square butt joint; conceal both cut edges.', 'See 3/BD1.3 for enlarged joint and shop hold.'],16,23)
detail(1375,748,3,'3/4" RECESS AT ALL EDGES','SCHEMATIC ENLARGEMENT  |  MITER JOINTS SHOWN ON BD1.3')
# 4 base junction
sx,sy=1450,582;rect(sx,sy-19,106,88,1.2,wood);rect(sx,sy-45,106,26,1.65,wood);rect(sx+106,sy-20,15,89,1.1,light);rect(sx+132,sy+1,18,68,1.3,white)
ln((sx-17,sy-46),(sx+223,sy-46),1.7);ln((sx+150,sy),(sx+222,sy-3),1.1)
ln((sx+123,sy+69),(sx+123,sy-13),2.2,ink,[6,3]);ln((sx+123,sy-13),(sx+220,sy-17),2.2,ink,[6,3])
lines(1740,649,['PAN-TO-BENCH TRANSITION / HOLD', 'Establish structural blocking and anchorage', 'before pan work. Do not pierce the finished', 'membrane. Obtain the system-specific corner,', 'seam and test details, including steam use if', 'applicable. Do not conceal before inspection.'],16,23)
detail(1375,435,4,'BASE AT SHOWER PAN','SCHEMATIC ENLARGEMENT  |  NO ANCHOR TYPE OR SPACING AUTHORIZED')
notes(1375,353,'RELEASE CHECK',['Confirm installed finish weight, approved wet/steam assembly and terrazzo edge treatment.', 'S1-2: verify blocking and load transfer with truss shops. Demonstrate rear seal and drainage access.'],830)
foot('HEAVY DASH = PROPOSED MEMBRANE PATH  |  DESIGN REFERENCES: PH ID3.0, S1-2 & S3-0 (GRAPHIC PRECEDENT ONLY)','REVIEW ONLY  |  NO MODEL CHANGE, FABRICATION OR INSTALLATION RELEASE')
# MITER EDGE STUDY - geometry generated from physical 18 mm slab and 3/4 in step, in local inches.
c.showPage()
head('SHOWER BENCH  /  TERRAZZO MITER DETAILS')
def plane(ox,oy,scale):
 def pos(a,b):return ox+a*scale,oy+b*scale
 def surf(q,stone=True):
  a=[pos(*v) for v in q];poly(a,1.85,white if stone else light)
  fillpattern(a,'stone' if stone else 'ply',19 if stone else 13);poly(a,1.4)
 def path2(q,w=1.1,dash=None,col=ink):
  for a,b in zip(q,q[1:]):ln(pos(*a),pos(*b),w,col,dash)
 return pos,surf,path2
def bed(e,q):
 poly([e(*u) for u in q],.55,HexColor('#dadada'),mid)
t=18/25.4; v=t+.125; sup=v+.5
# top left: section of the actual edge, front faces right; all layers on common incline
e,surf,stroke=plane(660,1390,76)
def slope(u):return -u/48
xt=-4;zb=-3.55
bed(e,[(xt,slope(xt)-t),(-t,slope(-t)-t),(-t,zb),(-v,zb),(-v,slope(-v)-v),(xt,slope(xt)-v)])
surf([(xt,slope(xt)),(0,0),(-t,slope(-t)-t),(xt,slope(xt)-t)])
surf([(0,0),(0,zb),(-t,zb),(-t,slope(-t)-t)])
surf([(xt,slope(xt)-v),(-v,slope(-v)-v),(-v,zb),(-sup,zb),(-sup,slope(-sup)-sup),(xt,slope(xt)-sup)],False)
stroke([(xt,slope(xt)-v),(-v,slope(-v)-v),(-v,zb)],2.5,[8,3])
stroke([(0,0),(-t,slope(-t)-t)],2.2)
leader(e(-.3,-.295),(727,1455),(756,1455),'MATCHED BEVELS AT CAP / FASCIA')
leader(e(-1.8,slope(-1.8)-v),(505,1180),(489,1180),'MEMBRANE')
leader(e(-t*.38,-2.85),(720,1136),(753,1136),'VERTICAL FASCIA')
text(973,1310,'NOMINAL 45° MITERS',16,b=True)
lines(973,1282,['TEMPLATE THE ACTUAL', 'SLOPED CAP ANGLE.', 'EASE ARRIS ONLY TO', 'APPROVED SAMPLE.'],14,20)
tit(230,1010,1,'CAP TO FASCIA  /  EDGE SECTION','ALL FOUR TOP EDGES  |  ENLARGED, NOT TO SCALE')
# top right plan: face A y=0; face B x=0 with matching diagonal. core at +x,+y.
e,surf,stroke=plane(1480,1160,76)
side=3.45
bed(e,[(t,t),(side,t),(side,v),(v,v),(v,side),(t,side)])
surf([(0,0),(side,0),(side,t),(t,t)])
surf([(0,0),(t,t),(t,side),(0,side)])
surf([(v,v),(side,v),(side,sup),(sup,sup),(sup,side),(v,side)],False)
stroke([(side,v),(v,v),(v,side)],2.5,[8,3]);stroke([(0,0),(t,t)],2.3)
leader(e(.34,.34),(1548,1081),(1579,1081),'MITER AT OUTSIDE ARRIS')
leader(e(t*.48,2.2),(1438,1434),(1420,1434),'FACE B')
leader(e(2.8,t*.5),(1735,1265),(1756,1265),'FACE A')
text(1885,1406,'REPEAT AT EACH CORNER',16,b=True)
lines(1885,1378,['FOUR ON UPPER BODY;', 'FOUR ON RECESSED PLINTH.', 'SUPPORT EACH TILE BACK', 'TO THE BEVEL; NO VOID.', 'KEEP MOVEMENT JOINTS', 'FREE OF GROUT / EPOXY.'],14,20)
tit(1375,1010,2,'VERTICAL OUTSIDE CORNER  /  PLAN','TYPICAL AT ALL FOUR CORNERS OF EACH TIER  |  ENLARGED, NOT TO SCALE')
# Bottom-left: shoulder shown true proportional to t. The return laps over the plinth's top;
# the finish interface behind the inner corner is reserved, not a cemented stone seam.
e,surf,stroke=plane(760,607,119)
ret=.75; w=2.22; dz=-1.73
bed(e,[(-t,w),(-t,t),(-ret-t,t),(-ret-t,dz),(-ret-v,dz),(-ret-v,v),(-v,v),(-v,w)])
surf([(0,w),(0,0),(-t,t),(-t,w)])   # outer fascia
surf([(0,0),(-ret-t,0),(-ret-t,t),(-t,t)])  # return piece
surf([(-ret,-.045),(-ret,dz),(-ret-t,dz),(-ret-t,-.045)]) # plinth
# schematic relief at inner interface; thickness exaggerated, not a joint spec
stroke([(-ret,0),(-ret-t,0)],1.0);stroke([(-ret,-.045),(-ret-t,-.045)],.8)
surf([(-v,w),(-v,v),(-ret-v,v),(-ret-v,dz),(-ret-sup,dz),(-ret-sup,sup),(-sup,sup),(-sup,w)],False)
stroke([(-v,w),(-v,v),(-ret-v,v),(-ret-v,dz)],2.5,[8,3])
# fully bonded setting bed band between stone back and membrane
leader(e(-.28,.28),(821,752),(842,752),'A  /  MITERED OUTER NOSE')
leader(e(-ret-.23,-.02),(518,573),(492,573),'B  /  SQUARE BUTT JOINT')
leader(e(-ret-v,.08),(500,469),(473,469),'MEMBRANE')
leader(e(-sup-.08,1.3),(532,816),(509,816),'CONTINUOUS BACKING')
# dimension between outer/inner finish, no competing approximate cut dimensions
dh(e(-ret,0)[0],e(0,0)[0],e(0,-.05)[1],e(0,-1.3)[1],'')
text(e(0,0)[0]+21,e(0,-1.3)[1]-4,'3/4" FINISHED',14)
text(900,655,'A  /  FASCIA TO RETURN',16,b=True)
lines(900,627,['MATCHED BEVELS; BOND', 'AND SUPPORT THE RETURN', 'OVER ITS FULL BACK.'],14,20)
text(900,527,'B  /  SQUARE BUTT JOINT',16,b=True)
lines(900,499,['LAP RETURN OVER PLINTH.', 'SQUARE TOP BUTTS BELOW.', 'BOTH CUT EDGES CONCEALED;', 'KEEP INSIDE JOINT FLEXIBLE.'],14,20)
tit(230,324,3,'OVERLAPPED RECESS  /  EDGE SECTION','ALL FOUR SIDES  |  FINISH PROFILE SHOWN PROPORTIONALLY; JOINT CLEARANCE SCHEMATIC')
# Bottom right: exploded three-way junction, cut surfaces gray; no joints/profiles implied in field
def proj(a,b,h):return (1670+54*(a-b),559+24*(a+b)+58*h)
def plane3(lst,kind):
 q=[proj(*v) for v in lst];poly(q,1.25,{'stone':white,'face':HexColor('#f3f3f3'),'cut':HexColor('#dbdbdb')}[kind])
 if kind in ['stone','cut']:fillpattern(q,'stone' if kind=='stone' else 'ply',20 if kind=='stone' else 10)
n=2.65;lift=1.55;gap=.56;depth=2.45
# vertical panels shifted apart and slightly down; their diagonal inner ends read as bevels in plan
for fn in [lambda a,b,z:(a,b-gap,z-.25),lambda a,b,z:(b-gap,a,z-.25)]:
 for vertices,kind in [
  ([(0,0,0),(n,0,0),(n,0,-depth),(0,0,-depth)],'face'),
  ([(0,0,0),(t,t,-t),(t,t,-depth),(0,0,-depth)],'cut'),
  ([(0,0,0),(n,0,0),(n,t,-t),(t,t,-t)],'cut')]:
  plane3([fn(*v_) for v_ in vertices],kind)
# top cap, paired bottom bevels; dotted registration at outer corner
for pts,kind in [
 ([(0,0,lift),(n,0,lift),(n,t,lift-t),(t,t,lift-t)],'cut'),
 ([(0,0,lift),(0,n,lift),(t,n,lift-t),(t,t,lift-t)],'cut'),
 ([(0,0,lift),(n,0,lift),(n,n,lift),(0,n,lift)],'stone')]:plane3(pts,kind)
ln(proj(0,0,lift-.08),proj(0,0,-.68),.7,mid,[5,4])
text(1890,807,'SHOP-MATCH THE THREE ARR ISES'.replace('ARR ISES','ARRISES'),16,b=True)
lines(1890,775,['CAP + TWO ADJOINING FASCIAS.', 'ALIGN THE FINISHED CORNER,', 'NOT JUST THE BACKER EDGES.', '', 'AT THE PLINTH SHOULDER,', 'COORDINATE THE RETURN-TO-', 'RETURN PLAN MITER WITH BOTH', 'ADJOINING FASCIA EDGES.', '', 'SUBMIT SAMPLE AND FULL-SIZE', 'THREE-WAY CORNER MOCKUP.'],14,20)
tit(1375,324,4,'THREE-WAY OUTSIDE CORNER','EXPLODED AXONOMETRIC  |  SHADED SURFACES: BACK-BEVELED CUTS')
lines(230,263,['Fabricator hold: the 3/4" return is only about 1 mm deeper than the 18 mm stone; exposed width is not the piece blank size. Mock up breakage resistance, edge alignment and support.', 'No unsupported field-cut strip or rigid grout at movement joints. Confirm compatible bed, waterproofing continuity, sealant and joint width with the approved system before fabrication.'],15,21)
foot('GRAY BAND: CONTINUOUS SETTING BED  |  HEAVY DASH: MEMBRANE  |  HATCH: RIGID BACKING  |  JOINTS SUBJECT TO SYSTEM APPROVAL','RETAIN 54" x 17" FINISH, 18" FRONT HEIGHT AND 1 1/2" CLEAR REAR GAP')

# TILE SETOUT: owner directs nominal 24 x 24 tile, not a solid slab.
c.showPage()
head('SHOWER BENCH  /  24 x 24 TERRAZZO SETOUT')
J=.125;xs=[0,18-J/2,18+J/2,36-J/2,36+J/2,54]
# upper left - jointed cap, true proportion, two equal modules on the same grid as vertical slabs
x,y,k=267,1084,18
def cutRect(x,y,w,h,label):
 q=[(x,y),(x+w,y),(x+w,y+h),(x,y+h)];poly(q,1.4,white);fillpattern(q,step=23);text(x+w/2,y+h/2-5,label,17,b=True,align='center')
for i,j in enumerate([0,2,4]):cutRect(x+xs[j]*k,y,(xs[j+1]-xs[j])*k,D*k,'C'+str(i+1))
for i in range(3):dh(x+i*18*k,x+(i+1)*18*k,y+D*k,1462,'18"')
text(x+(54*k)/2,1054,'JOINT CENTERLINES 18" AND 36" FROM LEFT FINISHED END',15,align='center')
dv(y,y+D*k,x+54*k,x+54*k+49,'17"')
tit(230,1015,1,'THREE-PIECE SEAT CAP  /  PLAN','3" = 1\'-0"  |  SINGLE ROW FROM REAR TO FRONT')
# upper right - front and rear flats, aligned and plinth centered
x,y,k=1400,1186,14
for i,j in enumerate([0,2,4]):
 lo,hi=xs[j],xs[j+1]
 cutRect(x+lo*k,y+7.5*k,(hi-lo)*k,10.5*k,'F'+str(i+1))
 lo=max(lo,.75);hi=min(hi,53.25)
 cutRect(x+lo*k,y,(hi-lo)*k,7.5*k,'P'+str(i+1))
text(x+377,1158,'REAR PIECES USE SAME SEAM GRID; TEMPLATE HIGH EDGE.',14,align='center')
lines(1396,1114,['Front upper = 10 1/2" face; rear upper about 10 7/8". Plinth = 7 1/2" nominal.', 'At each end: one upper piece, 17" wide with sloped top; one lower piece, 15 1/2" wide.', 'Template bottom edges to the actual finished shower floor; allow perimeter joints.'],14,20)
tit(1375,1015,2,'FRONT FACE AND PLINTH  /  JOINT SETOUT','NOT TO SCALE  |  REPEAT ON REAR; CARRY JOINTS THROUGH RETURN')
# lower left - schematic ring, not to scale across return (intentionally shows segmentation)
x,y,k=270,750,16
w,h,offset=54*k,17*9,27
rect(x,y,w,h,1.8,light);rect(x+offset,y+offset,w-2*offset,h-2*offset,1.2,white)
for x0,y0,x1,y1 in [(0,0,offset,offset),(w,0,w-offset,offset),(w,h,w-offset,h-offset),(0,h,offset,h-offset)]:ln((x+x0,y+y0),(x+x1,y+y1),1.2)
for st in [18,36]:
 xx=x+st*k;ln((xx,y),(xx,y+offset),1.15);ln((xx,y+h-offset),(xx,y+h),1.15)
text(x+w/2,y+h/2-4,'RECESSED PLINTH BELOW',16,align='center')
text(x+w/2,y-28,'3 FRONT + 3 REAR + 2 ENDS = 8 FINISH RETURN SEGMENTS',15,b=True,align='center')
lines(268,667,['Miter the outer fascia-to-return nose and the return-to-return corners. Square-butt the top', 'of the lower plinth to the underside of the return; keep cut edges concealed (3/BD1.3).', 'Template and fully support each segment. The 3/4" exposed reveal is not a saw-rip width.'],15,22)
tit(230,569,3,'RECESS RETURN  /  UNDERSIDE PLAN','NOT TO SCALE  |  RETURN WIDTH EXAGGERATED FOR CLARITY')
# lower right - sample stock nesting / two long fascias on one tile
x,y,k=1390,625,11.6
rect(x,y,24*k,24*k,1.4);rect(x+4,y+4,18*k,10.5*k,.9,light);rect(x+4,y+4+10.5*k+.125*k,18*k,10.875*k,.9,wood)
text(x+4+9*k,y+4+5*k,'FRONT UPPER',13,align='center');text(x+4+9*k,y+4+15.9*k,'REAR UPPER',13,align='center')
text(x+12*k,y+24*k+11,'ONE NOMINAL 24" x 24" TILE',14,align='center')
lines(1730,891,['Illustrative stock grouping, not an order:', '3 tiles: one cap blank per tile.', '3 tiles: one front/rear upper pair per tile.', '2 tiles: three plinth long-face blanks per tile.', '1 tile: both upper end faces; 1 tile: both plinth ends.', '', '10 tiles for these rectangular blanks before return', 'blanks, offcut yields, matching, breakage and spares.', 'Do not rely on offcuts until shop nesting is proven.'],15,23)
tit(1375,569,4,'24 x 24 STOCK  /  SAMPLE NEST','NOT TO SCALE  |  PAIRING SHOWN IS PROVISIONAL')
# fine setting notes, separate from dimensions, both columns
notes(230,474,'FACE DIMENSIONS AT A TRIAL 1/8" FIELD JOINT',[
 '54" = 17 15/16" + 1/8" + 17 7/8" + 1/8" + 17 15/16". End widths deduct half a joint;',
 'the middle deducts a full joint. Carry centerlines onto the front, back, plinth and returns.',
 'Inset plinth end panels: 17 3/16" each; plinth middle: 17 7/8". Field grout and flexible',
 'change-of-plane joints are different: confirm each width with approved materials and samples.'
],945)
notes(1375,474,'MEASURE THE LOT AND TEST THE SAW BEFORE CUTTING',[
 'Basis: Riad Turron, catalog SKU RD-TRZ-C10-24, listed 24" x 24" x 18 mm. Selection and',
 'actual usable size/tolerance are unverified. Confirm approved SKU, sample and lot.',
 'Allow actual saw kerf between nested blanks; test with same blade and stock. Example:',
 '10 1/2" + 10 7/8" + 1/8" trial kerf = 21 1/2", before edge trims and miter stock.'
],875)
lines(230,300,['Dimension to FINISHED arrises, not saw lines. Do not subtract blade kerf from the finished bench size. Dry-lay faces; template long points, inside square ends and actual slope.', 'Shop to submit a numbered cut map, measured stock, minimum sound edge, saw kerf, corner mockup and tile count before fabrication or ordering. No one-piece cap is implied.'],15,21)
# Clickable primary product specification in lower margin
text(230,228,'CATALOG REFERENCE: RIAD TURRON 24 x 24  /  PRODUCT PAGE',12,mid)
c.linkURL('https://riadtile.com/products/turron-honed-24x24',(228,223,675,242),relative=0,thickness=0)
foot('CUT SIZES SHOWN ARE EXPOSED FACE STUDIES, NOT A FABRICATOR CUT TICKET','54" x 17" FINISHED SEAT  |  18" FRONT HEIGHT  |  1 1/2" CLEAR BEHIND BENCH')

c.save()
src=f.open(p/'R09_vector_views.pdf');temp=f.open(p/'SHB_exact_ID3_template_sanitized.pdf');o=f.open()
for i,sp in enumerate(src):
 page=o.new_page(width=2592,height=1728);page.show_pdf_page(page.rect,temp,0);page.show_pdf_page(page.rect,src,i)
 for box2,st,size,rotation in [((2333,332,2431,409),'REVIEW DRAFT\nNOT FOR\nCONSTRUCTION',12,0),((2345,455,2420,1000),['BENCH / FINISHED SETOUT','BENCH / WOOD FRAMING','BENCH / ASSEMBLY DETAILS','BENCH / TERRAZZO MITERS','BENCH / 24 x 24 TILE SETOUT'][i],23,90),((2332,1362,2432,1519),'DRAFT DATE\n2026.11.19\n\nPROJECT 25-012\n651 W BELMONT\n\nREVISION R09',12,0),((2332,1545,2432,1617),'BD1.'+str(i),32,0)]:
  a=page.insert_textbox(f.Rect(*box2),st,fontsize=size,align=1,rotate=rotation,fontname='helv');assert a>=0
o.set_metadata({'title':'651 W Belmont | Penthouse shower bench | Review draft R09','subject':'Unissued architectural coordination drawings, 36 x 24 inches','author':'SHB Studio | Review study'})
out=p/'Belmont_Shower_Bench_Construction_Review_R09.pdf'
o.save(str(out),garbage=4,deflate=True)
for i,pg in enumerate(o):pg.get_pixmap(matrix=f.Matrix(.59,.59)).save(p/f'R09_sheet_{i+1}.png')
print(out, out.stat().st_size)

